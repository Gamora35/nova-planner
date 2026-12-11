import Foundation
import CoreGraphics
import ImageIO
// Signatures of parts of screenshots, for telling pictures apart (the admirals' portraits, nsa.py import-fight): per
// input line the part drawn at n x n pixels, RGB, hex (an empty line where the part can't be cut).
// build: swiftc -O tools/sig.swift -o tools/sig
// usage: tools/sig n < spec    (spec lines, tab-separated: file x y w h, in the image's pixels)

let n = Int(CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : "12") ?? 12
var cache: [String: CGImage] = [:]
while let line = readLine() {
    let p = line.split(separator: "\t", omittingEmptySubsequences: false).map(String.init)
    guard p.count >= 5, let x = Double(p[1]), let y = Double(p[2]), let w = Double(p[3]), let h = Double(p[4]) else {
        print(""); continue
    }
    if cache[p[0]] == nil, let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: p[0]) as CFURL, nil),
       let img = CGImageSourceCreateImageAtIndex(src, 0, nil) { cache[p[0]] = img }
    guard let img = cache[p[0]], let part = img.cropping(to: CGRect(x: x.rounded(), y: y.rounded(), width: w.rounded(), height: h.rounded())) else {
        print(""); continue
    }
    var buf = [UInt8](repeating: 0, count: n * n * 4)
    let ctx = CGContext(data: &buf, width: n, height: n, bitsPerComponent: 8, bytesPerRow: n * 4,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.interpolationQuality = .medium
    ctx.draw(part, in: CGRect(x: 0, y: 0, width: n, height: n))
    var s = ""
    for i in 0..<(n * n) { for c in 0..<3 { s += String(format: "%02x", buf[i * 4 + c]) } }
    print(s)
    fflush(stdout)
}
