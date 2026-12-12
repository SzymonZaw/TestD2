# Temporal perception feature baseline v0.1

**Status:** implemented baseline; external feature extraction and empirical validity remain open.  
**Scope:** Z4 (perception monitoring), supporting Z2/Z5 data contracts.

## Purpose

`vla_team.feature_temporal` scores changes in a versioned feature representation over time. It combines:
- robust coordinate-wise deviation from nominal feature-space location;
- robust deviation of first-order feature differences from nominal temporal transitions.

Both components use median/MAD (with IQR fallback and a positive scale floor). The final score is the maximum robust z-score divided by a configured saturation value and clipped to [0, 1]. Fit is restricted to nominal training transitions.

## API

- `TemporalPerceptionSample`: episode, robot, step, current and previous feature vectors.
- `fit_temporal_perception_profile(..., feature_extractor_id=...)`: fits on training_nominal only.
- `TemporalPerceptionProfile.score(...)`: scores one transition without labels.

The feature extractor identity is mandatory and must encode a stable version/hash. Mixing feature spaces is rejected. Training identities must be unique. Current/previous vectors must have matching finite dimensions.

## Interpretation and limitations

This is a **feature-space novelty / temporal innovation baseline**, not a semantic detector of object misrecognition, grounding failure, occlusion, or unsafe scene interpretation. The module does not extract features from RGB images. It requires an external frozen encoder and a documented preprocessing pipeline; neither is yet connected to the SmolVLA adapter. A high score is not a causal diagnosis and a low score does not certify correct perception.

The robust score is not a probability. Threshold calibration and held-out evaluation must be performed separately with episode-disjoint splits. The baseline should be compared with image-quality signals, action anomaly, temporal-only and feature-only ablations, and appropriate learned perception monitors.

## Acceptance checks

Unit tests cover nominal transitions, large feature/temporal shifts, non-finite values, dimensions, duplicate identities, split restrictions, and extractor mismatch. These tests validate software behavior only; empirical detection performance remains unmeasured.
