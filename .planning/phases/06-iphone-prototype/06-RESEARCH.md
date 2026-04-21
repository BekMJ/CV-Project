# Phase 6 Research

## Objective

Ship a credible demoable iPhone workflow without derailing into a full on-device CV port.

## Key Findings

- SwiftUI plus PhotosPicker and a UIKit camera wrapper is the fastest path to a usable prototype.
- A simplified in-app panorama composer is acceptable for the prototype as long as the app workflow is clear and the repo already contains the Python evaluation pipeline for the real algorithm work.
- The mobile prototype needs to stand on its own in the repo, which means creating a verifiable Xcode project instead of leaving only Swift source files.

## Risks to Watch

- Manual Xcode project generation is brittle, so build verification needs to happen immediately after scaffolding.
- The preview composer must be simple enough to keep the prototype reliable while still demonstrating a plausible stitch/export workflow.

