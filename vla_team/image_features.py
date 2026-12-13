"""Deterministic RGB image feature extraction for the temporal perception baseline.

This is a hand-crafted visual descriptor, not a learned or semantic vision
model. It deliberately has no third-party runtime dependency.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Mapping


@dataclass(frozen=True)
class ExtractedPerceptionFeatures:
    features: tuple[float, ...]
    feature_extractor_id: str
    camera_ids: tuple[str, ...]


class RGBImageFeatureExtractor:
    """Extract normalized RGB moments and spatial cell means from camera frames."""

    algorithm_id = "rgb_moments_spatial_grid_v1"

    def __init__(self, grid_size: int = 4) -> None:
        if isinstance(grid_size, bool) or not isinstance(grid_size, int) or not 1 <= grid_size <= 16:
            raise ValueError("grid_size must be an integer in [1, 16]")
        self.grid_size = grid_size
        self.feature_extractor_id = f"{self.algorithm_id}:grid={grid_size}:rgb01"

    @staticmethod
    def _to_hwc(image, layout="auto"):
        if layout not in ("auto", "CHW", "HWC"):
            raise ValueError("layout must be 'auto', 'CHW', or 'HWC'")
        if callable(getattr(image, "detach", None)):
            image = image.detach()
        if callable(getattr(image, "cpu", None)):
            image = image.cpu()
        if callable(getattr(image, "convert", None)) and callable(getattr(image, "getpixel", None)):
            if layout == "CHW":
                raise ValueError("PIL images use HWC layout")
            image = image.convert("RGB")
            width, height = image.size
            rows = [[image.getpixel((x, y)) for x in range(width)] for y in range(height)]
        else:
            original_shape = getattr(image, "shape", None)
            if callable(getattr(image, "tolist", None)):
                image = image.tolist()
            if not isinstance(image, (list, tuple)) or not image:
                raise ValueError("image must be a non-empty image-like object")
            requested_layout = layout
            inferred_layout = None
            if original_shape is not None:
                try:
                    shape = tuple(int(dimension) for dimension in original_shape)
                except (TypeError, ValueError):
                    shape = ()
                if len(shape) == 3:
                    if shape[0] in (3, 4) and shape[2] not in (3, 4):
                        inferred_layout = "CHW"
                    elif shape[2] in (3, 4) and shape[0] not in (3, 4):
                        inferred_layout = "HWC"
            if requested_layout == "auto":
                layout = inferred_layout
                if layout is None:
                    if (len(image) in (3, 4) and isinstance(image[0], (list, tuple))
                            and image[0] and isinstance(image[0][0], (list, tuple))
                            and len(image[0][0]) not in (3, 4)):
                        layout = "CHW"
                    else:
                        layout = "HWC"
            if layout == "CHW":
                channels = image[:3]
                height, width = len(channels[0]), len(channels[0][0])
                if height == 0 or width == 0 or any(len(c) != height for c in channels):
                    raise ValueError("CHW image has inconsistent dimensions")
                if any(len(row) != width for channel in channels for row in channel):
                    raise ValueError("CHW image has inconsistent row widths")
                rows = [[tuple(channels[c][y][x] for c in range(3))
                         for x in range(width)] for y in range(height)]
            else:
                rows = image
        if not rows or not isinstance(rows[0], (list, tuple)) or not rows[0]:
            raise ValueError("image must have non-empty height and width")
        width = len(rows[0])
        if any(not isinstance(row, (list, tuple)) or len(row) != width for row in rows):
            raise ValueError("image rows must have consistent width")
        result = []
        maximum = 0.0
        for row in rows:
            converted = []
            for pixel in row:
                if not isinstance(pixel, (list, tuple)) or len(pixel) not in (3, 4):
                    raise ValueError("each pixel must contain RGB or RGBA channels")
                rgb = []
                for value in pixel[:3]:
                    if isinstance(value, bool) or not isinstance(value, (int, float)):
                        raise ValueError("pixel channels must be numeric")
                    value = float(value)
                    if not math.isfinite(value) or value < 0 or value > 255:
                        raise ValueError("pixel channels must be finite and in [0, 255]")
                    maximum = max(maximum, value)
                    rgb.append(value)
                converted.append(tuple(rgb))
            result.append(converted)
        scale = 1.0 if maximum <= 1.0 else 255.0
        return [[tuple(channel / scale for channel in pixel) for pixel in row]
                for row in result]

    def extract(self, image, *, layout="auto") -> tuple[float, ...]:
        rows = self._to_hwc(image, layout=layout)
        height, width = len(rows), len(rows[0])
        count = height * width
        means = [0.0, 0.0, 0.0]
        squares = [0.0, 0.0, 0.0]
        for row in rows:
            for pixel in row:
                for channel in range(3):
                    value = pixel[channel]
                    means[channel] += value
                    squares[channel] += value * value
        means = [value / count for value in means]
        stds = [math.sqrt(max(0.0, squares[c] / count - means[c] ** 2))
                for c in range(3)]
        features = [*means, *stds]
        grid = self.grid_size
        for gy in range(grid):
            y0, y1 = gy * height // grid, (gy + 1) * height // grid
            for gx in range(grid):
                x0, x1 = gx * width // grid, (gx + 1) * width // grid
                cell_count = (y1 - y0) * (x1 - x0)
                if cell_count == 0:
                    features.extend((0.0, 0.0, 0.0))
                    continue
                sums = [0.0, 0.0, 0.0]
                for y in range(y0, y1):
                    for x in range(x0, x1):
                        for channel in range(3):
                            sums[channel] += rows[y][x][channel]
                features.extend(value / cell_count for value in sums)
        return tuple(features)

    def extract_cameras(self, cameras: Mapping[str, object]) -> ExtractedPerceptionFeatures:
        if not isinstance(cameras, Mapping) or not cameras:
            raise ValueError("cameras must be a non-empty mapping")
        if any(not isinstance(key, str) or not key.strip() for key in cameras):
            raise ValueError("camera IDs must be non-empty strings")
        camera_ids = tuple(sorted(cameras))
        vectors = [self.extract(cameras[key]) for key in camera_ids]
        dimension = len(vectors[0])
        if any(len(vector) != dimension for vector in vectors):
            raise ValueError("camera feature dimensions are inconsistent")
        extractor_id = self.feature_extractor_id + ":cameras=" + ",".join(camera_ids)
        return ExtractedPerceptionFeatures(
            tuple(value for vector in vectors for value in vector),
            extractor_id, camera_ids,
        )


class TemporalImagePerceptionMonitor:
    """Connect RGB extraction to a fitted temporal profile for online scoring.

    The first frame of each episode initializes state and returns None because
    no temporal transition exists yet. Subsequent frames must be consecutive.
    This monitor is diagnostic only and never changes or executes VLA actions.
    """

    def __init__(self, extractor: RGBImageFeatureExtractor, profile) -> None:
        from .feature_temporal import TemporalPerceptionProfile
        if not isinstance(extractor, RGBImageFeatureExtractor):
            raise TypeError("extractor must be an RGBImageFeatureExtractor")
        if not isinstance(profile, TemporalPerceptionProfile):
            raise TypeError("profile must be a TemporalPerceptionProfile")
        self.extractor = extractor
        self.profile = profile
        self._previous = {}

    def reset_episode(self, episode_id: str, robot_id: str) -> None:
        if not isinstance(episode_id, str) or not episode_id.strip():
            raise ValueError("episode_id must be a non-empty string")
        if not isinstance(robot_id, str) or not robot_id.strip():
            raise ValueError("robot_id must be a non-empty string")
        self._previous.pop((episode_id, robot_id), None)

    def score_frame(self, *, episode_id: str, robot_id: str, step_index: int,
                    cameras: Mapping[str, object]):
        from .feature_temporal import TemporalPerceptionScore
        extracted = self.extractor.extract_cameras(cameras)
        key = (episode_id, robot_id)
        previous = self._previous.get(key)
        if previous is None:
            self._previous[key] = (step_index, extracted)
            return None
        previous_step, previous_extracted = previous
        if step_index != previous_step + 1:
            raise ValueError("image steps must be consecutive; reset episode state after gaps")
        if extracted.feature_extractor_id != previous_extracted.feature_extractor_id:
            raise ValueError("camera set or feature extractor changed within an episode")
        result = self.profile.score(
            episode_id=episode_id,
            robot_id=robot_id,
            step_index=step_index,
            features=extracted.features,
            previous_features=previous_extracted.features,
            feature_extractor_id=extracted.feature_extractor_id,
        )
        self._previous[key] = (step_index, extracted)
        if not isinstance(result, TemporalPerceptionScore):
            raise TypeError("temporal profile returned an unexpected score type")
        return result
