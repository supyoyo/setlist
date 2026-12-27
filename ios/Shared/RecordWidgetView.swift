import SwiftUI
import WidgetKit

extension Color {
    static func pair(_ light: UInt32, _ dark: UInt32) -> Color {
        Color(uiColor: UIColor { $0.userInterfaceStyle == .dark ? UIColor(hex: dark) : UIColor(hex: light) })
    }
    static let paper = pair(0xF3EEE6, 0x15161C)
    static let ink = pair(0x1D1B22, 0xF5F1EA)
    static let quietInk = pair(0x5F5A62, 0xB4AFB4)
    static let labelPrint = Color(uiColor: UIColor(hex: 0xF7EEDB))
}

private extension UIColor {
    convenience init(hex: UInt32) {
        self.init(red: CGFloat(hex >> 16 & 255) / 255, green: CGFloat(hex >> 8 & 255) / 255,
                  blue: CGFloat(hex & 255) / 255, alpha: 1)
    }
}

/// One composition at two sizes: a whole, still cover with its record behind it.
struct RecordWidgetView<Tappable: View>: View {
    let version: Version
    let wide: Bool
    let start: Date
    var turns = 0
    /// Set where motion should rest: Low Power Mode and similar.
    var resting = false
    /// Wraps the exposed record, so version D can be tapped.
    @ViewBuilder var tappable: (AnyView) -> Tappable

    @Environment(\.widgetRenderingMode) private var renderingMode
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.isLuminanceReduced) private var luminanceReduced

    private var plain: Bool { renderingMode == .fullColor }
    private var still: Bool { resting || reduceMotion || luminanceReduced || !plain }

    var body: some View {
        GeometryReader { box in
            let s = box.size.height / 158                       // drawn for a 158 point tall widget
            let cover: CGFloat = (wide ? 120 : 80) * s
            let left = 14 * s, top: CGFloat = (wide ? 19 : 14) * s
            let middle = CGPoint(x: (wide ? 156 : 108) * s, y: (wide ? 79 : 54) * s)

            ZStack(alignment: .topLeading) {
                record(cover).position(middle)

                if version == .d {
                    // Only the part of the record that shows is a target.
                    tappable(AnyView(Color.clear.contentShape(Rectangle())))
                        .frame(width: middle.x + cover / 2 - left - cover, height: cover)
                        .offset(x: left + cover, y: top)
                }

                coverImage
                    .frame(width: cover, height: cover)
                    .clipShape(RoundedRectangle(cornerRadius: 4, style: .continuous))
                    .shadow(color: .black.opacity(plain ? 0.25 : 0), radius: 4 * s, y: 3 * s)
                    .offset(x: left, y: top)
                    .allowsHitTesting(false)

                words(s, width: box.size.width)
            }
        }
        .environment(\.layoutDirection, .leftToRight)
    }

    private func record(_ size: CGFloat) -> some View {
        ZStack {
            Image(plain ? "Record" : "RecordGlass").resizable().interpolation(.high)
            Group {
                if let fps = version.framesPerSecond, !still {
                    SpinningPrint(size: size, framesPerSecond: fps, start: start)
                } else {
                    StillPrint(size: size)
                        .rotationEffect(.degrees(360 * Double(turns)))
                        .animation(still ? nil : .timingCurve(0.45, 0, 0.2, 1, duration: 1.9), value: turns)
                }
            }
            .foregroundStyle(plain ? Color.labelPrint : .white.opacity(0.75))
            if plain { Image("RecordTop").resizable().interpolation(.high) }
        }
        .frame(width: size, height: size)
        .accessibilityHidden(true)
    }

    /// iOS turns ordinary pictures white in tinted and clear styles. A cover keeps its colors.
    @ViewBuilder private var coverImage: some View {
        Image("Cover").resizable().widgetAccentedRenderingMode(.fullColor)
            .accessibilityLabel(Text("Album cover"))
    }

    @ViewBuilder private func words(_ s: CGFloat, width: CGFloat) -> some View {
        let letter = Text(verbatim: version.rawValue)
            .font(.system(size: 11 * s, weight: .medium)).foregroundStyle(Color.quietInk)
            .accessibilityLabel(Text("Version \(version.rawValue)"))
        if wide {
            VStack(alignment: .leading, spacing: 3 * s) {
                Text(verbatim: Sample.title).font(.system(size: 15 * s, weight: .semibold))
                    .foregroundStyle(Color.ink).lineLimit(3)
                Text(verbatim: Sample.artist).font(.system(size: 13 * s))
                    .foregroundStyle(Color.quietInk).lineLimit(1).minimumScaleFactor(0.85)
                Spacer(minLength: 0)
                letter.frame(maxWidth: .infinity, alignment: .trailing)
            }
            .frame(width: max(0, width - 242 * s), height: 120 * s, alignment: .topLeading)
            .offset(x: 228 * s, y: 19 * s)
        } else {
            VStack(alignment: .leading, spacing: 1 * s) {
                Text(verbatim: Sample.title).font(.system(size: 13 * s, weight: .semibold))
                    .foregroundStyle(Color.ink).lineLimit(1).minimumScaleFactor(0.85)
                HStack(alignment: .firstTextBaseline) {
                    Text(verbatim: Sample.artist).font(.system(size: 11 * s))
                        .foregroundStyle(Color.quietInk).lineLimit(1)
                    Spacer(minLength: 0)
                    letter
                }
            }
            .frame(width: max(0, width - 28 * s), alignment: .leading)
            .offset(x: 14 * s, y: 108 * s)
        }
    }
}
