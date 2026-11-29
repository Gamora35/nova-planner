import Foundation
import AppKit
import ScreenCaptureKit
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
// Saves the game window each time its screen changes and then holds still (a new screen, or a scroll that stopped),
// for nsa.py capture. It only looks: it never clicks, types or scrolls in the game.
// build: swiftc -O -parse-as-library tools/capture.swift -o tools/capture
// usage: tools/capture folder [seconds between looks] [minutes]   (prints "saved <file>" per frame; Ctrl+C stops)

let GW = 64, GH = 48                    // the frame drawn small, in grey, to compare
let CELL = 4                            // compared in cells of CELL x CELL of those
let DIFF = 10.0                         // a cell whose mean differs by this much (0-255) has changed
let MOVING = 0.20, STILL = 0.04         // this share of the cells changed: the screen moves; at most this: it holds still

func grey(_ img: CGImage) -> [Double] {
    var buf = [UInt8](repeating: 0, count: GW * GH)
    let ctx = CGContext(data: &buf, width: GW, height: GH, bitsPerComponent: 8, bytesPerRow: GW,
                        space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
    ctx.interpolationQuality = .medium
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: GW, height: GH))
    return buf.map { Double($0) }
}

// the share of cells that differ between two small frames
func changed(_ a: [Double], _ b: [Double]) -> Double {
    var n = 0, tot = 0
    for cy in stride(from: 0, to: GH, by: CELL) {
        for cx in stride(from: 0, to: GW, by: CELL) {
            var s = 0.0
            for y in cy..<(cy + CELL) { for x in cx..<(cx + CELL) { s += abs(a[y * GW + x] - b[y * GW + x]) } }
            if s / Double(CELL * CELL) > DIFF { n += 1 }
            tot += 1
        }
    }
    return Double(n) / Double(tot)
}

// the game itself: without the window's title bar (bright rows at the top) and the transparent margin of its frame
func game(_ img: CGImage) -> CGImage {
    let w = img.width, h = img.height
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    let ctx = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    func px(_ x: Int, _ y: Int) -> (Int, Int) {                  // (brightness, alpha); the buffer's first row is the top
        let i = (y * w + x) * 4
        return ((Int(buf[i]) + Int(buf[i + 1]) + Int(buf[i + 2])) / 3, Int(buf[i + 3]))
    }
    var right = w, bottom = h, top = 0
    while right > w / 2 && px(right - 1, h / 2).1 == 0 { right -= 1 }
    while bottom > h / 2 && px(right / 2, bottom - 1).1 == 0 { bottom -= 1 }
    let cols = [right / 4, right / 2, 3 * right / 4]
    if cols.allSatisfy({ px($0, 2).0 > 180 }) {                 // a title bar: down to its last bright row
        while top < h / 8 && cols.contains(where: { px($0, top).0 > 180 }) { top += 1 }
    }
    return img.cropping(to: CGRect(x: 0, y: top, width: right, height: bottom - top)) ?? img
}

func save(_ img: CGImage, _ path: String) -> Bool {
    guard let d = CGImageDestinationCreateWithURL(URL(fileURLWithPath: path) as CFURL, UTType.png.identifier as CFString, 1, nil)
    else { return false }
    CGImageDestinationAddImage(d, img, nil)
    return CGImageDestinationFinalize(d)
}

// the game's largest window on screen: its content (the iPad app's window, without the title bar where it's apart)
func gameWindow() async -> SCWindow? {
    guard let content = try? await SCShareableContent.excludingDesktopWindows(true, onScreenWindowsOnly: true) else { return nil }
    let wins = content.windows.filter {
        let app = ($0.owningApplication?.applicationName ?? "") + " " + ($0.owningApplication?.bundleIdentifier ?? "")
        return app.lowercased().contains("nova") && $0.frame.width > 400 && $0.frame.height > 300
    }
    return wins.min { $0.frame.height < $1.frame.height }    // of the window and its content view, the content
}

@main
struct Capture {
    static func main() async {
        let a = CommandLine.arguments
        guard a.count > 1 else { print("usage: capture folder [seconds] [minutes]"); exit(1) }
        _ = NSApplication.shared                    // the window server connection ScreenCaptureKit needs
        let folder = a[1]
        let every = a.count > 2 ? Double(a[2]) ?? 0.4 : 0.4
        let minutes = a.count > 3 ? Double(a[3]) ?? 0 : 0
        if !CGPreflightScreenCaptureAccess() {
            _ = CGRequestScreenCaptureAccess()
            print("no-permission"); fflush(stdout); exit(2)
        }
        try? FileManager.default.createDirectory(atPath: folder, withIntermediateDirectories: true)
        let start = Date()
        var win: SCWindow? = nil, found = Date.distantPast
        var last: [Double]? = nil, saved: [[Double]] = []
        var moved = true, n = 0
        let existing = (try? FileManager.default.contentsOfDirectory(atPath: folder))?.filter { $0.hasSuffix(".png") }.count ?? 0
        n = existing
        while minutes == 0 || Date().timeIntervalSince(start) < minutes * 60 {
            if win == nil || Date().timeIntervalSince(found) > 5 {     // the window again now and then: it may move
                win = await gameWindow(); found = Date()
                if win == nil { print("no-window"); fflush(stdout) }
            }
            if let w = win {
                let filter = SCContentFilter(desktopIndependentWindow: w)
                let cfg = SCStreamConfiguration()
                cfg.width = Int(filter.contentRect.width * CGFloat(filter.pointPixelScale))
                cfg.height = Int(filter.contentRect.height * CGFloat(filter.pointPixelScale))
                cfg.showsCursor = false
                if let shot = try? await SCScreenshotManager.captureImage(contentFilter: filter, configuration: cfg) {
                    let img = game(shot)
                    let g = grey(img)
                    if let l = last {
                        let c = changed(g, l)
                        if c > MOVING { moved = true }
                        else if moved && c <= STILL {             // it moved, and now holds still: a new view
                            moved = false
                            if !saved.contains(where: { changed(g, $0) <= STILL }) {
                                n += 1
                                let f = String(format: "%@/%04d.png", folder, n)
                                if save(img, f) { saved.append(g); print("saved \(f) \(img.width)x\(img.height)"); fflush(stdout) }
                            }
                        }
                    }
                    last = g
                } else {
                    win = nil
                }
            }
            try? await Task.sleep(nanoseconds: UInt64(every * 1e9))
        }
    }
}
