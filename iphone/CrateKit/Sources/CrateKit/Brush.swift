import Foundation

public struct Point: Equatable, Sendable { public var x, y: Double; public init(_ x: Double, _ y: Double) { (self.x, self.y) = (x, y) } }
public struct Box: Equatable, Sendable { public var x, y, width, height: Double; public init(_ x: Double, _ y: Double, _ width: Double, _ height: Double) { (self.x, self.y, self.width, self.height) = (x, y, width, height) } }
public struct Shadow: Equatable, Sendable {
    public var color: RGBA
    /// As on a web canvas: the Gaussian's sigma is half of it
    public var blur: Double
    public var down: Double
}
public enum Shape: Equatable, Sendable {
    case box(Box), rounded(Box, Double), circle(Point, Double), ellipse(Box), polygon([Point]), curve(Point, Point, Point, Point)
}
public enum Paint: Equatable, Sendable {
    case color(RGBA)
    case linear(from: Point, to: Point, [(Double, RGBA)])
    /// Circles around one center. `squash` narrows them sideways.
    case radial(center: Point, inner: Double, outer: Double, squash: Double, [(Double, RGBA)])
    public static func == (a: Paint, b: Paint) -> Bool { false }
}
public enum Weight: Sendable { case medium, bold }

/// The few things the crate needs from a drawing system. y grows downward and the unit is the pixel.
/// CoreGraphicsBrush does it on the iPhone, and CrateCheck does it on Linux.
public protocol Brush: AnyObject {
    associatedtype Picture
    func fill(_ shape: Shape, _ paint: Paint, shadow: Shadow?)
    func stroke(_ shape: Shape, _ color: RGBA, width: Double)
    func draw(_ picture: Picture, in box: Box, shadow: Shadow?)
    func draw(_ bitmap: Bitmap, in box: Box)
    /// Repeats a bitmap at its own size over the whole picture
    func tile(_ bitmap: Bitmap, opacity: Double)
    func clipped(to shape: Shape, _ body: () -> Void)
    /// Moves the origin to a point and turns around it, in radians, clockwise
    func turned(around: Point, by: Double, _ body: () -> Void)
    func width(of text: String, size: Double, _ weight: Weight) -> Double
    /// Centered on x, standing on the baseline y
    func write(_ text: String, at: Point, size: Double, _ weight: Weight, _ color: RGBA)
    /// Draws into a new transparent picture
    func picture(width: Int, height: Int, _ body: (Self) -> Void) -> Picture
}
extension Brush {
    func fill(_ shape: Shape, _ color: RGBA) { fill(shape, .color(color), shadow: nil) }
    func fill(_ shape: Shape, _ paint: Paint) { fill(shape, paint, shadow: nil) }
}
