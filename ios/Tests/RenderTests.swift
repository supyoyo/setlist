import SwiftUI
import UIKit
import WidgetKit
import XCTest
@testable import Setlist

/// Draws every version to picture files, so they can be looked at and measured.
@MainActor
final class RenderTests: XCTestCase {
    private var folder: URL {
        let path = ProcessInfo.processInfo.environment["PICTURES"] ?? NSTemporaryDirectory()
        return URL(fileURLWithPath: path, isDirectory: true)
    }

    private func draw(_ version: Version, wide: Bool = true, dark: Bool = false, at seconds: Double? = nil,
                      mode: WidgetRenderingMode = .fullColor, resting: Bool = false, name: String) throws -> UIImage {
        let size = CGSize(width: wide ? 338 : 158, height: 158)
        // Pretend the timers began this long ago.
        let start = Date.now.addingTimeInterval(-60 - (seconds ?? 0))
        let view = RecordWidgetView(version: version, wide: wide, start: start, resting: resting) { $0 }
            .frame(width: size.width, height: size.height)
            .background(mode == .fullColor ? Color.paper : Color.pair(0x5E7F9E, 0x33475C))
            .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
            .environment(\.widgetRenderingMode, mode)
            .environment(\.colorScheme, dark ? .dark : .light)
        let renderer = ImageRenderer(content: view)
        renderer.scale = 3
        let image = try XCTUnwrap(renderer.uiImage)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        try XCTUnwrap(image.pngData()).write(to: folder.appendingPathComponent(name + ".png"))
        return image
    }

    func testFontsAreInstalled() {
        for version in Version.allCases {
            guard let fps = version.framesPerSecond else { continue }
            for layer in 0 ..< fps * 2 {
                let name = String(format: "SetlistTurn%dx%02d", fps, layer)
                XCTAssertNotNil(UIFont(name: name, size: 20), name)
            }
        }
        XCTAssertNotNil(UIFont(name: "SetlistBlink", size: 20))
    }

    func testStills() throws {
        for version in Version.allCases {
            for wide in [false, true] {
                for dark in [false, true] {
                    _ = try draw(version, wide: wide, dark: dark, at: 3.03,
                                 name: "look-\(version.rawValue)-\(wide ? "medium" : "small")-\(dark ? "dark" : "light")")
                }
            }
        }
        for wide in [false, true] {
            let size = wide ? "medium" : "small"
            _ = try draw(.c, wide: wide, mode: .accented, name: "look-C-\(size)-accented")
            _ = try draw(.c, wide: wide, resting: true, name: "look-C-\(size)-resting")
        }
    }

    /// One picture in the middle of each step, for a whole turn and just past the seam.
    func testTurn() throws {
        for (version, fps) in [(Version.b, 8), (.c, 15)] {
            for step in 0 ..< fps * 10 + 3 {
                let middle = (Double(step) + 0.5) / Double(fps)
                _ = try draw(version, at: middle, name: String(format: "turn-%@-%03d", version.rawValue, step))
            }
        }
    }

    func testRefreshKeepsStep() {
        // A refresh at any moment must start on the same ten-second beat.
        for offset in [0.0, 0.4, 9.99, 10, 1234.5] {
            let start = SpinningPrint.start(for: Date(timeIntervalSinceReferenceDate: 800_000_000 + offset))
            XCTAssertEqual(start.timeIntervalSinceReferenceDate.truncatingRemainder(dividingBy: 10), 0)
            XCTAssertLessThan(start.timeIntervalSinceReferenceDate, 800_000_000 + offset - 50)
        }
    }
}
