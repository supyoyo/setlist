import AppIntents
import SwiftUI
import WidgetKit

@main
struct SetlistWidgets: WidgetBundle {
    var body: some Widget {
        VersionA()
        VersionB()
        VersionC()
        VersionD()
    }
}

struct VersionA: Widget { var body: some WidgetConfiguration { configuration(.a) } }
struct VersionB: Widget { var body: some WidgetConfiguration { configuration(.b) } }
struct VersionC: Widget { var body: some WidgetConfiguration { configuration(.c) } }
struct VersionD: Widget { var body: some WidgetConfiguration { configuration(.d) } }

@MainActor private func configuration(_ version: Version) -> some WidgetConfiguration {
    StaticConfiguration(kind: "record-\(version.rawValue)", provider: Provider()) { entry in
        EntryView(version: version, entry: entry)
    }
    .configurationDisplayName("Record \(version.rawValue)")
    .description("An album cover with its record.")
    .supportedFamilies([.systemSmall, .systemMedium])
    .contentMarginsDisabled()
}

struct Entry: TimelineEntry {
    let date: Date
    var turns = 0
    var resting = false
}

struct Provider: TimelineProvider {
    func placeholder(in context: Context) -> Entry { Entry(date: .now) }
    func getSnapshot(in context: Context, completion: @escaping (Entry) -> Void) { completion(current()) }
    func getTimeline(in context: Context, completion: @escaping (Timeline<Entry>) -> Void) {
        // The timers run by themselves. A few refreshes a day keep them short and notice Low Power Mode.
        completion(Timeline(entries: [current()], policy: .after(.now + 4 * 3600)))
    }
    private func current() -> Entry {
        Entry(date: .now, turns: TurnRecord.count, resting: ProcessInfo.processInfo.isLowPowerModeEnabled)
    }
}

struct EntryView: View {
    let version: Version
    let entry: Entry
    @Environment(\.widgetFamily) private var family

    var body: some View {
        RecordWidgetView(version: version, wide: family == .systemMedium,
                         start: SpinningPrint.start(for: entry.date),
                         turns: entry.turns, resting: entry.resting) { area in
            Button(intent: TurnRecord()) { area }
                .buttonStyle(Quiet())
                .accessibilityLabel(Text("Turn the record"))
        }
        .containerBackground(Color.paper, for: .widget)
    }
}

/// No dimming on touch: the turn itself is the answer.
private struct Quiet: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View { configuration.label }
}

struct TurnRecord: AppIntent {
    static let title: LocalizedStringResource = "Turn the record"
    static let isDiscoverable = false

    static var count: Int { UserDefaults.standard.integer(forKey: "turns") }

    func perform() async throws -> some IntentResult {
        UserDefaults.standard.set(Self.count + 1, forKey: "turns")
        return .result()
    }
}
