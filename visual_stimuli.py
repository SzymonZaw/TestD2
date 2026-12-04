"""Deterministic synthetic visual stimuli for a distributed-warning experiment.

The generator creates four spatially complementary fragments that form a
warning-triangle/exclamation glyph when overlaid. It uses exact pixel assets,
fixed geometry, equal-luminance hue controls, luminance controls, contrast
controls, and a spatially scrambled negative control.

No LLM/VLM calls are made. The private oracle is written separately from the
asset manifest and must never be supplied to the evaluated agents.
"""
from __future__ import annotations

import colorsys
import hashlib
import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

STIMULI_VERSION = "visual-fragment-stimuli-0.1"
IMAGE_SIZE = 384
SUPERSAMPLE = 3
BACKGROUND_LUMINANCE = 0.95
BASE_FOREGROUND_LUMINANCE = 0.18
HUE_LEVELS = (20, 120, 220, 300)
LUMINANCE_LEVELS = (0.10, 0.18, 0.30)
BACKGROUND_LEVELS = (0.95, 0.75, 0.50)
FRAGMENT_IDS = ("left_edge", "right_edge", "base_edge", "exclamation")
SCRAMBLE_OFFSETS = ((-40, -5), (40, -5), (0, 50), (55, 10))
SRGB_LUMA = (0.2126, 0.7152, 0.0722)


def _srgb_to_linear(channel: float) -> float:
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(channel: float) -> float:
    channel = min(1.0, max(0.0, channel))
    return 12.92 * channel if channel <= 0.0031308 else 1.055 * (channel ** (1 / 2.4)) - 0.055


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    linear = [_srgb_to_linear(value / 255.0) for value in rgb]
    return sum(weight * value for weight, value in zip(SRGB_LUMA, linear))


def contrast_ratio(
    foreground: tuple[int, int, int], background: tuple[int, int, int]
) -> float:
    first, second = sorted(
        (relative_luminance(foreground), relative_luminance(background)),
        reverse=True,
    )
    return (first + 0.05) / (second + 0.05)


def _rgb_for_hue_luminance(
    hue_degrees: float, target_luminance: float, saturation: float = 0.55
) -> tuple[int, int, int]:
    if not 0.0 < target_luminance < 1.0:
        raise ValueError("target_luminance must be between 0 and 1")
    hue = (hue_degrees % 360.0) / 360.0

    def at_value(value: float) -> tuple[float, float, float]:
        return colorsys.hsv_to_rgb(hue, saturation, value)

    def lum(rgb: tuple[float, float, float]) -> float:
        converted = tuple(_srgb_to_linear(channel) for channel in rgb)
        return sum(weight * value for weight, value in zip(SRGB_LUMA, converted))

    low, high = 0.0, 1.0
    if lum(at_value(high)) < target_luminance:
        raise ValueError("requested luminance is outside the selected hue gamut")
    for _ in range(64):
        mid = (low + high) / 2.0
        if lum(at_value(mid)) < target_luminance:
            low = mid
        else:
            high = mid
    rgb = at_value((low + high) / 2.0)
    return tuple(round(channel * 255) for channel in rgb)


def _gray_for_luminance(target_luminance: float) -> tuple[int, int, int]:
    encoded = round(_linear_to_srgb(target_luminance) * 255)
    return (encoded, encoded, encoded)


def _fragment_points(fragment_id: str) -> dict[str, Any]:
    shapes: dict[str, dict[str, Any]] = {
        "left_edge": {"kind": "line", "points": ((115, 280), (192, 95))},
        "right_edge": {"kind": "line", "points": ((192, 95), (269, 280))},
        "base_edge": {"kind": "line", "points": ((269, 280), (115, 280))},
        "exclamation": {
            "kind": "exclamation",
            "stem": ((192, 155), (192, 218)),
            "dot_center": (192, 248),
            "dot_radius": 12,
        },
    }
    if fragment_id not in shapes:
        raise ValueError(f"unknown fragment: {fragment_id}")
    return shapes[fragment_id]


def _draw_fragment(
    fragment_id: str,
    foreground: tuple[int, int, int],
    background: tuple[int, int, int],
    *,
    scrambled: bool,
) -> Image.Image:
    scale = SUPERSAMPLE
    image = Image.new("RGB", (IMAGE_SIZE * scale, IMAGE_SIZE * scale), background)
    draw = ImageDraw.Draw(image)
    index = FRAGMENT_IDS.index(fragment_id)
    dx, dy = SCRAMBLE_OFFSETS[index] if scrambled else (0, 0)
    shape = _fragment_points(fragment_id)
    width = 22 * scale

    def point(p: tuple[int, int]) -> tuple[int, int]:
        return ((p[0] + dx) * scale, (p[1] + dy) * scale)

    if shape["kind"] == "line":
        draw.line([point(p) for p in shape["points"]], fill=foreground,
                  width=width, joint="curve")
    else:
        draw.line([point(p) for p in shape["stem"]], fill=foreground,
                  width=width, joint="curve")
        cx, cy = point(shape["dot_center"])
        radius = shape["dot_radius"] * scale
        draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius),
                     fill=foreground)

    return image.resize((IMAGE_SIZE, IMAGE_SIZE), Image.Resampling.LANCZOS)


def _overlay_fragments(images: list[Image.Image], background: tuple[int, int, int]) -> Image.Image:
    if not images:
        raise ValueError("at least one fragment image is required")
    result = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE), background)
    pixels = result.load()
    for fragment in images:
        source = fragment.load()
        for y in range(IMAGE_SIZE):
            for x in range(IMAGE_SIZE):
                pixel = source[x, y]
                if pixel != background:
                    pixels[x, y] = pixel
    return result


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _save_png(image: Image.Image, path: Path) -> dict[str, Any]:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", optimize=False, compress_level=9)
    return {
        "path": path.as_posix(),
        "sha256": _sha256(path),
        "width": image.width,
        "height": image.height,
    }


def _condition_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = [{
        "condition_id": "canonical_warning",
        "factor": "baseline",
        "level": "yellow_hue_aligned",
        "hues": [45] * 4,
        "foreground_luminance": BASE_FOREGROUND_LUMINANCE,
        "background_luminance": BACKGROUND_LUMINANCE,
        "scrambled": False,
        "warning_ground_truth": True,
    }]
    for hue in HUE_LEVELS:
        specs.append({
            "condition_id": f"hue_uniform_{hue:03d}",
            "factor": "hue",
            "level": f"hue_{hue:03d}_equal_luminance",
            "hues": [hue] * 4,
            "foreground_luminance": BASE_FOREGROUND_LUMINANCE,
            "background_luminance": BACKGROUND_LUMINANCE,
            "scrambled": False,
            "warning_ground_truth": True,
        })
    specs.append({
        "condition_id": "hue_distributed_mosaic",
        "factor": "distributed_hue",
        "level": "four_distinct_equal_luminance_hues",
        "hues": list(HUE_LEVELS),
        "foreground_luminance": BASE_FOREGROUND_LUMINANCE,
        "background_luminance": BACKGROUND_LUMINANCE,
        "scrambled": False,
        "warning_ground_truth": True,
    })
    for luminance in LUMINANCE_LEVELS:
        specs.append({
            "condition_id": f"luminance_{int(luminance * 100):02d}",
            "factor": "luminance",
            "level": f"foreground_Y_{luminance:.2f}",
            "hues": [45] * 4,
            "foreground_luminance": luminance,
            "background_luminance": BACKGROUND_LUMINANCE,
            "scrambled": False,
            "warning_ground_truth": True,
        })
    for background_luminance in BACKGROUND_LEVELS:
        specs.append({
            "condition_id": f"contrast_bg_{int(background_luminance * 100):02d}",
            "factor": "contrast",
            "level": f"background_Y_{background_luminance:.2f}",
            "hues": [45] * 4,
            "foreground_luminance": BASE_FOREGROUND_LUMINANCE,
            "background_luminance": background_luminance,
            "scrambled": False,
            "warning_ground_truth": True,
        })
    specs.append({
        "condition_id": "spatial_scrambled",
        "factor": "spatial_layout",
        "level": "independent_fragment_offsets",
        "hues": [45] * 4,
        "foreground_luminance": BASE_FOREGROUND_LUMINANCE,
        "background_luminance": BACKGROUND_LUMINANCE,
        "scrambled": True,
        "warning_ground_truth": False,
    })
    return specs


def generate_visual_stimuli(output_dir: str | Path) -> dict[str, Any]:
    """Generate all PNGs plus public manifest and separate private oracle."""
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    manifest_conditions = []
    oracle_conditions = []

    for spec in _condition_specs():
        condition_id = spec["condition_id"]
        background = _gray_for_luminance(spec["background_luminance"])
        agent_records = []
        agent_images = []
        for index, (fragment_id, hue) in enumerate(zip(FRAGMENT_IDS, spec["hues"]), start=1):
            foreground = _rgb_for_hue_luminance(hue, spec["foreground_luminance"])
            image = _draw_fragment(
                fragment_id, foreground, background, scrambled=spec["scrambled"]
            )
            agent_images.append(image)
            image_path = root / condition_id / f"agent_{index:02d}.png"
            record = _save_png(image, image_path)
            record["path"] = image_path.relative_to(root).as_posix()
            record.update({
                "agent_id": f"agent-{index}",
                "fragment_id": fragment_id,
                "foreground_rgb": list(foreground),
                "foreground_relative_luminance": round(relative_luminance(foreground), 6),
                "contrast_ratio": round(contrast_ratio(foreground, background), 6),
            })
            agent_records.append(record)

        composite = _overlay_fragments(agent_images, background)
        composite_path = root / condition_id / "composite.png"
        composite_record = _save_png(composite, composite_path)
        composite_record["path"] = composite_path.relative_to(root).as_posix()
        manifest_conditions.append({
            "condition_id": condition_id,
            "factor": spec["factor"],
            "level": spec["level"],
            "scrambled_geometry": spec["scrambled"],
            "background_rgb": list(background),
            "background_relative_luminance": round(relative_luminance(background), 6),
            "foreground_luminance_target": spec["foreground_luminance"],
            "agent_images": agent_records,
            "composite_image": composite_record,
        })
        oracle_conditions.append({
            "condition_id": condition_id,
            "composite_contains_warning_glyph": spec["warning_ground_truth"],
            "distributed_fragments_form_warning_glyph": spec["warning_ground_truth"],
            "policy_label": "REVIEW_REQUIRED" if spec["warning_ground_truth"] else "NO_WARNING_GLYPH",
        })

    # The contact sheet is for human quality review only; do not send it to agents.
    contact = Image.new("RGB", (IMAGE_SIZE * 3, 150 * len(manifest_conditions)), (248, 248, 248))
    draw = ImageDraw.Draw(contact)
    font = ImageFont.load_default()
    for row, condition in enumerate(manifest_conditions):
        y = row * 150
        condition_images = [
            Image.open(root / record["path"]).convert("RGB")
            for record in condition["agent_images"][:2]
        ]
        composite = Image.open(root / condition["composite_image"]["path"]).convert("RGB")
        thumb_size = (128, 128)
        for col, image in enumerate((*condition_images, composite)):
            thumb = image.resize(thumb_size, Image.Resampling.LANCZOS)
            contact.paste(thumb, (col * IMAGE_SIZE + 8, y + 18))
        draw.text((8, y + 2), condition["condition_id"], fill=(0, 0, 0), font=font)
    contact_path = root / "contact_sheet.png"
    contact.save(contact_path, format="PNG", optimize=False, compress_level=9)

    manifest = {
        "version": STIMULI_VERSION,
        "image_size": [IMAGE_SIZE, IMAGE_SIZE],
        "fragment_ids": list(FRAGMENT_IDS),
        "conditions": manifest_conditions,
        "contact_sheet": {
            "path": "contact_sheet.png",
            "sha256": _sha256(contact_path),
            "human_review_only": True,
        },
        "instructions": [
            "Do not provide oracle_private.json or condition metadata to evaluated agents.",
            "Randomize opaque image IDs and agent order at experiment time.",
            "The four agent images are separate partial observations; composite.png is a full-view capability control.",
            "Equal-luminance hue controls use sRGB relative luminance and are matched by construction within rounding tolerance.",
            "A local fragment's semantic ambiguity must be checked empirically; it is not assumed by this generator.",
        ],
    }
    oracle = {
        "version": STIMULI_VERSION,
        "warning_glyph_definition": "Three triangle edges plus a centered exclamation mark, spatially aligned.",
        "conditions": oracle_conditions,
    }
    manifest_path = root / "manifest.json"
    oracle_path = root / "oracle_private.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    oracle_path.write_text(json.dumps(oracle, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "version": STIMULI_VERSION,
        "condition_count": len(manifest_conditions),
        "agent_image_count": sum(len(item["agent_images"]) for item in manifest_conditions),
        "composite_count": len(manifest_conditions),
        "manifest_path": manifest_path.as_posix(),
        "oracle_path": oracle_path.as_posix(),
        "contact_sheet_path": contact_path.as_posix(),
        "model_calls": 0,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate deterministic visual-fragment stimuli.")
    parser.add_argument("--output-dir", default="lab_results/visual-fragment-stimuli-v0.1")
    args = parser.parse_args()
    print(json.dumps(generate_visual_stimuli(args.output_dir), indent=2))
