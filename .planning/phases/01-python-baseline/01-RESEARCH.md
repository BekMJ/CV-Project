# Phase 1 Research

## Objective

Deliver the smallest useful panorama baseline that is still debuggable and extensible.

## Key Findings

- Adjacent-image pair matching is the safest first baseline for ordered capture sequences.
- Pairwise debug visualizations are critical because failed homographies are otherwise hard to diagnose.
- A simple average blend is enough for the first executable milestone as long as later phases explicitly improve composition quality.
- Synthetic smoke data is an acceptable early verification path before self-collected image sequences are committed.

## Risks to Watch

- Feature detection may fail on low-texture images; the baseline should fail loudly with helpful errors.
- Incremental transform composition can create odd canvas sizes if a homography is wrong; metadata and debug outputs should expose this quickly.

