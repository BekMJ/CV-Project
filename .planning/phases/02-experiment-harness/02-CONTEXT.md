# Phase 2 Context

## Phase

Phase 2: Experiment Harness

## Goal

Turn the baseline stitcher into a measurable experiment harness so detector and homography choices can be compared with consistent outputs.

## Must Deliver

- Explicit experiment controls for ORB vs SIFT and RANSAC on/off
- Structured per-run metadata with configuration and aggregate metrics
- A lightweight batch evaluation path that can run multiple configurations deterministically
- Test coverage for the new metrics and batch summary behavior

## Boundaries

- No cylindrical projection yet
- No exposure compensation or improved blending yet
- No large-scale reporting/plot generation yet

