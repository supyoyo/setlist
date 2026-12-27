import SwiftUI

/// The print on the record's label, plus faint marks in the grooves, resting at one angle.
struct StillPrint: View {
    let size: CGFloat
    static let restingAngle = Angle.degrees(-28)

    var body: some View {
        Text(verbatim: "0")
            .font(.custom("SetlistTurn8x00", fixedSize: size))
            .glyphBox(size)
            .rotationEffect(Self.restingAngle)
    }
}

/// The same print, turning once every ten seconds.
///
/// Widgets cannot run animations of this length, but they may show a running timer, and the
/// system advances it. Each layer below is a timer whose font draws the print at a new angle
/// instead of a digit. A layer's own font leaves odd seconds empty, and a second timer masks
/// the rest, so every layer is seen for one frame in every two seconds. Together the layers
/// play one after another.
///
/// The idea of masking timers that use picture fonts comes from Bryce Bostwick's
/// WidgetAnimation (https://github.com/brycebostwick/WidgetAnimation). The code, the fonts
/// and the single-frame masks here are new.
struct SpinningPrint: View {
    let size: CGFloat
    let framesPerSecond: Int
    /// Any whole multiple of ten seconds in the past, so a refreshed widget carries on in step.
    let start: Date

    var body: some View {
        let frame = 1 / Double(framesPerSecond)
        ZStack {
            ForEach(0 ..< framesPerSecond * 2, id: \.self) { layer in
                let shown = start.addingTimeInterval(Double(layer) * frame)
                let hidden = start.addingTimeInterval(Double(layer + 1) * frame)
                timer(from: shown, font: String(format: "SetlistTurn%dx%02d", framesPerSecond, layer))
                    .mask { timer(from: hidden.addingTimeInterval(-1), font: "SetlistBlink") }
            }
        }
        .frame(width: size, height: size)
    }

    private func timer(from date: Date, font: String) -> some View {
        Text(date, style: .timer)
            .font(.custom(font, fixedSize: size))
            .glyphBox(size)
    }

    static func start(for now: Date) -> Date {
        let turns = (now.timeIntervalSinceReferenceDate / 10).rounded(.down) - 6
        return Date(timeIntervalSinceReferenceDate: turns * 10)
    }
}

private extension View {
    /// The fonts show only a timer's last character, one em wide. Pin that character to the box.
    func glyphBox(_ size: CGFloat) -> some View {
        self
            .multilineTextAlignment(.trailing)
            .lineLimit(1)
            .environment(\.locale, Locale(identifier: "en_US"))
            .environment(\.layoutDirection, .leftToRight)
            .frame(width: size * 2, height: size, alignment: .trailing)
            .offset(x: -size / 2)
            .frame(width: size, height: size)
            .accessibilityHidden(true)
    }
}
