# RGB image feature extractor v0.1

**Status:** implemented deterministic image-to-feature baseline. It is not a semantic vision model and has not been empirically validated against labelled perception failures.

## Implementation

`vla_team.image_features.RGBImageFeatureExtractor` accepts RGB/RGBA frames as PIL images, CHW/HWC tensor-like objects, array-like objects with `tolist()`, or nested HWC Python sequences. It normalizes values from [0, 1] or [0, 255] to RGB [0, 1], ignores alpha, and emits:
- three global RGB channel means;
- three global RGB channel standard deviations;
- mean RGB for each cell of a configurable spatial grid (default 4x4).

The default feature vector has 6 + 3*4*4 = 54 coordinates per camera. Multiple cameras are concatenated in sorted camera-ID order. The returned extractor identity encodes algorithm, grid size, normalization convention, and camera IDs.

No pretrained weights, downloads, external API, or third-party dependency are required. The implementation is deterministic for the same pixel array and configuration.

## Temporal detector integration

Pass the extracted `features` and `feature_extractor_id` into `fit_temporal_perception_profile` / `TemporalPerceptionProfile.score` from `vla_team.feature_temporal`. Train and score with the same camera set, ordering, preprocessing and extractor identity. Camera-set changes fail the identity check rather than silently mixing feature spaces.

## Limitations

This handcrafted descriptor detects coarse color, illumination, spatial-distribution and temporal changes. It does not recognize objects, estimate geometry, infer task semantics, or establish that a VLA has misperceived a scene. A low score does not certify correct perception; a high score can be caused by benign scene changes. The next research step is to compare this inexpensive baseline with a frozen pretrained visual encoder and labelled, controlled perception corruptions using episode-disjoint splits.

## Streaming monitor

`TemporalImagePerceptionMonitor(extractor, profile)` connects camera frames
directly to the temporal profile. The first frame for an episode/robot pair
initializes temporal state and returns `None`; each subsequent consecutive
frame returns a `TemporalPerceptionScore`. Step gaps and camera-set changes
are rejected. Call `reset_episode(episode_id, robot_id)` at episode boundaries.
The monitor is proposal-independent and does not execute or modify robot actions.

Example:

```python
extractor = RGBImageFeatureExtractor(grid_size=4)
monitor = TemporalImagePerceptionMonitor(extractor, fitted_profile)
first = monitor.score_frame(
    episode_id="ep-01", robot_id="robot-1", step_index=0,
    cameras={"top": top_rgb, "wrist": wrist_rgb},
)  # None: initializes temporal state
score = monitor.score_frame(
    episode_id="ep-01", robot_id="robot-1", step_index=1,
    cameras={"top": next_top_rgb, "wrist": next_wrist_rgb},
)
```

The fitted profile must have been trained with the exact same
`feature_extractor_id`, including camera IDs and grid configuration.


## Explicit layout for ambiguous small images

For tensor/array objects with unambiguous three-dimensional shape metadata, the extractor infers CHW or HWC when the channel dimension is distinguishable. Some shapes are inherently ambiguous (for example CHW `(3, H, 3)` versus HWC `(3, W, 3)`). For these inputs, pass `layout="CHW"` or `layout="HWC"` to `extract`; the default is `layout="auto"`. PIL images are treated as HWC.
