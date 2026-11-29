import Foundation
import AppKit
import AVFoundation
import CoreImage
import ScreenCaptureKit
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
import Vision
// The game window on the Mac, for nsa.py capture: recorded as a video, then the frames worth reading picked from it.
// It only looks: it never clicks, types or scrolls in the game.
//   record: the game's window into a video (HEVC, FPS frames a second at most), until Ctrl+C or the minutes given
//   frames: from a video, a frame each time the screen changed and then held still (a new screen, or a scroll that
//     stopped), or whose text is mostly new (a list going on scrolling). A screen counts as new by its picture (drawn
//     small: a moving part such as the turning ship doesn't count) or by its text (read quickly: another fleet's name,
//     the next lines of a log), and isn't saved again when a saved one has the same picture and text. Without the
//     window's title bar.
// build: swiftc -O -parse-as-library tools/capture.swift -o tools/capture
// usage: tools/capture record video.mov [minutes]      (prints "recording", then "recorded <seconds>")
//        tools/capture frames video.mov folder [looks a second]     (prints "saved <file> <w>x<h>" per frame)

let FPS = 5
let GW = 64, GH = 48                    // the frame drawn small, in grey, to compare
let CELL = 4                            // compared in cells of CELL x CELL of those
let DIFF = 10.0                         // a cell whose mean differs by this much (0-255) has changed
let MOVING = 0.20, STILL = 0.04         // this share of the cells changed: the screen moves; at most this: it holds still
let SAME_TEXT = 0.9                     // this alike: the same text (a line read a little differently aside)
let NEW_TEXT = 0.5                      // less alike than this with the last saved: mostly new lines (a scroll going on)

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

// the game itself: without the window's title bar (bright rows at the top) and a transparent margin of its frame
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
    func blank(_ x: Int, _ y: Int) -> Bool { let p = px(x, y); return p.1 == 0 || p.0 < 1 }   // transparent (black in a video)
    var right = w, bottom = h, top = 0
    while right > w / 2 && px(right - 1, h / 2).1 == 0 { right -= 1 }
    while bottom > h / 2 && px(right / 2, bottom - 1).1 == 0 { bottom -= 1 }
    let cols = [right / 4, right / 2, 3 * right / 4]
    if cols.allSatisfy({ px($0, 2).0 > 180 }) {                 // a title bar: down to its last bright row
        while top < h / 8 && cols.contains(where: { px($0, top).0 > 180 }) { top += 1 }
    }
    if top > 0 {                                                 // in a video the margin is black: the bar shows its width
        var r = right
        while r > w / 2 && px(r - 1, top / 2).0 < 100 { r -= 1 }
        if r < right && (w - r) < w / 10 && blank(r + (right - r) / 2, h / 2) { right = r }
    }
    return img.cropping(to: CGRect(x: 0, y: top, width: right, height: bottom - top)) ?? img
}

// the text on the screen, read quickly: its lines, as a set
func words(_ img: CGImage) -> Set<String> {
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .fast
    req.usesLanguageCorrection = false
    try? VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
    var out = Set<String>()
    for o in req.results ?? [] {
        if let t = o.topCandidates(1).first?.string.trimmingCharacters(in: .whitespaces), t.count >= 3 { out.insert(t) }
    }
    return out
}

// how alike two screens' text is: the share of their lines both have (1: the same)
func alike(_ a: Set<String>, _ b: Set<String>) -> Double {
    if a.isEmpty && b.isEmpty { return 1 }
    return Double(a.intersection(b).count) / Double(a.union(b).count)
}

func save(_ img: CGImage, _ path: String) -> Bool {
    guard let d = CGImageDestinationCreateWithURL(URL(fileURLWithPath: path) as CFURL, UTType.png.identifier as CFString, 1, nil)
    else { return false }
    CGImageDestinationAddImage(d, img, nil)
    return CGImageDestinationFinalize(d)
}

// which looks at the screen to keep: one each time it moved and then held still, or its text is mostly new
final class Picker {
    var last: [Double]? = nil, lastText = Set<String>(), saved: [([Double], Set<String>)] = []
    var moved = true

    func look(_ img: CGImage) -> Bool {
        let g = grey(img)
        let t = (last.map { changed(g, $0) == 0 } ?? false) ? lastText : words(img)   // the same frame again: its text too
        defer { last = g; lastText = t }
        guard let l = last else { return false }
        let c = changed(g, l), a = alike(t, lastText)
        let still = c <= STILL && a >= SAME_TEXT
        if c > MOVING || a < SAME_TEXT { moved = true }
        let scrolled = !still && !t.isEmpty && (saved.last.map { alike(t, $0.1) < NEW_TEXT } ?? false)
        guard (moved && still) || scrolled else { return false }
        if still { moved = false }
        if saved.contains(where: { changed(g, $0.0) <= STILL && alike(t, $0.1) >= SAME_TEXT }) { return false }
        saved.append((g, t))
        return true
    }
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

// the stream's frames into the video file: only frames whose content is complete (macOS sends none while the screen
// doesn't change: the video holds the last one)
final class Recorder: NSObject, SCStreamOutput {
    let writer: AVAssetWriter, input: AVAssetWriterInput
    var started = false, first = CMTime.zero, last = CMTime.zero

    init(_ url: URL, _ width: Int, _ height: Int) throws {
        try? FileManager.default.removeItem(at: url)
        writer = try AVAssetWriter(outputURL: url, fileType: .mov)
        input = AVAssetWriterInput(mediaType: .video, outputSettings: [
            AVVideoCodecKey: AVVideoCodecType.hevc, AVVideoWidthKey: width, AVVideoHeightKey: height,
            AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 10_000_000, AVVideoExpectedSourceFrameRateKey: FPS,
                                              AVVideoMaxKeyFrameIntervalKey: FPS * 4]])
        input.expectsMediaDataInRealTime = true
        writer.add(input)
    }

    func stream(_ stream: SCStream, didOutputSampleBuffer sb: CMSampleBuffer, of type: SCStreamOutputType) {
        guard type == .screen, sb.isValid,
              let att = CMSampleBufferGetSampleAttachmentsArray(sb, createIfNecessary: false) as? [[SCStreamFrameInfo: Any]],
              let st = att.first?[.status] as? Int, SCFrameStatus(rawValue: st) == .complete else { return }
        if !started {
            writer.startWriting(); writer.startSession(atSourceTime: sb.presentationTimeStamp)
            first = sb.presentationTimeStamp; started = true
        }
        if input.isReadyForMoreMediaData { input.append(sb); last = sb.presentationTimeStamp }
    }

    func finish() async {
        guard started else { writer.cancelWriting(); return }
        input.markAsFinished()
        writer.endSession(atSourceTime: last + CMTime(value: 1, timescale: CMTimeScale(FPS)))
        await writer.finishWriting()
    }
}

func record(_ path: String, _ minutes: Double) async {
    guard let w = await gameWindow() else { print("no-window"); fflush(stdout); exit(3) }
    let filter = SCContentFilter(desktopIndependentWindow: w)
    let cfg = SCStreamConfiguration()
    cfg.width = Int(filter.contentRect.width * CGFloat(filter.pointPixelScale)) / 2 * 2
    cfg.height = Int(filter.contentRect.height * CGFloat(filter.pointPixelScale)) / 2 * 2
    cfg.minimumFrameInterval = CMTime(value: 1, timescale: CMTimeScale(FPS))
    cfg.pixelFormat = kCVPixelFormatType_32BGRA
    cfg.showsCursor = false
    cfg.queueDepth = 8
    let rec: Recorder
    do { rec = try Recorder(URL(fileURLWithPath: path), cfg.width, cfg.height) } catch { print("error \(error)"); exit(4) }
    let stream = SCStream(filter: filter, configuration: cfg, delegate: nil)
    let q = DispatchQueue(label: "capture")
    do {
        try stream.addStreamOutput(rec, type: .screen, sampleHandlerQueue: q)
        try await stream.startCapture()
    } catch { print("error \(error)"); exit(4) }
    print("recording \(cfg.width)x\(cfg.height)"); fflush(stdout)
    // Ctrl+C (or the minutes) stops it; the video is finished properly either way
    signal(SIGINT, SIG_IGN); signal(SIGTERM, SIG_IGN)
    await withCheckedContinuation { (done: CheckedContinuation<Void, Never>) in
        var resumed = false
        let stop = { q.async { if !resumed { resumed = true; done.resume() } } }
        let s1 = DispatchSource.makeSignalSource(signal: SIGINT, queue: q), s2 = DispatchSource.makeSignalSource(signal: SIGTERM, queue: q)
        s1.setEventHandler(handler: stop); s2.setEventHandler(handler: stop)
        s1.resume(); s2.resume()
        objc_setAssociatedObject(stream, "signals", [s1, s2], .OBJC_ASSOCIATION_RETAIN)
        if minutes > 0 { q.asyncAfter(deadline: .now() + minutes * 60, execute: stop) }
    }
    try? await stream.stopCapture()
    await q.asyncBarrier()
    await rec.finish()
    print("recorded \(String(format: "%.0f", (rec.last - rec.first).seconds))"); fflush(stdout)
}

extension DispatchQueue {
    func asyncBarrier() async { await withCheckedContinuation { c in self.async(flags: .barrier) { c.resume() } } }
}

func frames(_ path: String, _ folder: String, _ perSecond: Double) async {
    let asset = AVURLAsset(url: URL(fileURLWithPath: path))
    guard let track = try? await asset.loadTracks(withMediaType: .video).first, let reader = try? AVAssetReader(asset: asset) else {
        print("error cannot read \(path)"); exit(5)
    }
    let out = AVAssetReaderTrackOutput(track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
    out.alwaysCopiesSampleData = false
    reader.add(out)
    reader.startReading()
    try? FileManager.default.createDirectory(atPath: folder, withIntermediateDirectories: true)
    let ci = CIContext()
    let picker = Picker()
    var n = (try? FileManager.default.contentsOfDirectory(atPath: folder))?.filter { $0.hasSuffix(".png") }.count ?? 0
    var cur: CGImage? = nil, next = 0.0
    let step = 1.0 / perSecond
    func look(_ img: CGImage) {
        if picker.look(img) {
            n += 1
            let f = String(format: "%@/%04d.png", folder, n)
            if save(img, f) { print("saved \(f) \(img.width)x\(img.height)"); fflush(stdout) }
        }
    }
    // each look sees the frame on screen at its time: a screen held still shows in several looks, as it was
    while let sb = out.copyNextSampleBuffer() {
        let t = sb.presentationTimeStamp.seconds
        if let c = cur { while next < t { look(c); next += step } }
        guard let pb = CMSampleBufferGetImageBuffer(sb) else { continue }
        let im = CIImage(cvPixelBuffer: pb)
        if let cg = ci.createCGImage(im, from: im.extent) { cur = game(cg) }
        if next == 0 { next = t }
    }
    if let c = cur { look(c); look(c) }
    print("done \(n)"); fflush(stdout)
}

@main
struct Capture {
    static func main() async {
        let a = CommandLine.arguments
        guard a.count > 2 else { print("usage: capture record video.mov [minutes] | capture frames video.mov folder [per second]"); exit(1) }
        if a[1] == "record" {
            _ = NSApplication.shared                    // the window server connection ScreenCaptureKit needs
            if !CGPreflightScreenCaptureAccess() {
                _ = CGRequestScreenCaptureAccess()
                print("no-permission"); fflush(stdout); exit(2)
            }
            await record(a[2], a.count > 3 ? Double(a[3]) ?? 0 : 0)
        } else if a[1] == "frames", a.count > 3 {
            await frames(a[2], a[3], a.count > 4 ? Double(a[4]) ?? 4 : 4)
        } else {
            print("usage: capture record video.mov [minutes] | capture frames video.mov folder [per second]"); exit(1)
        }
    }
}
