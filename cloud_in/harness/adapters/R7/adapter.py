"""Stage R7: CAT-Seg (CVPR 2024) open-vocabulary semantic segmentation on CPU.

Loads the official CVPR 2024 CAT-Seg (B) checkpoint (`model_base.pth`, CLIP ViT-B/16
with attention fine-tuning + 2-layer spatial/class Cost Aggregator) directly on CPU
in pure PyTorch (`strict=True` across all 484 tensors), bypassing Detectron2's build
requirement and `.cuda()` token placement in the upstream repository.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from einops import rearrange
from huggingface_hub import hf_hub_download
from PIL import Image

from cloud_in.harness.adapters.base import StageAdapter
from cloud_in.harness.adapters.R7.aggregator import Aggregator
from cloud_in.harness.adapters.R7.clip_vpt import CLIP

REPO_ROOT = Path(__file__).resolve().parents[4]
CKPT_REPO_ID = "hamacojr/CAT-Seg-weights"
CKPT_FILENAME = "model_base.pth"
CKPT_LOCAL_DIR = REPO_ROOT / "models" / "catseg"
MODEL_ID = "cvlab-kaist/CAT-Seg (CVPR2024 ViT-B/16 model_base.pth)"

# Target prompts + urban street context classes so per-pixel argmax over the
# cost-aggregated correlation volume assigns background structures (sky, buses,
# bridges, buildings, trees, traffic signs) to their own semantic channels.
VOCAB_ENTRIES: tuple[tuple[str, str | None], ...] = (
    ("road", "road"),
    ("sidewalk", "sidewalk"),
    ("pavement", "sidewalk"),
    ("road curb", "curb"),
    ("snow", "snow"),
    ("bus shelter", "bus_shelter"),
    ("bus stop pavilion", "bus_shelter"),
    ("bus stop sign", "bus_stop_sign"),
    ("sky", None),
    ("apartment building", None),
    ("brick wall", None),
    ("fence", None),
    ("bridge overpass", None),
    ("tree", None),
    ("bus", None),
    ("car", None),
    ("truck", None),
    ("person", None),
    ("pole", None),
    ("streetlight", None),
    ("traffic light", None),
    ("traffic sign", None),
    ("billboard", None),
    ("bench", None),
    ("trash can", None),
)

MIN_COMPONENT_PIXELS: dict[str, int] = {
    "road": 100,
    "sidewalk": 64,
    "snow": 64,
    "bus_shelter": 64,
    "curb": 24,
    "bus_stop_sign": 16,
}

DRAW_ORDER: tuple[str, ...] = (
    "road",
    "snow",
    "sidewalk",
    "curb",
    "bus_shelter",
    "bus_stop_sign",
)


def _tokenize_prompts(prompts: list[str]) -> torch.Tensor:
    """Tokenize prompts to [N, 77] CLIP BPE IDs using `clip` or `transformers`."""
    try:
        import clip as openai_clip  # type: ignore[import-not-found]

        return openai_clip.tokenize(prompts)
    except ImportError:
        from transformers import CLIPTokenizer

        tok = CLIPTokenizer.from_pretrained("openai/clip-vit-base-patch16")
        encoded = tok(
            prompts,
            padding="max_length",
            max_length=77,
            truncation=True,
            return_tensors="pt",
        )
        return encoded["input_ids"]


def _ensure_checkpoint() -> Path:
    ckpt_path = CKPT_LOCAL_DIR / CKPT_FILENAME
    if ckpt_path.exists() and ckpt_path.stat().st_size > 800_000_000:
        return ckpt_path
    CKPT_LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    downloaded = hf_hub_download(
        repo_id=CKPT_REPO_ID,
        repo_type="space",
        filename=CKPT_FILENAME,
        local_dir=str(CKPT_LOCAL_DIR),
    )
    return Path(downloaded)


def _mask_to_rle(mask: np.ndarray) -> dict[str, Any]:
    """Encode a 2D boolean mask into compact run-length counts (row-major)."""
    flat = mask.astype(np.uint8).ravel()
    if flat.size == 0:
        return {"size": [int(mask.shape[0]), int(mask.shape[1])], "counts": []}
    diffs = np.flatnonzero(flat[1:] != flat[:-1]) + 1
    starts = np.concatenate(([0], diffs))
    lengths = np.diff(np.concatenate((starts, [flat.size])))
    counts = lengths.tolist()
    if flat[0] == 1:
        counts = [0] + counts
    return {"size": [int(mask.shape[0]), int(mask.shape[1])], "counts": counts}


def _component_to_polygon(
    comp_mask: np.ndarray, epsilon_px: float = 1.2
) -> list[list[float]] | None:
    """Extract outer boundary contour of a connected component as [[x, y], ...]."""
    mask_u8 = comp_mask.astype(np.uint8) * 255
    contours, _ = cv2.findContours(mask_u8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < 12.0:
        return None
    approx = cv2.approxPolyDP(largest, epsilon_px, True)
    pts = approx.reshape(-1, 2) if len(approx) >= 3 else largest.reshape(-1, 2)
    if len(pts) < 3:
        return None
    return [[round(float(x), 1), round(float(y), 1)] for x, y in pts]


class Adapter(StageAdapter):
    stage_id = "R7"
    model_id = MODEL_ID

    def __init__(self) -> None:
        self.device = torch.device("cpu")
        self.clip_model: CLIP | None = None
        self.transformer: Aggregator | None = None
        self.upsample1: nn.ConvTranspose2d | None = None
        self.upsample2: nn.ConvTranspose2d | None = None
        self.text_embeds: torch.Tensor | None = None
        self._hook_layers: list[torch.Tensor] = []
        self._clip_mean = torch.tensor(
            [122.7709383, 116.7460125, 104.09373615], dtype=torch.float32
        ).view(1, 3, 1, 1)
        self._clip_std = torch.tensor(
            [68.5005327, 66.6321579, 70.3231630], dtype=torch.float32
        ).view(1, 3, 1, 1)

    def classes_targeted(self) -> list[str]:
        return [
            "road",
            "sidewalk",
            "curb",
            "snow",
            "bus_shelter",
            "bus_stop_sign",
        ]

    def setup(self) -> None:
        torch.set_num_threads(min(4, os.cpu_count() or 4))
        ckpt_path = _ensure_checkpoint()
        raw_ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        state_dict: dict[str, torch.Tensor] = raw_ckpt["model"]

        clip_model = CLIP(
            embed_dim=512,
            image_resolution=224,
            vision_layers=12,
            vision_width=768,
            vision_patch_size=16,
            context_length=77,
            vocab_size=49408,
            transformer_width=512,
            transformer_heads=8,
            transformer_layers=12,
            prompt_depth=0,
            prompt_length=0,
        ).float()

        transformer = Aggregator(
            text_guidance_dim=512,
            text_guidance_proj_dim=128,
            appearance_guidance_dim=512,
            appearance_guidance_proj_dim=128,
            decoder_dims=(64, 32),
            decoder_guidance_dims=(256, 128),
            decoder_guidance_proj_dims=(32, 16),
            num_layers=2,
            nheads=4,
            hidden_dim=128,
            pooling_size=(1, 1),  # Official eval.sh test-time override
            feature_resolution=(24, 24),
            window_size=12,
            attention_type="linear",
            prompt_channel=1,
            pad_len=256,
        )
        upsample1 = nn.ConvTranspose2d(768, 256, kernel_size=2, stride=2)
        upsample2 = nn.ConvTranspose2d(768, 128, kernel_size=4, stride=4)

        clip_sd = {
            k.replace("sem_seg_head.predictor.clip_model.", ""): v.float()
            for k, v in state_dict.items()
            if k.startswith("sem_seg_head.predictor.clip_model.")
        }
        agg_sd = {
            k.replace("sem_seg_head.predictor.transformer.", ""): v.float()
            for k, v in state_dict.items()
            if k.startswith("sem_seg_head.predictor.transformer.")
        }
        up1_sd = {
            k.replace("upsample1.", ""): v.float()
            for k, v in state_dict.items()
            if k.startswith("upsample1.")
        }
        up2_sd = {
            k.replace("upsample2.", ""): v.float()
            for k, v in state_dict.items()
            if k.startswith("upsample2.")
        }

        if len(clip_sd) + len(agg_sd) + len(up1_sd) + len(up2_sd) != len(state_dict):
            raise RuntimeError("Unexpected tensor keys in CAT-Seg checkpoint.")

        clip_model.load_state_dict(clip_sd, strict=True)
        transformer.load_state_dict(agg_sd, strict=True)
        upsample1.load_state_dict(up1_sd, strict=True)
        upsample2.load_state_dict(up2_sd, strict=True)

        clip_model.to(self.device).eval()
        transformer.to(self.device).eval()
        upsample1.to(self.device).eval()
        upsample2.to(self.device).eval()

        for layer_idx in (3, 7):
            clip_model.visual.transformer.resblocks[layer_idx].register_forward_hook(
                lambda _m, _i, out: self._hook_layers.append(out)
            )

        prompts = [f"A photo of a {name} in the scene" for name, _ in VOCAB_ENTRIES]
        tokens = _tokenize_prompts(prompts).to(self.device)
        with torch.inference_mode():
            t_emb = clip_model.encode_text(tokens)
            t_emb = (t_emb / t_emb.norm(dim=-1, keepdim=True)).unsqueeze(1)

        self.clip_model = clip_model
        self.transformer = transformer
        self.upsample1 = upsample1
        self.upsample2 = upsample2
        self.text_embeds = t_emb

    def _forward_sliding_window(self, img_chw_255: torch.Tensor) -> torch.Tensor:
        """Official CAT-Seg sliding-window + global 384x384 inference at 640x640."""
        assert (
            self.clip_model is not None
            and self.transformer is not None
            and self.upsample1 is not None
            and self.upsample2 is not None
            and self.text_embeds is not None
        )
        kernel = 384
        overlap = 0.333
        out_res = [640, 640]
        stride = int(kernel * (1 - overlap))

        unfold = nn.Unfold(kernel_size=kernel, stride=stride)
        fold = nn.Fold(out_res, kernel_size=kernel, stride=stride)

        img_640 = F.interpolate(
            img_chw_255, size=out_res, mode="bilinear", align_corners=False
        ).squeeze(0)
        patches = rearrange(unfold(img_640), "(C H W) L -> L C H W", C=3, H=kernel)
        global_img = F.interpolate(
            img_chw_255, size=(kernel, kernel), mode="bilinear", align_corners=False
        )
        batch = torch.cat((patches, global_img), dim=0)

        clip_inputs = (batch - self._clip_mean) / self._clip_std
        clip_inputs = F.interpolate(
            clip_inputs, size=(384, 384), mode="bilinear", align_corners=False
        )

        self._hook_layers.clear()
        clip_feats = self.clip_model.encode_image(clip_inputs, dense=True)
        img_feat = rearrange(clip_feats[:, 1:, :], "B (H W) C -> B C H W", H=24, W=24)
        res3 = img_feat
        res4 = self.upsample1(
            rearrange(self._hook_layers[0][1:, :, :], "(H W) B C -> B C H W", H=24)
        )
        res5 = self.upsample2(
            rearrange(self._hook_layers[1][1:, :, :], "(H W) B C -> B C H W", H=24)
        )
        vis_guidance = [res3, res4, res5]

        text_batch = self.text_embeds.unsqueeze(0).repeat(batch.shape[0], 1, 1, 1)
        logits = self.transformer(img_feat, text_batch, vis_guidance)
        probs = F.interpolate(
            logits, size=(kernel, kernel), mode="bilinear", align_corners=False
        ).sigmoid()

        global_prob = F.interpolate(
            probs[-1:], size=out_res, mode="bilinear", align_corners=False
        )
        norm_weights = fold(unfold(torch.ones([1] + out_res, device=self.device)))
        patch_prob = fold(probs[:-1].flatten(1).T) / norm_weights
        return (patch_prob + global_prob) / 2.0

    def predict(self, image_path: Path) -> list[dict[str, Any]]:
        if self.clip_model is None:
            raise RuntimeError("Adapter.setup() must be called before predict().")

        pil_img = Image.open(image_path).convert("RGB")
        width, height = pil_img.size
        arr = (
            torch.from_numpy(np.array(pil_img))
            .permute(2, 0, 1)
            .float()
            .unsqueeze(0)
            .to(self.device)
        )

        with torch.inference_mode():
            merged_640 = self._forward_sliding_window(arr)
            upsampled = F.interpolate(
                merged_640,
                size=(height, width),
                mode="bilinear",
                align_corners=False,
            )[0]
            pred_map = upsampled.argmax(dim=0).cpu().numpy()
            prob_map = upsampled.cpu().numpy()

        target_to_indices: dict[str, list[int]] = {}
        for idx, (_raw, target) in enumerate(VOCAB_ENTRIES):
            if target is not None:
                target_to_indices.setdefault(target, []).append(idx)

        instances: list[dict[str, Any]] = []
        for cid in DRAW_ORDER:
            v_indices = target_to_indices.get(cid, [])
            if not v_indices:
                continue
            min_px = MIN_COMPONENT_PIXELS.get(cid, 64)
            class_mask = np.isin(pred_map, v_indices)
            if int(class_mask.sum()) < min_px:
                continue

            num_labels, comp_labels, stats, _ = cv2.connectedComponentsWithStats(
                class_mask.astype(np.uint8), connectivity=8
            )
            comp_ids = [
                comp_idx
                for comp_idx in range(1, num_labels)
                if int(stats[comp_idx, cv2.CC_STAT_AREA]) >= min_px
            ]
            comp_ids.sort(
                key=lambda idx: int(stats[idx, cv2.CC_STAT_AREA]), reverse=True
            )

            for comp_idx in comp_ids:
                comp_mask = comp_labels == comp_idx
                poly = _component_to_polygon(comp_mask)
                if poly is None:
                    continue

                winning_vals = pred_map[comp_mask]
                present_vids, present_cnts = np.unique(winning_vals, return_counts=True)
                raw_names = [VOCAB_ENTRIES[int(v)][0] for v in present_vids]
                max_cls_prob = prob_map[v_indices].max(axis=0)
                mean_score = float(max_cls_prob[comp_mask].mean())

                x = float(stats[comp_idx, cv2.CC_STAT_LEFT])
                y = float(stats[comp_idx, cv2.CC_STAT_TOP])
                w = float(stats[comp_idx, cv2.CC_STAT_WIDTH])
                h = float(stats[comp_idx, cv2.CC_STAT_HEIGHT])

                instances.append(
                    {
                        "class_id": cid,
                        "score": round(mean_score, 4),
                        "label_raw": " + ".join(sorted(set(raw_names))),
                        "bbox_xyxy": [
                            round(x, 1),
                            round(y, 1),
                            round(x + w, 1),
                            round(y + h, 1),
                        ],
                        "polygon": poly,
                        "rle": _mask_to_rle(comp_mask),
                    }
                )

        return instances
