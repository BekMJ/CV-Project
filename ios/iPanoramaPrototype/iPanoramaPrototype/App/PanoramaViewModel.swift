import Foundation
import PhotosUI
import SwiftUI
import UIKit

struct SequenceFrame: Identifiable, Equatable {
    let id = UUID()
    let name: String
    let image: UIImage
}

struct ExportedPanorama: Identifiable {
    let id = UUID()
    let url: URL
}

@MainActor
final class PanoramaViewModel: ObservableObject {
    @Published private(set) var frames: [SequenceFrame] = []
    @Published private(set) var panoramaImage: UIImage?
    @Published var isShowingCamera = false
    @Published var exportedPanorama: ExportedPanorama?
    @Published var errorMessage: String?

    func importPhotoItems(_ items: [PhotosPickerItem]) async {
        guard !items.isEmpty else { return }

        var importedFrames: [SequenceFrame] = []
        for (index, item) in items.enumerated() {
            guard let data = try? await item.loadTransferable(type: Data.self),
                  let image = UIImage(data: data) else {
                continue
            }
            let name = item.itemIdentifier ?? "imported_\(index + 1)"
            importedFrames.append(SequenceFrame(name: name, image: image))
        }

        if importedFrames.isEmpty {
            errorMessage = "No usable images were loaded from the selected items."
            return
        }

        frames.append(contentsOf: importedFrames)
        if panoramaImage == nil {
            generatePreview()
        }
    }

    func addCapturedImage(_ image: UIImage) {
        frames.append(SequenceFrame(name: "capture_\(frames.count + 1)", image: image))
        if panoramaImage == nil {
            generatePreview()
        }
    }

    func moveFrames(from source: IndexSet, to destination: Int) {
        frames.move(fromOffsets: source, toOffset: destination)
        regenerateIfNeeded()
    }

    func removeFrames(at offsets: IndexSet) {
        frames.remove(atOffsets: offsets)
        regenerateIfNeeded()
    }

    func clearSequence() {
        frames.removeAll()
        panoramaImage = nil
    }

    func generatePreview() {
        panoramaImage = PanoramaComposer.compose(images: frames.map(\.image))
        if panoramaImage == nil && !frames.isEmpty {
            errorMessage = "The prototype preview composer could not build a panorama from the current frames."
        }
    }

    func exportPreview() {
        guard let panoramaImage,
              let data = panoramaImage.pngData() else {
            errorMessage = "Generate a panorama preview before exporting."
            return
        }

        let fileURL = FileManager.default.temporaryDirectory
            .appendingPathComponent("ipanorama-preview-\(UUID().uuidString).png")
        do {
            try data.write(to: fileURL, options: .atomic)
            exportedPanorama = ExportedPanorama(url: fileURL)
        } catch {
            errorMessage = "Export failed: \(error.localizedDescription)"
        }
    }

    func dismissError() {
        errorMessage = nil
    }

    private func regenerateIfNeeded() {
        if frames.isEmpty {
            panoramaImage = nil
        } else {
            generatePreview()
        }
    }
}

