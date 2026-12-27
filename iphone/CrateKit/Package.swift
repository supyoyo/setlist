// swift-tools-version: 5.9
import PackageDescription

var targets: [Target] = [
    .target(name: "CrateKit"),
    .testTarget(name: "CrateKitTests", dependencies: ["CrateKit"]),
]
#if os(Linux)
// Draws the same pictures without an iPhone or a Mac, to compare them with the web app's.
targets += [
    .systemLibrary(name: "CCairo", pkgConfig: "cairo", providers: [.apt(["libcairo2-dev"])]),
    .executableTarget(name: "CrateCheck", dependencies: ["CrateKit", "CCairo"]),
]
#endif

let package = Package(name: "CrateKit", platforms: [.iOS(.v17), .macOS(.v14)], products: [.library(name: "CrateKit", targets: ["CrateKit"])], targets: targets)
