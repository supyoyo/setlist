import SwiftUI

struct TestScreen: View {
    @State private var version = Version(rawValue: UserDefaults.standard.string(forKey: "version") ?? "") ?? .a
    @State private var wide = true
    @State private var turns = 0
    @State private var showsDifferences = false

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 32) {
                VStack(alignment: .leading, spacing: 10) {
                    Text("Which record looks best?")
                        .font(.largeTitle.bold())
                    Text("There are four versions of one widget. Keep them on your Home Screen for a week, then choose a letter.")
                        .foregroundStyle(Color.quietInk)
                }
                preview
                add
                watch
                differences
            }
            .padding(.horizontal, 20)
            .padding(.vertical, 24)
        }
        .foregroundStyle(Color.ink)
        .background(Color.pair(0xE4DCD0, 0x000000).ignoresSafeArea())
    }

    private var preview: some View {
        VStack(spacing: 16) {
            GeometryReader { box in
                let shape = wide ? CGSize(width: 338, height: 158) : CGSize(width: 158, height: 158)
                let scale = box.size.width / 338
                RecordWidgetView(version: version, wide: wide, start: SpinningPrint.start(for: .now), turns: turns) { area in
                    Button { turns += 1 } label: { area }
                        .buttonStyle(.plain)
                        .accessibilityLabel(Text("Turn the record"))
                        .accessibilityIdentifier("record")
                }
                .id(version)
                .frame(width: shape.width * scale, height: shape.height * scale)
                .background(Color.paper, in: RoundedRectangle(cornerRadius: 24 * scale, style: .continuous))
                .frame(maxWidth: .infinity)
            }
            .aspectRatio(338 / 158, contentMode: .fit)
            .accessibilityElement(children: .contain)
            .accessibilityIdentifier("preview")

            Picker("Version", selection: $version) {
                ForEach(Version.allCases) { Text(verbatim: $0.rawValue).tag($0) }
            }
            .pickerStyle(.segmented)

            Picker("Size", selection: $wide) {
                Text("Small").tag(false)
                Text("Medium").tag(true)
            }
            .pickerStyle(.segmented)
        }
    }

    private var add: some View {
        section("Add the widgets") {
            step(1, "Touch and hold an empty spot on your Home Screen.")
            step(2, "Tap Edit, then Add Widget.")
            step(3, "Search for Setlist and swipe to a letter.")
            step(4, "Tap Add Widget. Repeat for all four, in the same size.")
        }
    }

    private var watch: some View {
        section("During the week") {
            Text("Look for freezes, jumps or a blank widget.")
            Text("Tap each record once. One of them responds.")
            Text("Note your favorite on the first day and again on the last.")
        }
    }

    private var differences: some View {
        section("The difference") {
            if showsDifferences {
                ForEach(Version.allCases) { item in
                    HStack(alignment: .firstTextBaseline, spacing: 14) {
                        Text(verbatim: item.rawValue).fontWeight(.semibold).frame(width: 18, alignment: .leading)
                        Text(verbatim: item.difference)
                    }
                    .accessibilityElement(children: .combine)
                }
            } else {
                Text("It is fairer to choose before you look.").foregroundStyle(Color.quietInk)
                Button("Show the difference") { showsDifferences = true }
                    .fontWeight(.semibold)
                    .frame(minHeight: 44)
            }
        }
    }

    private func section<Content: View>(_ title: LocalizedStringKey, @ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(title).font(.title3.bold()).accessibilityAddTraits(.isHeader)
            content()
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func step(_ number: Int, _ text: LocalizedStringKey) -> some View {
        HStack(alignment: .firstTextBaseline, spacing: 14) {
            Text(verbatim: "\(number)").fontWeight(.semibold).monospacedDigit().frame(width: 18, alignment: .leading)
            Text(text)
        }
        .accessibilityElement(children: .combine)
    }
}
