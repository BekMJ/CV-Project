# Phase 3 Research

## Objective

Improve geometry without collapsing the simplicity of the current experiment harness.

## Key Findings

- Cylindrical projection is only useful if the pipeline tracks valid pixels; otherwise black margins pollute feature detection and compositing.
- The current cumulative transform chain already provides pairwise geometry, but anchoring everything to the first frame is a weak reference for wider sweeps.
- Re-anchoring to the center frame is a pragmatic improvement that preserves the current pipeline structure while reducing left-edge bias.

## Risks to Watch

- Cylindrical projection can reduce overlap if the focal length is unreasonable, so the chosen value must be recorded in metadata.
- Tests need to validate both configuration recording and the new shared-frame alignment behavior, not just “command exits successfully.”

