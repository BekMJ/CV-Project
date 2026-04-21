# Stack Research

**Domain:** mobile-informed panorama stitching research project
**Researched:** 2026-03-29
**Confidence:** HIGH

## Recommended Stack

### Core Technologies

| Technology | Version | Purpose | Why Recommended |
|------------|---------|---------|-----------------|
| Python | 3.11+ | Algorithm prototyping and CLI tooling | Fastest iteration loop for CV experiments and evaluation scripts |
| OpenCV | 4.x | Feature detection, matching, homography, warping, blending primitives | Standard toolbox for panorama and geometric vision workflows |
| NumPy | 1.26+ | Array math and image accumulation | Required glue for transforms, masks, and metrics |
| Swift / SwiftUI | iOS 17+ target | Lightweight mobile prototype | Best fit for a simple capture / preview / export workflow on iPhone |

### Supporting Libraries

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| pytest | 8.x | Smoke testing and regression checks | Use for CLI/library sanity tests and synthetic sequence verification |
| Matplotlib | 3.8+ | Evaluation plots and report figures | Use during the experiment and reporting phases |

### Development Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| `venv` | Isolated Python environment | Keep OpenCV and NumPy versions stable across experiments |
| `pytest` | Automated verification | Pair with small synthetic fixtures before collecting real-world data |

## Alternatives Considered

| Recommended | Alternative | When to Use Alternative |
|-------------|-------------|-------------------------|
| Python/OpenCV | MATLAB | Fine for quick visual experiments, but weaker for long-lived packaging and app handoff |
| SwiftUI prototype | Full UIKit app | Only if camera workflow complexity outgrows a lightweight prototype |

## What NOT to Use

| Avoid | Why | Use Instead |
|-------|-----|-------------|
| Premature GPU or distributed optimization | Adds complexity before algorithm quality is understood | Start with a clean CPU baseline |
| Full on-device-only development first | Slows iteration and obscures algorithm debugging | Validate the algorithm on Mac first |

## Sources

- Project proposal in `docs/proposal.tex`
- Standard course/computer-vision practice for panorama stitching pipelines

---
*Stack research for: panorama stitching project*
*Researched: 2026-03-29*

