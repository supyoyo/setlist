import XCTest

/// Photographs the app, then puts the real widgets on the simulator's Home Screen and watches them.
final class HomeScreenTests: XCTestCase {
    private let app = XCUIApplication()
    private let home = XCUIApplication(bundleIdentifier: "com.apple.springboard")

    override func setUp() { continueAfterFailure = false }

    private func save(_ name: String) throws {
        let path = ProcessInfo.processInfo.environment["PICTURES"] ?? NSTemporaryDirectory()
        let folder = URL(fileURLWithPath: path, isDirectory: true)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        try XCUIScreen.main.screenshot().pngRepresentation.write(to: folder.appendingPathComponent(name + ".png"))
    }

    private func mark(_ name: String) throws {
        // Lets the workflow find the moment in its screen recording.
        let path = ProcessInfo.processInfo.environment["PICTURES"] ?? NSTemporaryDirectory()
        let file = URL(fileURLWithPath: path).appendingPathComponent("moments.txt")
        let old = (try? String(contentsOf: file, encoding: .utf8)) ?? ""
        try (old + "\(Date().timeIntervalSince1970) \(name)\n").write(to: file, atomically: true, encoding: .utf8)
    }

    func test1App() throws {
        app.launch()
        XCTAssertTrue(app.staticTexts["Which record looks best?"].waitForExistence(timeout: 20))
        for letter in ["A", "B", "C", "D"] {
            app.buttons[letter].tap()
            sleep(1)
            try save("app-\(letter)")
            try mark("app-\(letter)")
            if letter != "A" { sleep(letter == "D" ? 1 : 12) }
        }
        app.buttons["record"].firstMatch.tap()
        sleep(3)
        app.buttons["Small"].tap()
        sleep(1)
        try save("app-small")
        app.swipeUp()
        app.buttons["Show the difference"].tap()
        sleep(1)
        try save("app-end")
    }

    func test2HomeScreen() throws {
        app.launch()
        XCUIDevice.shared.press(.home)
        sleep(2)
        XCUIDevice.shared.press(.home)
        for page in 0 ..< 4 { try add(page: page) }
        XCUIDevice.shared.press(.home)
        sleep(3)
        try save("home-first")
        try mark("home-first")
        sleep(14)
        try save("home-last")
        let turn = home.buttons["Turn the record"].firstMatch
        if turn.waitForExistence(timeout: 5) {
            try mark("home-tap")
            turn.tap()
            sleep(4)
            try save("home-after-tap")
        }
    }

    private func add(page: Int) throws {
        if !home.buttons["Edit"].exists {
            home.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.72)).press(forDuration: 2)
        }
        try tap(["Edit"], step: "edit-\(page)")
        try tap(["Add Widget"], step: "menu-\(page)")
        let search = home.searchFields.firstMatch
        XCTAssertTrue(search.waitForExistence(timeout: 10))
        search.tap()
        search.typeText("Setlist")
        sleep(2)
        try save("gallery-\(page)")
        let found = home.collectionViews.cells.containing(NSPredicate(format: "label CONTAINS 'Setlist'")).firstMatch
        if found.waitForExistence(timeout: 5) { found.tap() } else { home.staticTexts["Setlist"].firstMatch.tap() }
        sleep(2)
        // Each letter has a small and a medium page. Take the mediums.
        for _ in 0 ..< page * 2 + 1 { home.swipeLeft(); usleep(700_000) }
        try save("choose-\(page)")
        let button = home.buttons.matching(NSPredicate(format: "label CONTAINS 'Add Widget'")).firstMatch
        XCTAssertTrue(button.waitForExistence(timeout: 5))
        button.tap()
        sleep(2)
        let done = home.buttons["Done"]
        if done.exists { done.tap() }
        sleep(1)
    }

    private func tap(_ names: [String], step: String) throws {
        for name in names {
            let button = home.buttons[name].firstMatch
            if button.waitForExistence(timeout: 6) { button.tap(); return }
        }
        try save("lost-\(step)")
        try home.debugDescription.write(
            toFile: (ProcessInfo.processInfo.environment["PICTURES"] ?? NSTemporaryDirectory()) + "/lost-\(step).txt",
            atomically: true, encoding: .utf8)
        XCTFail("Could not find \(names) at \(step)")
    }
}
