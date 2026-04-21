import PhotosUI
import SwiftUI
import UIKit

struct ContentView: View {
    @StateObject private var viewModel = PanoramaViewModel()
    @State private var selectedItems: [PhotosPickerItem] = []

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 20) {
                    workflowCard
                    controlBar
                    sequenceSection
                    previewSection
                }
                .padding(20)
            }
            .navigationTitle("iPanorama")
            .toolbar {
                EditButton()
            }
            .onChange(of: selectedItems) { _, newItems in
                Task {
                    await viewModel.importPhotoItems(newItems)
                    selectedItems = []
                }
            }
            .sheet(isPresented: $viewModel.isShowingCamera) {
                CameraPicker { image in
                    viewModel.addCapturedImage(image)
                }
            }
            .sheet(item: $viewModel.exportedPanorama) { exportedPanorama in
                ShareSheet(activityItems: [exportedPanorama.url])
            }
            .alert(
                "Prototype Message",
                isPresented: Binding(
                    get: { viewModel.errorMessage != nil },
                    set: { if !$0 { viewModel.dismissError() } }
                ),
                actions: {
                    Button("OK", role: .cancel) {
                        viewModel.dismissError()
                    }
                },
                message: {
                    Text(viewModel.errorMessage ?? "")
                }
            )
        }
    }

    private var workflowCard: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Prototype Workflow")
                .font(.headline)
            Text("1. Import or capture overlapping frames.")
            Text("2. Reorder the sequence if needed.")
            Text("3. Generate a stitched preview.")
            Text("4. Export or share the panorama image.")
            Text("This prototype uses a lightweight in-app preview composer. The full research pipeline remains in Python/OpenCV in this repo.")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
        .padding()
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(.thinMaterial, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
    }

    private var controlBar: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 12) {
                PhotosPicker(
                    selection: $selectedItems,
                    maxSelectionCount: 12,
                    selectionBehavior: .ordered,
                    matching: .images
                ) {
                    Label("Import Frames", systemImage: "photo.on.rectangle.angled")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(.borderedProminent)

                Button {
                    viewModel.isShowingCamera = true
                } label: {
                    Label("Capture Frame", systemImage: "camera")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(.bordered)
                .disabled(!UIImagePickerController.isSourceTypeAvailable(.camera))
            }

            HStack(spacing: 12) {
                Button {
                    viewModel.generatePreview()
                } label: {
                    Label("Stitch Preview", systemImage: "sparkles.rectangle.stack")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(.borderedProminent)
                .disabled(viewModel.frames.count < 2)

                Button {
                    viewModel.exportPreview()
                } label: {
                    Label("Export Preview", systemImage: "square.and.arrow.up")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(.bordered)
                .disabled(viewModel.panoramaImage == nil)
            }

            Button(role: .destructive) {
                viewModel.clearSequence()
            } label: {
                Label("Clear Sequence", systemImage: "trash")
            }
            .disabled(viewModel.frames.isEmpty)

            Text("Camera capture requires a physical iPhone. On the simulator, import frames from the photo library and export after generating a preview.")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
    }

    private var sequenceSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                Text("Sequence")
                    .font(.headline)
                Spacer()
                Text("\(viewModel.frames.count) frame\(viewModel.frames.count == 1 ? "" : "s")")
                    .foregroundStyle(.secondary)
            }

            if viewModel.frames.isEmpty {
                placeholderCard(text: "No frames loaded yet. Import images from the photo library or capture them in order.")
            } else {
                LazyVStack(spacing: 10) {
                    ForEach(Array(viewModel.frames.enumerated()), id: \.element.id) { index, frame in
                        HStack(spacing: 12) {
                            Image(uiImage: frame.image)
                                .resizable()
                                .scaledToFill()
                                .frame(width: 76, height: 56)
                                .clipShape(RoundedRectangle(cornerRadius: 10, style: .continuous))

                            VStack(alignment: .leading, spacing: 4) {
                                Text("Frame \(index + 1)")
                                    .font(.subheadline.weight(.semibold))
                                Text(frame.name)
                                    .font(.footnote)
                                    .foregroundStyle(.secondary)
                                    .lineLimit(1)
                            }

                            Spacer()

                            if index > 0 {
                                Button {
                                    viewModel.moveFrames(from: IndexSet(integer: index), to: index - 1)
                                } label: {
                                    Image(systemName: "arrow.up")
                                }
                                .buttonStyle(.borderless)
                            }

                            if index < viewModel.frames.count - 1 {
                                Button {
                                    viewModel.moveFrames(from: IndexSet(integer: index), to: index + 2)
                                } label: {
                                    Image(systemName: "arrow.down")
                                }
                                .buttonStyle(.borderless)
                            }

                            Button(role: .destructive) {
                                viewModel.removeFrames(at: IndexSet(integer: index))
                            } label: {
                                Image(systemName: "trash")
                            }
                            .buttonStyle(.borderless)
                        }
                        .padding(12)
                        .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                    }
                }
            }
        }
    }

    private var previewSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Preview")
                .font(.headline)

            if let panoramaImage = viewModel.panoramaImage {
                Image(uiImage: panoramaImage)
                    .resizable()
                    .scaledToFit()
                    .frame(maxWidth: .infinity)
                    .background(Color.black.opacity(0.04), in: RoundedRectangle(cornerRadius: 20, style: .continuous))
            } else {
                placeholderCard(text: "Generate a preview after loading at least two ordered frames.")
            }
        }
    }

    private func placeholderCard(text: String) -> some View {
        Text(text)
            .font(.body)
            .foregroundStyle(.secondary)
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding()
            .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
    }
}
