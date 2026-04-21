# Presentation Script — APAP Image Stitching

Target: ~10 minutes (approx. 1,500 words at a relaxed 150 wpm).
Read this from your laptop while the audience sees the slides.
Forward slashes `/` mark natural pause points. **Bold** marks words to emphasize.

**Section dividers** now appear before slides 6, 10, and 12 ("The Method",
"Results", "Discussion \& My Project"). Advance past each one with a beat
of silence or a short transition line like "now let's get into the method."

---

## Slide 1 — Title (~20 sec)

Hi everyone. Today I'm presenting a paper called **As-Projective-As-Possible Image Stitching with Moving DLT**, / by Zaragoza, Chin, Brown, and Suter, / published at CVPR in 2013. / I picked this paper because it directly tackles a failure mode I'm hitting in my course project — / so this is equal parts paper review and personal research. / I'll spend about ten minutes on it and end with a short tie-in to my own work.

---

## Slide 2 — Motivation: when stitching goes wrong (~50 sec)

Let's start with a picture. / On the right you can see a synthetic panorama I stitched using a single homography — / a single 3-by-3 matrix relating the two views. / Look at the text in the overlap region. / You can see two copies of the letters ghosting past each other. / That's the problem I want to motivate.

Classical stitching pipelines — / including the one we built in HW3 — / assume that one global homography is enough to relate every pixel between two views. / That assumption is actually pretty fragile. / It breaks whenever the camera **translates** rather than just rotating, / or whenever the scene has **depth** rather than being a single flat plane. / Real handheld phone captures violate both of those conditions almost always. / The symptom is this: / ghosting, double edges, broken lines right across the seam. / The question APAP answers is: / what do we do instead of a single global homography?

---

## Slide 3 — When does a single homography actually work? (~45 sec)

To be precise about when the classical approach is mathematically valid: / a single three-by-three homography relates two views **exactly** in only two cases. / Case one: / the camera rotates around its optical center, with zero translation. / Case two: / every point in the scene lies on a single plane.

If neither case holds, / a homography is an approximation, / and in a scene with significant depth, it's a bad one. / Think about holding your phone out and sweeping it across a room. / Your wrist naturally swings the camera in an arc, / which means translation. / And the room has walls, people, furniture — / lots of depth. / So both conditions are violated at the same time. / What we need is a warp that **adapts locally** / while still looking like a projection everywhere.

---

## Slide 4 — Recap: solving for H with DLT (~30 sec)

Quick recap, since this is the machinery APAP builds on. / Given pairs of corresponding points between two images in homogeneous coordinates, / each match contributes two rows to a design matrix A. / We stack at least four correspondences and solve A times h equals zero / by taking the right-singular vector of the smallest singular value in the SVD of A. / That gives us one homography — / applied globally to every pixel. / The thing I want you to remember from this slide is the last line: / every pixel shares the same eight degrees of freedom. / That's the constraint APAP will relax.

---

## Slide 5 — Prior approaches to parallax (~45 sec)

Before APAP, people had tried several different things to handle parallax. / AutoStitch from Brown and Lowe stuck with a single homography and cleaned up with bundle adjustment — / still ghosts on parallax. / Gao's dual-homography method allowed two separate planes, which helps when the scene really does have two dominant planes, but fails otherwise. / Lin's smoothly-varying affine used local affine transforms — / but that drops projectivity entirely. / And content-preserving warps from Liu's group were mesh-based, originally built for video stabilization.

APAP's insight is the one-line summary at the bottom of this slide: / **keep a full projective warp everywhere / — just don't force it to be the same projective warp**. / That's the gap it fills.

---

## Slide 6 — Key insight: one H per location (~55 sec)

Here's the main idea. / Instead of fitting one homography and using it everywhere, / APAP produces a **different** homography at every location in the source image. / I'll call that query location x-star.

Three things matter about this formulation. / First — each local homography is still a **full** projective transform, / eight degrees of freedom, no approximation. / Second — the local homographies **vary smoothly** across the image, / so neighboring pixels don't end up with wildly different warps. / Third — near a correspondence, the local warp agrees with the local scene geometry, / and far from correspondences, it degrades gracefully back to a global fit.

The name / "As-Projective-As-Possible" / is a deliberate nod to / "As-Similar-As-Possible" mesh deformation from graphics, / published by Igarashi in 2005. / Same spirit: / stay rigid locally, / but let the answer vary globally.

---

## Slide 7 — Moving DLT (~80 sec)

This is the math slide — / the core contribution. / At every query point x-star, / APAP solves a **weighted** DLT. / Same design matrix A as before, / but now multiplied by a diagonal weight matrix W that depends on x-star.

The weights are shown in the second equation. / Each correspondence i gets a weight equal to a Gaussian of the distance from the correspondence to the query point, / clipped at a floor gamma. / Two knobs to understand here.

Sigma / controls **locality**. / A small sigma means only nearby correspondences contribute, / so the warp adapts aggressively to local geometry. / A large sigma blurs the weights out, / and in the limit you recover a single global homography.

Gamma is a **floor**, / a minimum weight. / Without it, a query point far from every correspondence would have essentially zero-weighted rows — / the system becomes singular and the SVD blows up. / With a small positive floor, / the problem stays well-posed, / and that region smoothly falls back to a global consensus.

You can see this on the right. / That heat map shows the weight field around a query point. / Bright means high weight, dark means floor. / The white dots are correspondences. / For each new query point, / the weights re-center, / and we solve a brand new weighted DLT. / That's why it's called "**moving**" DLT — / the solution moves with x-star.

---

## Slide 8 — Algorithm: grid-based warp (~45 sec)

In practice, / solving a separate SVD for every pixel would be wasteful. / The underlying warp varies smoothly in space, / so we can sample it sparsely and interpolate.

The paper partitions the source image into a grid of cells — / around 100 by 100 is what they report. / For each cell center, / they solve the Moving DLT once, / giving one homography per cell. / Then they warp pixels in each cell using that cell's homography, / with bilinear blending near cell boundaries to keep the overall warp smooth.

All the SVDs are independent, / so this parallelizes trivially across cells. / The actual warp step is then the same cost as any bilinear image resampler. / You can see the cell grid visualization on the right — / each green arrow is a conceptual per-cell warp direction.

---

## Slide 9 — Multi-image: bundle adjustment on top (~30 sec)

Quick slide. / For panoramas of more than two images, / chaining per-pair warps accumulates drift, / exactly like it does in AutoStitch. / So APAP layers bundle adjustment on top. / They use the per-pair Moving DLT warps as initialization, / stack all inlier correspondences across the whole sequence, / and jointly minimize total reprojection error. / Same principle as classical bundle adjustment, / but the variables being optimized are now the cell-wise warp parameters / instead of one matrix per image.

---

## Slide 10 — Results, qualitative (~55 sec)

Let me show you what this buys us. / I synthesized a two-depth scene for this slide. / The buildings in the background are far away, / and the red tree with the green sign is close to the camera. / Views A and B are the same scene from slightly different camera positions.

When I stitch these with a single homography — / which is the best-fit pure translation — / the background aligns beautifully / because I chose the translation to match the far plane. / But look at the red tree. / It ghosts badly, / because its image shift is much larger than the background's — / that's parallax. / No single homography can reconcile both planes at once.

The paper reports that APAP reduces this kind of error substantially across their benchmark scenes — / railtracks, temple, garden — / always lowest RMSE versus single-homography, smoothly-varying affine, dual-homography, AutoStitch, content-preserving warps, and Photosynth.

---

## Slide 11 — Results, quantitative (~40 sec)

On numbers — / the paper uses root mean square symmetric transfer error on held-out correspondences as its main metric. / APAP is consistently lowest / across the benchmark scenes. / The gap is biggest on high-parallax scenes, / and shrinks to essentially zero on nearly-planar ones. / That's a good scaling property: / it doesn't hurt you in the easy case, / it only helps in the hard one.

On cost — / the expensive step is the per-cell SVDs, / but each one is on a tiny two-n-by-nine matrix. / Ten thousand SVDs on a hundred-by-hundred grid / takes seconds on a CPU. / The warping step itself is just bilinear resampling.

---

## Slide 12 — Limitations (~45 sec)

It's important to talk about what APAP **can't** do, / because a method is only useful if you know when it breaks.

First — / correspondence quality still matters. / APAP can only be as good as the matches feeding into it; / outliers still need a RANSAC-style filter upstream. / Second — / extreme parallax still fails. / When the correct answer just isn't any smooth projective warp — / think large foreground motion, / depth discontinuities — / APAP ghosts too. / Third — / APAP warps pixels but doesn't decide which image should **own** a region, / so occlusion handling is left to downstream seam-finding and blending. / And fourth — / the method is parameter-sensitive: / sigma and gamma need to be tuned, / and you can push the warp to look almost global / or almost local / by turning those knobs.

---

## Slide 13 — Follow-up work (~35 sec)

APAP seeded a whole line of spatially-varying warp stitching. / SPHP from 2014 / blends projective warps near the overlap with similarity warps far away, / to avoid distortion at the edges of the panorama. / AANAP from 2015 / combines APAP with a global similarity prior for more natural non-overlap regions. / GSP in 2016 / layers a per-image similarity prior on top. / And seam-driven methods / take a completely different angle — / instead of warping harder, / they pick a smart seam / so only one image contributes to each pixel.

---

## Slide 14 — Relevance to my project, iPanorama (~50 sec)

Now — / why does this matter for me? / My project, iPanorama, is a panorama-stitching pipeline / with an iPhone prototype front-end. / Right now my stitcher uses exactly one homography per image pair, / plus center-frame re-anchoring — / which, honestly, / is exactly the AutoStitch-style baseline APAP compares against.

On my synthetic benchmarks the baseline is fine, / because the test scenes are nearly planar. / Real iPhone captures will break it the same way APAP predicts — / that's essentially the v2 robustness requirement / I wrote into my project proposal. / APAP is a principled upgrade path: / replace the per-pair single homography / with a grid of Moving DLT homographies / and keep everything else — / exposure compensation, feather blending, bundle adjustment — / unchanged. / The key lesson I'm taking from this paper / is **don't force every pixel to share the same eight degrees of freedom**.

---

## Slide 15 — Summary and Q&A (~25 sec)

To wrap up. / Problem: / a single homography ghosts on parallax. / Idea: / a smoothly-varying family of homographies, / one per image location. / Method: / Moving DLT, / weighted DLT with Gaussian distance weights and a floor. / Implementation: / a grid of cells, / one small SVD per cell. / Result: / cleanly handles parallax without abandoning projectivity.

The one-line takeaway: / **preserve projectivity everywhere, / just don't force it to be the same projectivity**. / Thank you — / happy to take questions.

---

## Anticipated Q&A (keep ready)

- **How is this different from a mesh warp?** / Each cell is a full eight-DoF projectivity, not an affine or similarity triangle.
- **Is it real-time?** / A few seconds per pair on CPU. Easily GPU-accelerated.
- **Why not just use a deep-learning matcher like SuperGlue?** / Learned matchers improve the correspondences, but you still need a warp model downstream. APAP is orthogonal and could sit after a learned matcher.
- **Does the sigma have to be tuned per scene?** / The paper reports one sigma works across their benchmarks, but in general it's scene-dependent — a sensitivity knob, not a free parameter.
