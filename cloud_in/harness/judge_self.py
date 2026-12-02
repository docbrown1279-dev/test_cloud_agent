"""Write review.md — self judge stub (agent may replace body)."""

from __future__ import annotations

from pathlib import Path


SKIP_HEADER = "judge_skipped: agent could not reliably review overlays.\n"


def write_judge_skipped(review_path: Path, reason: str = "") -> None:
    review_path.parent.mkdir(parents=True, exist_ok=True)
    body = SKIP_HEADER
    if reason:
        body += f"\nreason: {reason}\n"
    body += "\nOverlays left for human review. No fabricated grades.\n"
    review_path.write_text(body, encoding="utf-8")


def write_review_template(review_path: Path, stage: str, image_stems: list[str]) -> None:
    """Scaffold for the agent to fill; does not invent grades."""
    lines = [
        f"# Review — {stage}",
        "",
        "Fill per-image notes after inspecting overlays. Grades: useful | weak | unusable.",
        "If you cannot judge, replace this file via write_judge_skipped().",
        "",
    ]
    for stem in image_stems:
        lines += [
            f"## {stem}",
            "- visible classes:",
            "- overlay ok / wrong / missed:",
            "- grade:",
            "",
        ]
    lines += ["## Overall", "- recommendation:", ""]
    review_path.parent.mkdir(parents=True, exist_ok=True)
    review_path.write_text("\n".join(lines), encoding="utf-8")
