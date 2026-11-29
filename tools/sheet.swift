import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
import CoreText
// A sheet of icons cut from screenshots, each with its caption, for naming them (nsa.py import-fight).
// build: swiftc -O tools/sheet.swift -o tools/sheet
// usage: tools/sheet out.png columns < spec    (spec lines, tab-separated: file x y w h caption; the caption's "|" breaks
//        its line; x y w h in the image's pixels)

let a = CommandLine.arguments
let out = a[1], cols = Int(a[2]) ?? 8
let T = 150, CAP = 54                                   // a tile, and the room for its caption under it
var tiles: [(CGImage, [String])] = []
var cache: [String: CGImage] = [:]
while let line = readLine() {
    let p = line.split(separator: "\t", omittingEmptySubsequences: false).map(String.init)
    guard p.count >= 6, let x = Double(p[1]), let y = Double(p[2]), let w = Double(p[3]), let h = Double(p[4]) else { continue }
    if cache[p[0]] == nil, let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: p[0]) as CFURL, nil),
       let img = CGImageSourceCreateImageAtIndex(src, 0, nil) { cache[p[0]] = img }
    guard let img = cache[p[0]], let c = img.cropping(to: CGRect(x: x, y: y, width: w, height: h)) else { continue }
    tiles.append((c, p[5].split(separator: "|").map(String.init)))
}
let rows = max(1, (tiles.count + cols - 1) / cols)
let W = cols * (T + 14) + 14, H = rows * (T + CAP + 14) + 14
let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
let bold = CTFontCreateWithName("Helvetica-Bold" as CFString, 20, nil), small = CTFontCreateWithName("Helvetica" as CFString, 14, nil)
for (k, (img, cap)) in tiles.enumerated() {
    let x = 14 + (k % cols) * (T + 14), top = H - 14 - (k / cols + 1) * (T + CAP + 14) + CAP
    ctx.interpolationQuality = .high
    ctx.draw(img, in: CGRect(x: x, y: top, width: T, height: T))
    for (i, s) in cap.prefix(3).enumerated() {
        let at = NSAttributedString(string: s, attributes: [NSAttributedString.Key(kCTFontAttributeName as String): i == 0 ? bold : small,
            NSAttributedString.Key(kCTForegroundColorAttributeName as String): CGColor(red: 0, green: 0, blue: 0, alpha: 1)])
        ctx.textPosition = CGPoint(x: x, y: top - 20 - 16 * i); CTLineDraw(CTLineCreateWithAttributedString(at), ctx)
    }
}
let d = CGImageDestinationCreateWithURL(URL(fileURLWithPath: out) as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(d, ctx.makeImage()!, nil); CGImageDestinationFinalize(d)
print("\(tiles.count) icons")
