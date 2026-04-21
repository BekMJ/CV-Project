# Phase 3 Context

## Phase

Phase 3: Projection and Global Alignment

## Goal

Reduce wide-panorama distortion and stabilize multi-image placement by adding cylindrical projection and a shared global reference frame.

## Must Deliver

- Cylindrical projection as an explicit stitch configuration
- Valid-pixel masking so projected images do not introduce black-edge artifacts into matching or blending
- Re-anchored global transforms relative to a shared reference frame
- Metadata and tests that make the new geometry behavior inspectable

## Boundaries

- No exposure compensation yet
- No improved blending yet
- No report-generation work yet

