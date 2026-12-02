"""R2 adapter — OneFormer Swin-L (Mapillary Vistas Panoptic) on CPU."""

from __future__ import annotations

import ssl
import urllib.request
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import torch
from PIL import Image
from transformers import (
    CLIPTokenizer,
    OneFormerConfig,
    OneFormerForUniversalSegmentation,
    OneFormerImageProcessor,
    OneFormerProcessor,
)

from cloud_in.harness.adapters.base import StageAdapter

REPO_ROOT = Path(__file__).resolve().parents[4]
CKPT_URL = "https://shi-labs.com/projects/oneformer/mapillary/250_16_swin_l_oneformer_mapillary_300k.pth"
CKPT_PATH = REPO_ROOT / "models" / "oneformer" / "250_16_swin_l_oneformer_mapillary_300k.pth"
BASE_HF_REPO = "shi-labs/oneformer_cityscapes_swin_large"
MODEL_ID = "SHI-Labs/OneFormer (250_16_swin_l_oneformer_mapillary_300k.pth)"

# Mapillary Vistas v1.2 65-class contiguous label order (0..64) and thing flags
MAPILLARY_CATEGORIES: tuple[tuple[str, bool], ...] = (
    ("Bird", True),
    ("Ground Animal", True),
    ("Curb", False),
    ("Fence", False),
    ("Guard Rail", False),
    ("Barrier", False),
    ("Wall", False),
    ("Bike Lane", False),
    ("Crosswalk - Plain", True),
    ("Curb Cut", False),
    ("Parking", False),
    ("Pedestrian Area", False),
    ("Rail Track", False),
    ("Road", False),
    ("Service Lane", False),
    ("Sidewalk", False),
    ("Bridge", False),
    ("Building", False),
    ("Tunnel", False),
    ("Person", True),
    ("Bicyclist", True),
    ("Motorcyclist", True),
    ("Other Rider", True),
    ("Lane Marking - Crosswalk", True),
    ("Lane Marking - General", False),
    ("Mountain", False),
    ("Sand", False),
    ("Sky", False),
    ("Snow", False),
    ("Terrain", False),
    ("Vegetation", False),
    ("Water", False),
    ("Banner", True),
    ("Bench", True),
    ("Bike Rack", True),
    ("Billboard", True),
    ("Catch Basin", True),
    ("CCTV Camera", True),
    ("Fire Hydrant", True),
    ("Junction Box", True),
    ("Mailbox", True),
    ("Manhole", True),
    ("Phone Booth", True),
    ("Pothole", False),
    ("Street Light", True),
    ("Pole", True),
    ("Traffic Sign Frame", True),
    ("Utility Pole", True),
    ("Traffic Light", True),
    ("Traffic Sign (Back)", True),
    ("Traffic Sign (Front)", True),
    ("Trash Can", True),
    ("Bicycle", True),
    ("Boat", True),
    ("Bus", True),
    ("Car", True),
    ("Caravan", True),
    ("Motorcycle", True),
    ("On Rails", False),
    ("Other Vehicle", True),
    ("Trailer", True),
    ("Truck", True),
    ("Wheeled Slow", True),
    ("Car Mount", False),
    ("Ego Vehicle", False),
)

MAPILLARY_TO_TARGET: dict[str, str] = {
    "Road": "road",
    "Bike Lane": "road",
    "Crosswalk - Plain": "road",
    "Parking": "road",
    "Service Lane": "road",
    "Lane Marking - Crosswalk": "road",
    "Lane Marking - General": "road",
    "Sidewalk": "sidewalk",
    "Pedestrian Area": "sidewalk",
    "Curb": "curb",
    "Curb Cut": "curb",
    "Snow": "snow",
}

MIN_COMPONENT_PIXELS: dict[str, int] = {
    "road": 100,
    "sidewalk": 64,
    "snow": 64,
    "curb": 24,
}

DRAW_ORDER: tuple[str, ...] = ("road", "snow", "sidewalk", "curb")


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


def _ensure_checkpoint(path: Path) -> Path:
    if path.exists() and path.stat().st_size > 900_000_000:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    ctx = ssl._create_unverified_context()
    req = urllib.request.Request(CKPT_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=180) as resp, path.open("wb") as out:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
    return path


def _load_oneformer_mapillary_weights(
    hf_model: OneFormerForUniversalSegmentation, ckpt_path: Path
) -> None:
    """Map official SHI-Labs Detectron2 Swin-L OneFormer keys into HF OneFormerModel."""
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    src: dict[str, torch.Tensor] = dict(ckpt["model"])
    dst = hf_model.model.state_dict()
    cfg = hf_model.config

    def set_k(dk: str, val: torch.Tensor) -> None:
        if dk not in dst:
            raise KeyError(f"Unexpected destination parameter: {dk}")
        if dst[dk].shape != val.shape:
            raise ValueError(f"Shape mismatch for {dk}: {dst[dk].shape} vs {val.shape}")
        dst[dk] = val

    def pop_pair(sk: str, dk: str) -> None:
        set_k(dk, src.pop(sk))

    def pop_wb(sp: str, dp: str) -> None:
        pop_pair(f"{sp}.weight", f"{dp}.weight")
        pop_pair(f"{sp}.bias", f"{dp}.bias")

    swin_dp = "pixel_level_module.encoder.swin"
    pop_wb("backbone.patch_embed.proj", f"{swin_dp}.embeddings.patch_embeddings.projection")
    pop_wb("backbone.patch_embed.norm", f"{swin_dp}.embeddings.norm")
    for li, depth in enumerate(cfg.backbone_config.depths):
        for bi in range(depth):
            sp = f"backbone.layers.{li}.blocks.{bi}"
            dp = f"{swin_dp}.encoder.layers.{li}.blocks.{bi}"
            pop_wb(f"{sp}.norm1", f"{dp}.layernorm_before")
            pop_wb(f"{sp}.norm2", f"{dp}.layernorm_after")
            pop_pair(
                f"{sp}.attn.relative_position_bias_table",
                f"{dp}.attention.relative_position_bias.relative_position_bias_table",
            )
            src.pop(f"{sp}.attn.relative_position_index", None)
            qkv_w = src.pop(f"{sp}.attn.qkv.weight")
            qkv_b = src.pop(f"{sp}.attn.qkv.bias")
            off = qkv_w.shape[0] // 3
            set_k(f"{dp}.attention.q_proj.weight", qkv_w[:off])
            set_k(f"{dp}.attention.q_proj.bias", qkv_b[:off])
            set_k(f"{dp}.attention.k_proj.weight", qkv_w[off : 2 * off])
            set_k(f"{dp}.attention.k_proj.bias", qkv_b[off : 2 * off])
            set_k(f"{dp}.attention.v_proj.weight", qkv_w[2 * off :])
            set_k(f"{dp}.attention.v_proj.bias", qkv_b[2 * off :])
            pop_wb(f"{sp}.attn.proj", f"{dp}.attention.o_proj")
            pop_wb(f"{sp}.mlp.fc1", f"{dp}.mlp.fc1")
            pop_wb(f"{sp}.mlp.fc2", f"{dp}.mlp.fc2")
        if li < len(cfg.backbone_config.depths) - 1:
            pop_pair(
                f"backbone.layers.{li}.downsample.reduction.weight",
                f"{swin_dp}.encoder.layers.{li}.downsample.reduction.weight",
            )
            pop_wb(
                f"backbone.layers.{li}.downsample.norm",
                f"{swin_dp}.encoder.layers.{li}.downsample.norm",
            )
        pop_wb(f"backbone.norm{li}", f"pixel_level_module.encoder.hidden_states_norms.stage{li + 1}")

    sp = "sem_seg_head.pixel_decoder"
    dp = "pixel_level_module.decoder"
    pop_pair(f"{sp}.adapter_1.weight", f"{dp}.adapter_1.0.weight")
    pop_wb(f"{sp}.adapter_1.norm", f"{dp}.adapter_1.1")
    pop_pair(f"{sp}.layer_1.weight", f"{dp}.layer_1.0.weight")
    pop_wb(f"{sp}.layer_1.norm", f"{dp}.layer_1.1")
    for i in range(3):
        for j in range(2):
            pop_wb(f"{sp}.input_proj.{i}.{j}", f"{dp}.input_projections.{i}.{j}")
    pop_pair(f"{sp}.transformer.level_embed", f"{dp}.level_embed")
    for li in range(cfg.encoder_layers):
        esp = f"{sp}.transformer.encoder.layers.{li}"
        edp = f"{dp}.encoder.layers.{li}"
        pop_wb(f"{esp}.linear1", f"{edp}.fc1")
        pop_wb(f"{esp}.linear2", f"{edp}.fc2")
        pop_wb(f"{esp}.norm1", f"{edp}.self_attn_layer_norm")
        pop_wb(f"{esp}.norm2", f"{edp}.final_layer_norm")
        for k in ("attention_weights", "output_proj", "sampling_offsets", "value_proj"):
            pop_wb(f"{esp}.self_attn.{k}", f"{edp}.self_attn.{k}")
    pop_wb(f"{sp}.mask_features", f"{dp}.mask_projection")

    sp = "sem_seg_head.predictor"
    dp = "transformer_module"
    pop_pair(f"{sp}.query_embed.weight", f"{dp}.queries_embedder.weight")
    pop_pair(f"{sp}.level_embed.weight", f"{dp}.level_embed.weight")
    pop_wb(f"{sp}.decoder_norm", f"{dp}.decoder.decoder_norm")
    pop_wb(f"{sp}.class_input_proj", f"{dp}.decoder.query_input_projection")
    pop_wb(f"{sp}.class_embed", f"{dp}.decoder.class_embed")
    for i in range(3):
        pop_wb(f"{sp}.mask_embed.layers.{i}", f"{dp}.decoder.mask_embed.layers.{i}.0")
    pop_wb(f"{sp}.class_transformer.decoder.norm", f"{dp}.decoder.query_transformer.decoder.norm")
    for i in range(cfg.query_dec_layers):
        qsp = f"{sp}.class_transformer.decoder.layers.{i}"
        qdp = f"{dp}.decoder.query_transformer.decoder.layers.{i}"
        for k in ("linear1", "linear2", "norm1", "norm2", "norm3"):
            pop_wb(f"{qsp}.{k}", f"{qdp}.{k}")
        for attn_k in ("self_attn", "multihead_attn"):
            pop_pair(f"{qsp}.{attn_k}.in_proj_weight", f"{qdp}.{attn_k}.in_proj_weight")
            pop_pair(f"{qsp}.{attn_k}.in_proj_bias", f"{qdp}.{attn_k}.in_proj_bias")
            pop_wb(f"{qsp}.{attn_k}.out_proj", f"{qdp}.{attn_k}.out_proj")
    for i in range(cfg.decoder_layers - 1):
        pop_wb(
            f"{sp}.transformer_cross_attention_layers.{i}.norm",
            f"{dp}.decoder.layers.{i}.cross_attn.norm",
        )
        pop_pair(
            f"{sp}.transformer_cross_attention_layers.{i}.multihead_attn.in_proj_weight",
            f"{dp}.decoder.layers.{i}.cross_attn.multihead_attn.in_proj_weight",
        )
        pop_pair(
            f"{sp}.transformer_cross_attention_layers.{i}.multihead_attn.in_proj_bias",
            f"{dp}.decoder.layers.{i}.cross_attn.multihead_attn.in_proj_bias",
        )
        pop_wb(
            f"{sp}.transformer_cross_attention_layers.{i}.multihead_attn.out_proj",
            f"{dp}.decoder.layers.{i}.cross_attn.multihead_attn.out_proj",
        )
        pop_wb(
            f"{sp}.transformer_self_attention_layers.{i}.norm",
            f"{dp}.decoder.layers.{i}.self_attn.norm",
        )
        pop_wb(
            f"{sp}.transformer_self_attention_layers.{i}.self_attn.out_proj",
            f"{dp}.decoder.layers.{i}.self_attn.self_attn.out_proj",
        )
        in_w = src.pop(f"{sp}.transformer_self_attention_layers.{i}.self_attn.in_proj_weight")
        in_b = src.pop(f"{sp}.transformer_self_attention_layers.{i}.self_attn.in_proj_bias")
        set_k(f"{dp}.decoder.layers.{i}.self_attn.self_attn.q_proj.weight", in_w[:256])
        set_k(f"{dp}.decoder.layers.{i}.self_attn.self_attn.q_proj.bias", in_b[:256])
        set_k(f"{dp}.decoder.layers.{i}.self_attn.self_attn.k_proj.weight", in_w[256:512])
        set_k(f"{dp}.decoder.layers.{i}.self_attn.self_attn.k_proj.bias", in_b[256:512])
        set_k(f"{dp}.decoder.layers.{i}.self_attn.self_attn.v_proj.weight", in_w[512:])
        set_k(f"{dp}.decoder.layers.{i}.self_attn.self_attn.v_proj.bias", in_b[512:])
        for k in ("linear1", "linear2", "norm"):
            pop_wb(f"{sp}.transformer_ffn_layers.{i}.{k}", f"{dp}.decoder.layers.{i}.ffn.{k}")

    for i in range(2):
        pop_wb(f"task_mlp.layers.{i}", f"task_encoder.task_mlp.layers.{i}.0")

    hf_model.model.load_state_dict(dst, strict=True)


class Adapter(StageAdapter):
    stage_id = "R2"
    model_id = MODEL_ID

    def __init__(self, shortest_edge: int = 1024, longest_edge: int = 2048) -> None:
        self.shortest_edge = shortest_edge
        self.longest_edge = longest_edge
        self.device = torch.device("cpu")
        self.processor: Any = None
        self.model: Any = None
        self.id2label: dict[int, str] = {}
        self.stuff_ids: set[int] = set()

    def classes_targeted(self) -> list[str]:
        return ["road", "sidewalk", "curb", "snow"]

    def setup(self) -> None:
        ckpt_path = _ensure_checkpoint(CKPT_PATH)
        self.id2label = {i: name for i, (name, _) in enumerate(MAPILLARY_CATEGORIES)}
        label2id = {name: i for i, name in self.id2label.items()}
        thing_ids = [i for i, (_, is_thing) in enumerate(MAPILLARY_CATEGORIES) if is_thing]
        self.stuff_ids = {
            i for i, (_, is_thing) in enumerate(MAPILLARY_CATEGORIES) if not is_thing
        }

        cfg = OneFormerConfig.from_pretrained(BASE_HF_REPO)
        cfg.num_classes = 65
        cfg.num_labels = 65
        cfg.ignore_value = 65
        cfg.num_queries = 250
        cfg.id2label = self.id2label
        cfg.label2id = label2id

        model = OneFormerForUniversalSegmentation(cfg)
        _load_oneformer_mapillary_weights(model, ckpt_path)
        self.model = model.to(self.device).eval()

        metadata: dict[str, Any] = {str(k): v for k, v in self.id2label.items()}
        metadata["class_names"] = [self.id2label[i] for i in range(65)]
        metadata["thing_ids"] = thing_ids

        image_processor = OneFormerImageProcessor(
            do_resize=True,
            size={"shortest_edge": self.shortest_edge, "longest_edge": self.longest_edge},
            do_rescale=True,
            do_normalize=True,
            ignore_index=65,
            num_labels=65,
            metadata=metadata,
        )
        tokenizer = CLIPTokenizer.from_pretrained(BASE_HF_REPO)
        self.processor = OneFormerProcessor(
            image_processor=image_processor,
            tokenizer=tokenizer,
            task_seq_length=77,
            max_seq_length=77,
        )

    def predict(self, image_path: Path) -> list[dict[str, Any]]:
        img = Image.open(image_path).convert("RGB")
        inputs = self.processor(
            images=img, task_inputs=["panoptic"], return_tensors="pt"
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model(**inputs)

        pan = self.processor.post_process_panoptic_segmentation(
            outputs,
            target_sizes=[(img.height, img.width)],
            label_ids_to_fuse=self.stuff_ids,
        )[0]
        seg_map = pan["segmentation"].cpu().numpy()
        segments_info = pan["segments_info"]

        seg_id_to_raw: dict[int, str] = {}
        seg_id_to_target: dict[int, str] = {}
        seg_id_to_score: dict[int, float] = {}

        for s in segments_info:
            sid = int(s["id"])
            lid = int(s["label_id"])
            raw_name = self.id2label.get(lid, str(lid))
            target = MAPILLARY_TO_TARGET.get(raw_name)
            if target is not None:
                seg_id_to_raw[sid] = raw_name
                seg_id_to_target[sid] = target
                seg_id_to_score[sid] = float(s.get("score", 1.0))

        instances: list[dict[str, Any]] = []

        for cid in DRAW_ORDER:
            matching_sids = [sid for sid, t in seg_id_to_target.items() if t == cid]
            if not matching_sids:
                continue
            class_mask = np.isin(seg_map, matching_sids)
            if not class_mask.any():
                continue

            num_labels, comp_labels, stats, _ = cv2.connectedComponentsWithStats(
                class_mask.astype(np.uint8), connectivity=8
            )
            min_px = MIN_COMPONENT_PIXELS.get(cid, 64)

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

                present_sids, present_counts = np.unique(
                    seg_map[comp_mask], return_counts=True
                )
                weighted_score = float(
                    sum(
                        seg_id_to_score.get(int(s_id), 1.0) * int(cnt)
                        for s_id, cnt in zip(present_sids, present_counts)
                    )
                    / max(1, int(present_counts.sum()))
                )
                raw_names = sorted(
                    {
                        seg_id_to_raw[int(s_id)]
                        for s_id in present_sids
                        if int(s_id) in seg_id_to_raw
                    }
                )

                instances.append(
                    {
                        "class_id": cid,
                        "score": round(weighted_score, 4),
                        "label_raw": " + ".join(raw_names),
                        "polygon": poly,
                        "rle": _mask_to_rle(comp_mask),
                    }
                )

        return instances
