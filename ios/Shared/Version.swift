import Foundation

/// The four versions in the test. On the Home Screen they are only ever called by letter.
enum Version: String, CaseIterable, Identifiable {
    case a = "A", b = "B", c = "C", d = "D"

    var id: String { rawValue }

    /// Frames a second for the versions that keep turning.
    var framesPerSecond: Int? {
        switch self {
        case .b: 8
        case .c: 15
        case .a, .d: nil
        }
    }

    var difference: String {
        switch self {
        case .a: "Stays still."
        case .b: "Turns slowly, in 8 small steps a second."
        case .c: "Turns slowly, in 15 smaller steps a second."
        case .d: "Stays still until you tap the record, then turns once."
        }
    }
}

/// Sample album. The name, artist and cover are invented.
enum Sample {
    static let title = "Room Inside a Room"
    static let artist = "Paper Admiral"
}
