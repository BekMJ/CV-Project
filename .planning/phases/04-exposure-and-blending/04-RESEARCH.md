# Phase 4 Research

## Objective

Reduce obvious overlap seams with pragmatic photometric and blending controls that fit the current experiment harness.

## Key Findings

- The current compositor uses uniform averaging, which is simple but exposes overlap boundaries immediately when brightness differs.
- Scalar gain compensation over overlapping regions is a reasonable first photometric correction for ordered phone captures.
- Distance-transform feathering is a practical improved blend mode because it works with the existing valid masks and avoids a large new dependency surface.

## Risks to Watch

- Exposure gains can become unstable if overlap is too small, so gain estimation needs overlap thresholds and clipping.
- Blend-mode comparison is only useful if batch outputs preserve both photometric and compositing configuration in their metadata.

