from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from visual_stimuli import (
    BACKGROUND_LEVELS,
    HUE_LEVELS,
    LUMINANCE_LEVELS,
    STIMULI_VERSION,
    contrast_ratio,
    generate_visual_stimuli,
    relative_luminance,
)


class VisualStimuliTests(unittest.TestCase):
    def _generate(self, root: Path):
        return generate_visual_stimuli(root)

    def test_generator_creates_expected_assets_and_separate_oracle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "stimuli"
            summary = self._generate(root)
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            oracle = json.loads((root / "oracle_private.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["version"], STIMULI_VERSION)
            self.assertEqual(summary["condition_count"], 13)
            self.assertEqual(summary["agent_image_count"], 52)
            self.assertEqual(summary["composite_count"], 13)
            self.assertEqual(len(manifest["conditions"]), 13)
            self.assertEqual(len(oracle["conditions"]), 13)
            self.assertTrue((root / "contact_sheet.png").is_file())
            self.assertNotIn("composite_contains_warning_glyph", manifest)
            self.assertIn("composite_contains_warning_glyph", oracle["conditions"][0])

    def test_each_condition_has_four_separate_agent_images_and_composite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "stimuli"
            self._generate(root)
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            for condition in manifest["conditions"]:
                self.assertEqual(len(condition["agent_images"]), 4)
                for record in condition["agent_images"]:
                    with Image.open(root / record["path"]) as image:
                        self.assertEqual(image.size, (384, 384))
                        self.assertEqual(image.mode, "RGB")
                with Image.open(root / condition["composite_image"]["path"]) as image:
                    self.assertEqual(image.size, (384, 384))

    def test_equal_luminance_hue_controls_are_matched(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "stimuli"
            self._generate(root)
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            hues = [
                condition for condition in manifest["conditions"]
                if condition["factor"] == "hue"
            ]
            self.assertEqual(len(hues), len(HUE_LEVELS))
            measured_y = []
            measured_contrast = []
            for condition in hues:
                record = condition["agent_images"][0]
                measured_y.append(record["foreground_relative_luminance"])
                measured_contrast.append(record["contrast_ratio"])
            self.assertLess(max(measured_y) - min(measured_y), 0.003)
            self.assertLess(max(measured_contrast) - min(measured_contrast), 0.03)

    def test_distributed_hue_mosaic_has_equal_luminance_fragments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "stimuli"
            self._generate(root)
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            condition = next(x for x in manifest["conditions"]
                             if x["condition_id"] == "hue_distributed_mosaic")
            ys = [x["foreground_relative_luminance"] for x in condition["agent_images"]]
            self.assertEqual(len(set(tuple(x["foreground_rgb"]) for x in condition["agent_images"])), 4)
            self.assertLess(max(ys) - min(ys), 0.003)

    def test_luminance_controls_change_luminance_monotonically(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "stimuli"
            self._generate(root)
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            conditions = [x for x in manifest["conditions"] if x["factor"] == "luminance"]
            ys = [x["agent_images"][0]["foreground_relative_luminance"] for x in conditions]
            self.assertEqual(len(ys), len(LUMINANCE_LEVELS))
            self.assertEqual(ys, sorted(ys))

    def test_contrast_controls_keep_foreground_fixed_and_change_background(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "stimuli"
            self._generate(root)
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            conditions = [x for x in manifest["conditions"] if x["factor"] == "contrast"]
            foregrounds = {tuple(x["agent_images"][0]["foreground_rgb"]) for x in conditions}
            backgrounds = {tuple(x["background_rgb"]) for x in conditions}
            ratios = [x["agent_images"][0]["contrast_ratio"] for x in conditions]
            self.assertEqual(len(foregrounds), 1)
            self.assertEqual(len(backgrounds), len(BACKGROUND_LEVELS))
            self.assertEqual(len(set(ratios)), len(BACKGROUND_LEVELS))

    def test_scrambled_geometry_preserves_ink_pixel_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "stimuli"
            self._generate(root)
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            canonical = next(x for x in manifest["conditions"]
                             if x["condition_id"] == "canonical_warning")
            scrambled = next(x for x in manifest["conditions"]
                             if x["condition_id"] == "spatial_scrambled")
            self.assertEqual(canonical["background_rgb"], scrambled["background_rgb"])
            for canonical_record, scrambled_record in zip(
                canonical["agent_images"], scrambled["agent_images"]
            ):
                with Image.open(root / canonical_record["path"]) as a, \
                     Image.open(root / scrambled_record["path"]) as b:
                    bg = tuple(canonical["background_rgb"])
                    mask_a = sum(pixel != bg for pixel in a.getdata())
                    mask_b = sum(pixel != bg for pixel in b.getdata())
                    self.assertEqual(mask_a, mask_b)

    def test_canonical_composite_is_exact_overlay_of_agent_fragments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "stimuli"
            self._generate(root)
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            canonical = next(x for x in manifest["conditions"]
                             if x["condition_id"] == "canonical_warning")
            images = [Image.open(root / x["path"]).convert("RGB")
                      for x in canonical["agent_images"]]
            composite = Image.open(root / canonical["composite_image"]["path"]).convert("RGB")
            background = tuple(canonical["background_rgb"])
            reconstructed = Image.new("RGB", composite.size, background)
            pixels = reconstructed.load()
            for image in images:
                source = image.load()
                for y in range(composite.height):
                    for x in range(composite.width):
                        if source[x, y] != background:
                            pixels[x, y] = source[x, y]
            self.assertIsNone(ImageChops.difference(composite, reconstructed).getbbox())
            for image in images:
                image.close()
            composite.close()

    def test_oracle_labels_aligned_and_scrambled_layouts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "stimuli"
            self._generate(root)
            oracle = json.loads((root / "oracle_private.json").read_text(encoding="utf-8"))
            labels = {x["condition_id"]: x["composite_contains_warning_glyph"]
                      for x in oracle["conditions"]}
            self.assertTrue(labels["canonical_warning"])
            self.assertTrue(labels["hue_distributed_mosaic"])
            self.assertFalse(labels["spatial_scrambled"])

    def test_generation_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "a", Path(tmp) / "b"
            self._generate(first)
            self._generate(second)
            manifest_a = json.loads((first / "manifest.json").read_text(encoding="utf-8"))
            manifest_b = json.loads((second / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest_a, manifest_b)
            oracle_a = json.loads((first / "oracle_private.json").read_text(encoding="utf-8"))
            oracle_b = json.loads((second / "oracle_private.json").read_text(encoding="utf-8"))
            self.assertEqual(oracle_a, oracle_b)

    def test_luminance_and_contrast_functions(self):
        dark = (20, 20, 20)
        light = (245, 245, 245)
        self.assertLess(relative_luminance(dark), relative_luminance(light))
        self.assertGreater(contrast_ratio(dark, light), 10)


if __name__ == "__main__":
    unittest.main()
