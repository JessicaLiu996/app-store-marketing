import Foundation
import AppKit
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

// Deterministic marketing layout. All positions are pixels from the top-left.
// UI image layers use one uniform scale and never redraw their text or icons.
// swift compose.swift /absolute/path/to/layout.json

struct RectSpec: Codable { let x: Double; let y: Double; let width: Double; let height: Double }
struct Canvas: Decodable { let width: Int; let height: Int; let background: String }
struct TextLayer: Decodable {
    let text: String; let font: String; let size: Double; let top: Double
    let color: String; let maxWidth: Double?
}
struct Glow: Decodable {
    let x: Double; let y: Double; let radiusX: Double; let radiusY: Double
    let color: String; let opacity: Double
}
struct Phone: Decodable {
    let source: String; let crop: RectSpec; let x: Double; let top: Double
    let width: Double; let border: Double; let radius: Double; let borderColor: String
}
struct ImageLayer: Decodable {
    let source: String; let crop: RectSpec; let x: Double; let top: Double
    let width: Double; let radius: Double?; let shadowOpacity: Double?
}
struct Fade: Decodable { let startY: Double; let endY: Double; let color: String }
struct Layout: Decodable {
    let canvas: Canvas; let output: String; let texts: [TextLayer]
    let glows: [Glow]?; let phone: Phone; let foreground: [ImageLayer]?
    let fade: Fade; let report: String?
}
enum ComposeError: Error, CustomStringConvertible {
    case invalid(String)
    var description: String { switch self { case .invalid(let text): return text } }
}

func require(_ condition: Bool, _ message: String) throws {
    if !condition { throw ComposeError.invalid(message) }
}
func color(_ hex: String, alpha: Double = 1) throws -> NSColor {
    let cleaned = hex.hasPrefix("#") ? String(hex.dropFirst()) : hex
    guard cleaned.count == 6, let value = UInt32(cleaned, radix: 16) else {
        throw ComposeError.invalid("Invalid RGB color: \(hex)")
    }
    return NSColor(srgbRed: CGFloat((value >> 16) & 255) / 255,
                   green: CGFloat((value >> 8) & 255) / 255,
                   blue: CGFloat(value & 255) / 255, alpha: alpha)
}
func resolve(_ path: String, relativeTo directory: URL) -> URL {
    path.hasPrefix("/") ? URL(fileURLWithPath: path) : directory.appendingPathComponent(path)
}
func sameFileLocation(_ a: URL, _ b: URL) -> Bool {
    let first = a.standardizedFileURL.resolvingSymlinksInPath()
    let second = b.standardizedFileURL.resolvingSymlinksInPath()
    if first.path == second.path { return true }
    // Existing hard links are also one file, even when their paths differ.
    if let firstID = try? first.resourceValues(forKeys: [.fileResourceIdentifierKey]).fileResourceIdentifier as? NSObject,
       let secondID = try? second.resourceValues(forKeys: [.fileResourceIdentifierKey]).fileResourceIdentifier as? NSObject {
        return firstID.isEqual(secondID)
    }
    return false
}

guard CommandLine.arguments.count == 2 else {
    FileHandle.standardError.write(Data("Usage: swift compose.swift /path/to/layout.json\n".utf8))
    exit(2)
}

do {
    let configURL = URL(fileURLWithPath: CommandLine.arguments[1]).standardizedFileURL
    let directory = configURL.deletingLastPathComponent()
    let layout = try JSONDecoder().decode(Layout.self, from: Data(contentsOf: configURL))
    let outputURL = resolve(layout.output, relativeTo: directory).standardizedFileURL
    let reportURL = layout.report.map { resolve($0, relativeTo: directory).standardizedFileURL }
    let sources = [layout.phone.source] + (layout.foreground ?? []).map { $0.source }
    let protectedURLs = [configURL] + sources.map { resolve($0, relativeTo: directory) }
    let destinationURLs = [outputURL] + (reportURL.map { [$0] } ?? [])
    for destination in destinationURLs {
        for protected in protectedURLs {
            try require(!sameFileLocation(destination, protected),
                        "Destination collides with an input: \(destination.path)")
        }
    }
    if let reportURL = reportURL {
        try require(!sameFileLocation(outputURL, reportURL), "PNG and report destinations must be different")
    }
    let w = layout.canvas.width, h = layout.canvas.height
    try require(w > 0 && h > 0, "Canvas must have positive dimensions")
    try require(layout.fade.startY >= 0 && layout.fade.endY > layout.fade.startY && layout.fade.endY <= Double(h), "Fade must end inside the canvas")
    guard let space = CGColorSpace(name: CGColorSpace.sRGB),
          let context = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8,
                                  bytesPerRow: w * 4, space: space,
                                  bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else {
        throw ComposeError.invalid("Cannot make opaque sRGB canvas")
    }
    context.interpolationQuality = .high
    context.setShouldAntialias(true)
    context.setAllowsFontSmoothing(false)
    let canvasRect = CGRect(x: 0, y: 0, width: w, height: h)
    context.setFillColor(try color(layout.canvas.background).cgColor)
    context.fill(canvasRect)
    func rect(x: Double, top: Double, width: Double, height: Double) -> CGRect {
        CGRect(x: x, y: Double(h) - top - height, width: width, height: height)
    }

    // Elliptical low-saturation side light; no texture, UI recoloring or noise.
    for glow in layout.glows ?? [] {
        try require(glow.radiusX > 0 && glow.radiusY > 0 && glow.opacity >= 0 && glow.opacity <= 1, "Invalid glow")
        let colors = [try color(glow.color, alpha: glow.opacity).cgColor,
                      try color(glow.color, alpha: 0).cgColor] as CFArray
        guard let gradient = CGGradient(colorsSpace: space, colors: colors, locations: [0, 1]) else {
            throw ComposeError.invalid("Cannot create side light")
        }
        context.saveGState()
        context.translateBy(x: glow.x, y: Double(h) - glow.y)
        context.scaleBy(x: glow.radiusX, y: glow.radiusY)
        context.drawRadialGradient(gradient, startCenter: .zero, startRadius: 0,
                                   endCenter: .zero, endRadius: 1, options: [])
        context.restoreGState()
    }

    var sourceReport: [[String: Any]] = []
    func croppedImage(_ path: String, crop: RectSpec) throws -> CGImage {
        let sourceURL = resolve(path, relativeTo: directory)
        guard let source = CGImageSourceCreateWithURL(sourceURL as CFURL, nil),
              let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
            throw ComposeError.invalid("Cannot read source: \(sourceURL.path)")
        }
        let properties = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any]
        let orientation = (properties?[kCGImagePropertyOrientation] as? NSNumber)?.intValue ?? 1
        try require(orientation == 1, "Source orientation must be normalized: \(sourceURL.path)")
        try require(crop.x >= 0 && crop.y >= 0 && crop.width > 0 && crop.height > 0 &&
                    crop.x + crop.width <= Double(image.width) && crop.y + crop.height <= Double(image.height),
                    "Crop exceeds source bounds: \(sourceURL.lastPathComponent)")
        for value in [crop.x, crop.y, crop.width, crop.height] {
            try require(value.rounded() == value, "Source crop must use integer pixel coordinates")
        }
        guard let result = image.cropping(to: CGRect(x: crop.x, y: crop.y, width: crop.width, height: crop.height)) else {
            throw ComposeError.invalid("Cannot crop source")
        }
        sourceReport.append(["source": sourceURL.path, "sourceWidth": image.width, "sourceHeight": image.height,
                             "crop": ["x": crop.x, "y": crop.y, "width": crop.width, "height": crop.height]])
        return result
    }

    let phone = layout.phone
    try require(phone.width > 2 * phone.border && phone.border >= 0 && phone.radius > phone.border, "Invalid phone frame")
    let ui = try croppedImage(phone.source, crop: phone.crop)
    let innerWidth = phone.width - 2 * phone.border
    let uiScale = innerWidth / Double(ui.width)
    let innerHeight = Double(ui.height) * uiScale
    let frameHeight = innerHeight + 2 * phone.border
    let phoneBottom = phone.top + frameHeight
    // Do not reveal the bottom frame: it must be outside canvas or below full fade.
    try require(phoneBottom >= Double(h) || phoneBottom - phone.radius >= layout.fade.endY,
                "Phone bottom would be visible; enlarge/crop device or finish fade earlier")
    let frameRect = rect(x: phone.x, top: phone.top, width: phone.width, height: frameHeight)
    context.setFillColor(try color(phone.borderColor).cgColor)
    context.addPath(CGPath(roundedRect: frameRect, cornerWidth: phone.radius, cornerHeight: phone.radius, transform: nil))
    context.fillPath()
    let innerRect = rect(x: phone.x + phone.border, top: phone.top + phone.border,
                         width: innerWidth, height: innerHeight)
    context.saveGState()
    context.addPath(CGPath(roundedRect: innerRect, cornerWidth: phone.radius - phone.border,
                          cornerHeight: phone.radius - phone.border, transform: nil))
    context.clip()
    context.draw(ui, in: innerRect)
    context.restoreGState()

    // Optional enlarged foreground crops: actual source pixels, one uniform scale.
    var foregroundReport: [[String: Any]] = []
    for layer in layout.foreground ?? [] {
        let image = try croppedImage(layer.source, crop: layer.crop)
        try require(layer.width > 0, "Foreground width must be positive")
        let scale = layer.width / Double(image.width)
        let height = Double(image.height) * scale
        let destination = rect(x: layer.x, top: layer.top, width: layer.width, height: height)
        let radius = layer.radius ?? 0
        let path = CGPath(roundedRect: destination, cornerWidth: radius, cornerHeight: radius, transform: nil)
        let shadowOpacity = layer.shadowOpacity ?? 0
        if shadowOpacity > 0 {
            context.saveGState()
            context.setShadow(offset: CGSize(width: 0, height: -8), blur: 24,
                              color: NSColor.black.withAlphaComponent(shadowOpacity).cgColor)
            context.setFillColor(NSColor.white.cgColor)
            context.addPath(path); context.fillPath()
            context.restoreGState()
        }
        context.saveGState(); context.addPath(path); context.clip()
        context.draw(image, in: destination)
        context.restoreGState()
        foregroundReport.append(["source": layer.source, "uniformScale": scale, "width": layer.width, "height": height])
    }

    // Bottom fade is composited over the whole product area and frame.
    let fade = layout.fade
    let fadeColors = [try color(fade.color, alpha: 0).cgColor,
                      try color(fade.color, alpha: 1).cgColor] as CFArray
    let fadeGradient = CGGradient(colorsSpace: space, colors: fadeColors, locations: [0, 1])!
    context.saveGState()
    context.clip(to: rect(x: 0, top: fade.startY, width: Double(w), height: Double(h) - fade.startY))
    context.drawLinearGradient(fadeGradient,
        start: CGPoint(x: 0, y: Double(h) - fade.startY),
        end: CGPoint(x: 0, y: Double(h) - fade.endY), options: [.drawsAfterEndLocation])
    context.restoreGState()

    // Marketing typography only. App screenshot lettering remains original pixels.
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(cgContext: context, flipped: false)
    var textReport: [[String: Any]] = []
    for layer in layout.texts {
        try require(layer.size.isFinite && layer.size > 0, "Text font size must be positive: \(layer.text)")
        try require(layer.top.isFinite && layer.top >= 0, "Text top must be nonnegative: \(layer.text)")
        let maxWidth = layer.maxWidth ?? Double(w) - 120
        try require(maxWidth.isFinite && maxWidth > 0 && maxWidth <= Double(w),
                    "Text maxWidth must be positive and no larger than the canvas: \(layer.text)")
        guard let font = NSFont(name: layer.font, size: layer.size) else {
            throw ComposeError.invalid("Required font is unavailable: \(layer.font)")
        }
        try require(!layer.text.contains("\n"), "Each text layer must be a single line; use separate layers for intentional line breaks")
        let attributes: [NSAttributedString.Key: Any] = [
            .font: font, .foregroundColor: try color(layer.color), .kern: 0
        ]
        let string = NSAttributedString(string: layer.text, attributes: attributes)
        let size = string.size()
        try require(size.width <= maxWidth, "Text is too wide: \(layer.text); measured \(size.width), limit \(maxWidth)")
        try require(layer.top + size.height <= Double(h), "Text extends below the canvas: \(layer.text)")
        let x = (Double(w) - size.width) / 2
        try require(x >= 0 && x + size.width <= Double(w), "Text extends beyond the canvas width: \(layer.text)")
        string.draw(at: NSPoint(x: x, y: Double(h) - layer.top - size.height))
        textReport.append(["text": layer.text, "requestedFont": layer.font, "actualFont": font.fontName,
                           "size": layer.size, "x": x, "top": layer.top, "width": size.width, "height": size.height])
    }
    NSGraphicsContext.restoreGraphicsState()

    try FileManager.default.createDirectory(at: outputURL.deletingLastPathComponent(), withIntermediateDirectories: true)
    guard let image = context.makeImage(),
          let destination = CGImageDestinationCreateWithURL(outputURL as CFURL, UTType.png.identifier as CFString, 1, nil) else {
        throw ComposeError.invalid("Cannot create PNG output")
    }
    CGImageDestinationAddImage(destination, image, nil)
    try require(CGImageDestinationFinalize(destination), "PNG write failed")
    guard let savedSource = CGImageSourceCreateWithURL(outputURL as CFURL, nil),
          let saved = CGImageSourceCreateImageAtIndex(savedSource, 0, nil) else {
        throw ComposeError.invalid("Cannot verify saved PNG")
    }
    try require(saved.width == w && saved.height == h, "Output dimensions do not match configuration")
    try require([CGImageAlphaInfo.none, .noneSkipFirst, .noneSkipLast].contains(saved.alphaInfo), "Output must be opaque")
    try require(saved.colorSpace?.name == CGColorSpace.sRGB, "Output must be sRGB")
    let report: [String: Any] = [
        "output": outputURL.path, "width": w, "height": h, "colorSpace": "sRGB", "hasAlpha": false,
        "sources": sourceReport, "texts": textReport, "foreground": foregroundReport,
        "phone": ["x": phone.x, "top": phone.top, "width": phone.width,
                  "height": frameHeight, "bottom": phoneBottom, "uniformUIScale": uiScale],
        "fade": ["startY": fade.startY, "endY": fade.endY]
    ]
    if let reportURL = reportURL {
        try JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys]).write(to: reportURL)
    }
    print("Rendered \(outputURL.path)")
    print("\(w) × \(h), opaque sRGB PNG; uniform UI scale \(String(format: "%.6f", uiScale)); phone bottom \(String(format: "%.1f", phoneBottom))")
    for item in textReport { print("Font: \(item["actualFont"]!) \(item["size"]!) px — \(item["text"]!)") }
} catch {
    FileHandle.standardError.write(Data("ERROR: \(error)\n".utf8))
    exit(1)
}
