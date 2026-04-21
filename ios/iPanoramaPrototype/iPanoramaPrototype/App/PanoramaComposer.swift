import SwiftUI
import UIKit

enum PanoramaComposer {
    static func compose(images: [UIImage]) -> UIImage? {
        guard !images.isEmpty else { return nil }
        let prepared = normalize(images: images)
        guard let first = prepared.first else { return nil }
        if prepared.count == 1 {
            return first
        }

        let overlapFraction: CGFloat = 0.22
        let overlaps = zip(prepared, prepared.dropFirst()).map { previous, current in
            min(previous.size.width, current.size.width) * overlapFraction
        }

        var totalWidth = first.size.width
        for (image, overlap) in zip(prepared.dropFirst(), overlaps) {
            totalWidth += max(image.size.width - overlap, image.size.width * 0.5)
        }
        let canvasSize = CGSize(width: totalWidth, height: first.size.height)
        let renderer = UIGraphicsImageRenderer(size: canvasSize)

        return renderer.image { context in
            var xOffset: CGFloat = 0
            first.draw(in: CGRect(origin: .zero, size: first.size))
            xOffset += first.size.width

            for (index, image) in prepared.dropFirst().enumerated() {
                let overlap = overlaps[index]
                let imageRect = CGRect(
                    x: xOffset - overlap,
                    y: 0,
                    width: image.size.width,
                    height: image.size.height
                )

                context.cgContext.saveGState()
                context.cgContext.setAlpha(0.55)
                image.draw(in: CGRect(
                    x: imageRect.minX,
                    y: imageRect.minY,
                    width: overlap,
                    height: imageRect.height
                ))
                context.cgContext.restoreGState()

                let nonOverlapWidth = image.size.width - overlap
                if nonOverlapWidth > 0 {
                    let sourceRect = CGRect(x: overlap, y: 0, width: nonOverlapWidth, height: image.size.height)
                    if let cropped = image.cropped(to: sourceRect) {
                        cropped.draw(
                            in: CGRect(
                                x: imageRect.minX + overlap,
                                y: 0,
                                width: nonOverlapWidth,
                                height: image.size.height
                            )
                        )
                    } else {
                        image.draw(in: imageRect)
                    }
                }

                xOffset = imageRect.maxX
            }
        }
    }

    private static func normalize(images: [UIImage], targetHeight: CGFloat = 280) -> [UIImage] {
        images.compactMap { image in
            guard image.size.height > 0 else { return nil }
            let scale = targetHeight / image.size.height
            let size = CGSize(width: image.size.width * scale, height: targetHeight)
            let renderer = UIGraphicsImageRenderer(size: size)
            return renderer.image { _ in
                image.draw(in: CGRect(origin: .zero, size: size))
            }
        }
    }
}

private extension UIImage {
    func cropped(to rect: CGRect) -> UIImage? {
        let scaledRect = CGRect(
            x: rect.origin.x * scale,
            y: rect.origin.y * scale,
            width: rect.size.width * scale,
            height: rect.size.height * scale
        ).integral
        guard let cgImage, let cropped = cgImage.cropping(to: scaledRect) else {
            return nil
        }
        return UIImage(cgImage: cropped, scale: scale, orientation: imageOrientation)
    }
}

