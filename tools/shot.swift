import Foundation
import Vision
import CoreGraphics
import ImageIO
// Reads game screenshots for nsa.py import-fight: per file one JSON line with the recognised text and, on a ship's
// screen, its star badges and every item slot (the frame's colour, the art's signature, the level and the size letter).
// Coordinates are in the pixels of a 2360x1640 screenshot (the iPad's), whatever the image's own size and shape: a
// taller screen (the Mac's 4:3 window) has the iPad's layout scaled to its width, a ship screen's upper part (header,
// power) at the top and its lower part (stats, items, skills) at the bottom, other screens centred.
// build: swiftc -O tools/shot.swift -o tools/shot
// usage: tools/shot file...

let RW = 2360.0, RH = 1640.0
let SLOT_X = 674.0, PITCH = 147.6                      // the item slots' centres, left to right
let ROWS: [(String, Double)] = [("engine", 844), ("weapons", 1068), ("armor", 1286), ("units", 1504)]
let SPLIT = 500.0                                       // a ship screen's upper part ends here, its lower part starts

func load(_ path: String) -> CGImage? {
    guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil) else { return nil }
    return CGImageSourceCreateImageAtIndex(src, 0, nil)
}

// the image (or a part of it) drawn at w x h: RGBA bytes
func pixels(_ img: CGImage, _ w: Int, _ h: Int) -> [UInt8] {
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    let ctx = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.interpolationQuality = .medium
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    return buf
}

// white text kept black on white, the rest white: the item levels drawn over the icons' art read better so
func binarized(_ img: CGImage, _ k: Int) -> CGImage {
    let w = img.width * k, h = img.height * k
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    let ctx = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.interpolationQuality = .high
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    for i in 0..<(w * h) {
        let r = Int(buf[i * 4]), g = Int(buf[i * 4 + 1]), b = Int(buf[i * 4 + 2])
        let v: UInt8 = (min(r, g, b) > 185 && max(r, g, b) - min(r, g, b) < 60) ? 0 : 255
        buf[i * 4] = v; buf[i * 4 + 1] = v; buf[i * 4 + 2] = v; buf[i * 4 + 3] = 255
    }
    return ctx.makeImage()!
}

func scaled(_ img: CGImage, _ k: Int) -> CGImage {
    let w = img.width * k, h = img.height * k
    let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.interpolationQuality = .high
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    return ctx.makeImage()!
}

// recognised lines: [y0, x0, y1, x1, text], in reference pixels of the whole screenshot; off = the crop's top left
func ocr(_ img: CGImage, off: (Double, Double) = (0, 0), span: (Double, Double) = (RW, RH), upscale: Int = 1,
         langs: [String] = ["en-US", "zh-Hans"], binary: Bool = false) -> [[Any]] {
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = langs
    let pic = binary ? binarized(img, upscale) : upscale > 1 ? scaled(img, upscale) : img
    try? VNImageRequestHandler(cgImage: pic, options: [:]).perform([req])
    var rows: [[Any]] = []
    for o in req.results ?? [] {
        guard let t = o.topCandidates(1).first else { continue }
        let b = o.boundingBox                          // 0..1, origin at the bottom left
        rows.append([off.1 + (1 - b.maxY) * span.1, off.0 + b.minX * span.0, off.1 + (1 - b.minY) * span.1,
                     off.0 + b.maxX * span.0, t.string])
    }
    rows.sort { ($0[0] as! Double, $0[1] as! Double) < ($1[0] as! Double, $1[1] as! Double) }
    return rows.map { r in [round((r[0] as! Double)), round((r[1] as! Double)), round((r[2] as! Double)), round((r[3] as! Double)), r[4]] }
}

let args = Array(CommandLine.arguments.dropFirst())
for path in args {
    autoreleasepool {
        guard let img = load(path) else {
            print(String(data: try! JSONSerialization.data(withJSONObject: ["file": path, "error": "unreadable"]), encoding: .utf8)!)
            return
        }
        let w = img.width, h = img.height
        let sc = min(Double(w) / RW, Double(h) / RH)    // the layout's scale; what's left over goes to the room below
        let extraX = Double(w) - RW * sc, extraY = Double(h) - RH * sc
        var isShip = false
        // a place of the reference screen on this one, and back
        func toImg(_ x: Double, _ y: Double) -> (Double, Double) {
            (x * sc + extraX / 2, y * sc + (isShip ? (y >= SPLIT ? extraY : 0) : extraY / 2))
        }
        func toRef(_ x: Double, _ y: Double) -> (Double, Double) {
            let dy = isShip ? (y >= SPLIT * sc + extraY / 2 ? extraY : 0) : extraY / 2
            return ((x - extraX / 2) / sc, (y - dy) / sc)
        }
        // a part of the screenshot, in reference pixels
        func crop(_ x: Double, _ y: Double, _ cw: Double, _ ch: Double) -> CGImage? {
            let (ix, iy) = toImg(x, y)
            return img.cropping(to: CGRect(x: ix.rounded(), y: iy.rounded(), width: (cw * sc).rounded(), height: (ch * sc).rounded()))
        }
        func cropOCR(_ x: Double, _ y: Double, _ cw: Double, _ ch: Double, _ k: Int, _ langs: [String] = ["en-US"],
                     binary: Bool = false) -> [[Any]] {
            guard let c = crop(x, y, cw, ch) else { return [] }
            return ocr(c, off: (x, y), span: (cw, ch), upscale: k, langs: langs, binary: binary)
        }
        var out: [String: Any] = ["file": path, "w": w, "h": h]
        let raw = ocr(img, span: (Double(w), Double(h)))  // in this image's pixels, then in the reference screen's
        let text = raw.map { $0[4] as! String }.joined(separator: " ")
        isShip = text.contains("Basic Stats") || text.contains("Ship Component")
        out["lines"] = raw.map { r -> [Any] in
            let (x0, y0) = toRef(r[1] as! Double, r[0] as! Double), (x1, y1) = toRef(r[3] as! Double, r[2] as! Double)
            return [y0.rounded(), x0.rounded(), y1.rounded(), x1.rounded(), r[4]]
        }
        if isShip {
            var ship: [String: Any] = [:]
            // the header (level and hull), the power and leadership line, the stats column: read again, larger
            ship["header"] = cropOCR(380, 30, 760, 100, 2)
            ship["header_b"] = cropOCR(380, 30, 760, 100, 2, binary: true)
            ship["power"] = cropOCR(60, 180, 560, 70, 2)
            ship["power_b"] = cropOCR(60, 180, 560, 70, 2, binary: true)
            ship["stats"] = cropOCR(60, 700, 520, 940, 2)     // the whole list, wherever it's scrolled (it shows 9 of 11 rows)
            ship["skills"] = cropOCR(1590, 760, 740, 880, 1)
            // star badges after the name: runs of orange columns in the header
            let full = pixels(img, w, h)
            let (fx0, fy0) = toImg(380, 40), (fx1, fy1) = toImg(1500, 110)
            let y0 = Int(fy0), y1 = Int(fy1), x0 = Int(fx0), x1 = Int(fx1)
            var col = [Int](repeating: 0, count: w)
            for y in y0..<y1 { for x in x0..<x1 {
                let i = (y * w + x) * 4                    // the buffer's first row is the image's top
                let r = Int(full[i]), g = Int(full[i + 1]), b = Int(full[i + 2])
                if r > 140 && g > 80 && r - b > 60 { col[x] += 1 }
            } }
            var runs: [(Int, Int)] = []
            var start = -1, gap = 0
            for x in x0..<x1 {
                if col[x] >= 3 { if start < 0 { start = x }; gap = 0 }
                else if start >= 0 { gap += 1; if gap > Int(6 * sc) { runs.append((start, x - gap)); start = -1; gap = 0 } }
            }
            if start >= 0 { runs.append((start, x1)) }
            ship["stars"] = runs.filter { $0.1 - $0.0 >= Int(20 * sc) }.count
            // the item slots
            var slots: [[String: Any]] = []
            for (sec, cy) in ROWS {
                for k in 0..<(sec == "weapons" ? 7 : 6) {
                    let cx = SLOT_X + PITCH * Double(k)
                    var s: [String: Any] = ["section": sec, "slot": k, "cx": cx, "cy": cy]
                    if k == 6 {                         // the 7th weapon: a sliver left of the skill panel
                        guard let c = crop(1490, cy - 55, 22, 110) else { continue }
                        let px = pixels(c, 11, 55)
                        var n = 0
                        for i in 0..<(11 * 55) {
                            let r = Double(px[i * 4]) / 255, g = Double(px[i * 4 + 1]) / 255, b = Double(px[i * 4 + 2]) / 255
                            let mx = max(r, g, b), mn = min(r, g, b)
                            if mx >= 0.6 && (mx - mn) / mx >= 0.5 { n += 1 }
                        }
                        s["sliver"] = Double(n) / Double(11 * 55)
                        slots.append(s); continue
                    }
                    guard let icon = crop(cx - 65, cy - 65, 130, 130), let inner = crop(cx - 45, cy - 30, 90, 48) else { continue }
                    let sp = pixels(inner, 18, 9)
                    var sig = ""
                    for i in 0..<(18 * 9) { for c in 0..<3 { sig += String(format: "%02x", sp[i * 4 + c]) } }
                    s["sig"] = sig
                    // the frame's colour: the bright saturated pixels' hue; and the bright grey ones (an empty slot's outline)
                    let fp = pixels(icon, 32, 32)
                    var votes: [String: Int] = [:]
                    var grey = 0
                    for i in 0..<(32 * 32) {
                        let r = Double(fp[i * 4]) / 255, g = Double(fp[i * 4 + 1]) / 255, b = Double(fp[i * 4 + 2]) / 255
                        let mx = max(r, g, b), mn = min(r, g, b)
                        if mx >= 0.7 && (mx - mn) / mx < 0.15 { grey += 1 }
                        if mx < 0.6 || (mx - mn) / mx < 0.5 { continue }
                        var hu = 0.0
                        if mx == r { hu = 60 * (g - b) / (mx - mn) } else if mx == g { hu = 60 * (2 + (b - r) / (mx - mn)) } else { hu = 60 * (4 + (r - g) / (mx - mn)) }
                        if hu < 0 { hu += 360 }
                        let key = hu < 50 ? "orange" : hu < 160 ? "green" : hu < 245 ? "blue" : hu < 320 ? "purple" : "orange"
                        votes[key, default: 0] += 1
                    }
                    s["votes"] = votes
                    s["grey"] = grey
                    s["lv"] = cropOCR(cx - 64, cy + 12, 128, 54, 3).map { $0[4] as! String }.joined(separator: " ")
                    s["lvb"] = cropOCR(cx - 64, cy + 12, 128, 54, 3, binary: true).map { $0[4] as! String }.joined(separator: " ")
                    s["size"] = cropOCR(cx - 26, cy - 66, 52, 50, 4).map { $0[4] as! String }.joined(separator: " ")
                    slots.append(s)
                }
            }
            ship["slots"] = slots
            out["ship"] = ship
        }
        print(String(data: try! JSONSerialization.data(withJSONObject: out), encoding: .utf8)!)
        fflush(stdout)
    }
}
