# iPanorama Prototype

This directory contains the lightweight iPhone prototype for the project.

## Project

- Xcode project: `ios/iPanoramaPrototype/iPanoramaPrototype.xcodeproj`
- Target: `iPanoramaPrototype`

## Build

```bash
xcodebuild -project ios/iPanoramaPrototype/iPanoramaPrototype.xcodeproj \
  -target iPanoramaPrototype \
  -sdk iphonesimulator \
  CODE_SIGNING_ALLOWED=NO build
```

## Prototype Workflow

1. Import overlapping frames from the photo library or capture them with the camera.
2. Reorder or remove frames in the sequence list.
3. Generate a preview panorama in-app.
4. Export/share the preview image.

## Demo Notes

- Camera capture is available on a physical iPhone. The simulator path is import, reorder, preview, export.
- The export action writes a PNG to a temporary file and opens the system share sheet.
- The prototype is intended to demonstrate the end-user workflow, not replace the Python research pipeline.

## Scope

The iPhone prototype uses a lightweight in-app panorama preview composer for the demo workflow. The full algorithmic stitching, experimentation, and evaluation pipeline remains in the Python/OpenCV code under `src/cvproject/`.
