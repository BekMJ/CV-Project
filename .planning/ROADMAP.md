# Roadmap: iPanorama

## Overview

The roadmap starts by making the panorama pipeline runnable and debuggable on Mac, then progressively improves geometry, photometric quality, and evaluation rigor before layering on the lightweight iPhone prototype. Each phase is scoped to produce a real artifact the project can build on.

## Phases

- [x] **Phase 1: Baseline Python Stitcher** - Create a runnable CLI stitcher with saved outputs and debug artifacts.
- [x] **Phase 2: Experiment Harness** - Add configurable feature and homography experiments with quantitative metrics.
- [x] **Phase 3: Projection and Global Alignment** - Introduce cylindrical projection and stronger multi-image alignment.
- [x] **Phase 4: Exposure and Blending** - Improve seam quality with exposure compensation and stronger blending.
- [x] **Phase 5: Evaluation and Reporting** - Automate ablations, comparisons, and report-ready outputs.
- [x] **Phase 6: iPhone Prototype** - Build the lightweight capture/import, preview, and export prototype.

## Phase Details

### Phase 1: Baseline Python Stitcher
**Goal**: Deliver a runnable Python/OpenCV baseline that stitches ordered local image sequences, saves panorama outputs, and records enough artifacts to debug failures.
**Depends on**: Nothing (first phase)
**Requirements**: [DATA-01, DATA-02, BASE-01, BASE-02]
**Success Criteria** (what must be TRUE):
  1. User can run one command against a folder of overlapping images and produce a panorama output.
  2. Input ordering, output locations, and run metadata are deterministic and documented.
  3. Pairwise match visualizations are saved for each adjacent image pair.
**Plans**: 2 plans

Plans:
- [x] 01-01: Bootstrap the Python package, CLI entrypoint, and deterministic sequence/artifact handling.
- [x] 01-02: Implement baseline pairwise matching, homography estimation, panorama warping, and smoke verification.

### Phase 2: Experiment Harness
**Goal**: Make algorithm choices measurable by supporting feature and homography ablations with collected metrics.
**Depends on**: Phase 1
**Requirements**: [EXP-01, EXP-02, EXP-03]
**Success Criteria** (what must be TRUE):
  1. User can switch between ORB and SIFT from configuration.
  2. User can toggle RANSAC for homography estimation.
  3. Each run reports runtime, match statistics, and geometric fit quality.
**Plans**: 2 plans

Plans:
- [x] 02-01: Add detector and homography configuration switches.
- [x] 02-02: Emit comparable metrics and batchable run summaries.

### Phase 3: Projection and Global Alignment
**Goal**: Reduce wide-panorama distortion and improve multi-image placement with cylindrical projection and shared-frame alignment.
**Depends on**: Phase 2
**Requirements**: [GEO-01, GEO-02]
**Success Criteria** (what must be TRUE):
  1. User can enable cylindrical projection during stitching.
  2. Multi-image panoramas are assembled in a common frame with reduced drift.
  3. Geometry changes are preserved in output artifacts for comparison.
**Plans**: 2 plans

Plans:
- [x] 03-01: Implement cylindrical projection preprocessing.
- [x] 03-02: Update transform composition and canvas management for stronger global alignment.

### Phase 4: Exposure and Blending
**Goal**: Improve visual seam quality by compensating overlap brightness differences and blending overlaps more smoothly.
**Depends on**: Phase 3
**Requirements**: [COMP-01, COMP-02]
**Success Criteria** (what must be TRUE):
  1. Exposure differences across overlaps are reduced.
  2. User can compare a simple baseline blend and a stronger blend mode.
  3. Side-by-side outputs show fewer seam artifacts than earlier phases.
**Plans**: 2 plans

Plans:
- [x] 04-01: Add exposure compensation over overlap regions.
- [x] 04-02: Add configurable feather and improved blending paths.

### Phase 5: Evaluation and Reporting
**Goal**: Produce repeatable comparisons across sequences, ablations, and native iPhone panoramas.
**Depends on**: Phase 4
**Requirements**: [EVAL-01, EVAL-02]
**Success Criteria** (what must be TRUE):
  1. User can run the pipeline over multiple sequences without manual repetition.
  2. Results are stored in a report-friendly structure with metrics and images.
  3. Native iPhone panorama comparisons can be assembled from saved artifacts.
**Plans**: 2 plans

Plans:
- [x] 05-01: Create a batch evaluation runner and artifact layout.
- [x] 05-02: Produce comparison tables/figures and reporting helpers.

### Phase 6: iPhone Prototype
**Goal**: Demonstrate a lightweight mobile workflow for capture/import, preview, and export of panoramas.
**Depends on**: Phase 5
**Requirements**: [APP-01, APP-02]
**Success Criteria** (what must be TRUE):
  1. User can capture or import an ordered image sequence in the app.
  2. User can preview a stitched panorama result.
  3. User can export the panorama from the prototype workflow.
**Plans**: 3 plans

Plans:
- [x] 06-01: Scaffold the SwiftUI app workflow and image-sequence import/capture.
- [x] 06-02: Integrate preview/export flow around the project pipeline.
- [x] 06-03: Polish the prototype demo path and usage documentation.

## Progress

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Baseline Python Stitcher | 2/2 | Complete | 2026-03-29 |
| 2. Experiment Harness | 2/2 | Complete | 2026-03-29 |
| 3. Projection and Global Alignment | 2/2 | Complete | 2026-03-29 |
| 4. Exposure and Blending | 2/2 | Complete | 2026-03-29 |
| 5. Evaluation and Reporting | 2/2 | Complete | 2026-03-29 |
| 6. iPhone Prototype | 3/3 | Complete | 2026-03-30 |
