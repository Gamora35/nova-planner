import Foundation
import Vision
import CoreGraphics
import ImageIO
// Reads small parts of game screenshots with macOS Vision, each enlarged: the item list's counts and levels, which the
// whole-screen reading (tools/shot) often misses (nsa.py import-spares).
// build: swiftc -O tools/boxes.swift -o tools/boxes
// usage: tools/boxes < spec    (spec lines, tab-separated: file x y w h k mode: a box in the reference pixels of a
//        2360x1640 screen, as tools/shot gives them, read k times larger; mode "plain", or "binary" for white text made
//        black on white; or "light": no reading, the box's mean brightness 0-255, as for a ticked checkbox)
// prints per spec line: its number, a tab, the text read (lines joined by " | ")

let RW = 2360.0, RH = 1640.0

func load(_ path: String) -> CGImage? {
    guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil) else { return nil }
    return CGImageSourceCreateImageAtIndex(src, 0, nil)
}

func drawn(_ img: CGImage, _ k: Int, binary: Bool) -> CGImage {
    let w = img.width * k + 40, h = img.height * k + 40       // a margin round the text: Vision reads it better
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    let ctx = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1))
    ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
    ctx.interpolationQuality = .high
    ctx.draw(img, in: CGRect(x: 20, y: 20, width: img.width * k, height: img.height * k))
    if binary {
        for i in 0..<(w * h) {
            let r = Int(buf[i * 4]), g = Int(buf[i * 4 + 1]), b = Int(buf[i * 4 + 2])
            let v: UInt8 = (min(r, g, b) > 170 && max(r, g, b) - min(r, g, b) < 60) ? 0 : 255
            buf[i * 4] = v; buf[i * 4 + 1] = v; buf[i * 4 + 2] = v; buf[i * 4 + 3] = 255
        }
    }
    return ctx.makeImage()!
}

func read(_ img: CGImage) -> String {
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["en-US"]
    try? VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
    let obs = (req.results ?? []).sorted { $0.boundingBox.minX < $1.boundingBox.minX }
    return obs.compactMap { $0.topCandidates(1).first?.string }.joined(separator: " | ")
}

// the box's mean brightness (the mean of r, g and b), 0-255
func light(_ img: CGImage) -> Int {
    let w = img.width, h = img.height
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    let ctx = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    var sum = 0
    for i in 0..<(w * h) { sum += Int(buf[i * 4]) + Int(buf[i * 4 + 1]) + Int(buf[i * 4 + 2]) }
    return w * h > 0 ? sum / (3 * w * h) : 0
}

var cache: [String: CGImage] = [:]
var n = 0
while let line = readLine() {
    n += 1
    let p = line.split(separator: "\t", omittingEmptySubsequences: false).map(String.init)
    guard p.count >= 7, let x = Double(p[1]), let y = Double(p[2]), let bw = Double(p[3]), let bh = Double(p[4]),
          let k = Int(p[5]) else { print("\(n)\t"); continue }
    if cache[p[0]] == nil { cache[p[0]] = load(p[0]) }
    guard let img = cache[p[0]] else { print("\(n)\t"); continue }
    let sc = min(Double(img.width) / RW, Double(img.height) / RH)
    let ox = (Double(img.width) - RW * sc) / 2, oy = (Double(img.height) - RH * sc) / 2
    let r = CGRect(x: (x * sc + ox).rounded(), y: (y * sc + oy).rounded(), width: (bw * sc).rounded(), height: (bh * sc).rounded())
    guard let c = img.cropping(to: r) else { print("\(n)\t"); continue }
    if p[6] == "light" {
        print("\(n)\t\(light(c))")
        fflush(stdout)
        continue
    }
    print("\(n)\t" + read(drawn(c, k, binary: p[6] == "binary")))
    fflush(stdout)
}
