# Phase 2 Research

## Objective

Expose enough controls and metrics to make algorithm choices falsifiable without turning the repo into a full evaluation framework too early.

## Key Findings

- The current CLI already exposes feature and RANSAC flags, but the metadata is too thin to compare runs cleanly.
- Phase 2 should centralize run configuration and aggregate pair metrics so later phases can consume stable JSON rather than scrape stdout.
- A lightweight batch runner should operate over named configurations and input directories, writing one machine-readable comparison summary.

## Risks to Watch

- SIFT may be unavailable in some OpenCV builds, so failures should be explicit rather than silent.
- Batch evaluation should reuse the core stitch API rather than fork separate logic, or metrics will drift.

