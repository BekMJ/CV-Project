# Feature Research

**Domain:** panorama stitching system
**Researched:** 2026-03-29
**Confidence:** HIGH

## Feature Landscape

### Table Stakes (Users Expect These)

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Ordered image-sequence input | A stitcher is unusable without a simple way to feed overlapping photos | LOW | Folder-based CLI input is enough for the first milestone |
| Baseline panorama generation | Core deliverable of the project | MEDIUM | Needs matching, homography, warping, and overlap handling |
| Saved outputs and diagnostics | Experiments need reproducible artifacts | LOW | Panorama image, match visualizations, and run metadata are enough initially |

### Differentiators (Competitive Advantage)

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Cylindrical projection | Reduces wide-panorama distortion | MEDIUM | Strong upgrade over a plain planar baseline |
| Exposure compensation and stronger blending | Makes seams visibly less distracting | HIGH | Important for qualitative comparisons |
| Variant comparison harness | Makes the project evaluable instead of demo-only | MEDIUM | Enables ORB/SIFT and RANSAC ablations |

### Anti-Features (Commonly Requested, Often Problematic)

| Feature | Why Requested | Why Problematic | Alternative |
|---------|---------------|-----------------|-------------|
| Real-time video stitching from the start | Feels impressive in demos | Too much scope for the course timeline | Use ordered image bursts or short curated sequences |
| Production-native iOS panorama replacement | Sounds like the ideal end state | App complexity can bury the CV work | Keep the app lightweight and use it as a prototype shell |

## MVP Definition

### Launch With (v1)

- [ ] Baseline Python stitcher over local image folders — essential for any later comparison
- [ ] Debug artifacts and saved results — required for evaluation and iteration
- [ ] Experimental hooks for geometry/projection/blending upgrades — enables the rest of the roadmap

### Add After Validation (v1.x)

- [ ] Evaluation runner and comparison tables — add after the baseline pipeline is stable
- [ ] SwiftUI prototype — add after the algorithm workflow is dependable

### Future Consideration (v2+)

- [ ] More advanced scene handling for parallax or dynamic content — defer until the baseline is well-characterized

## Feature Prioritization Matrix

| Feature | User Value | Implementation Cost | Priority |
|---------|------------|---------------------|----------|
| Baseline stitching CLI | HIGH | MEDIUM | P1 |
| ORB/SIFT and RANSAC comparison | HIGH | MEDIUM | P1 |
| Cylindrical projection | HIGH | MEDIUM | P1 |
| Exposure compensation and blending | HIGH | HIGH | P1 |
| Evaluation/report artifacts | HIGH | MEDIUM | P1 |
| iPhone prototype | MEDIUM | HIGH | P2 |

## Sources

- Project proposal in `docs/proposal.tex`

---
*Feature research for: panorama stitching project*
*Researched: 2026-03-29*

