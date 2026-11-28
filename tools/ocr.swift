import Foundation
import Vision
import AppKit
// Reads the text off game screenshots with macOS Vision, for transcribing fight reports.
// build: swiftc -O tools/ocr.swift -o tools/ocr
// usage: tools/ocr file...  -> per file, recognised lines "y x text" (y from top, 0..1), sorted top to bottom
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["en-US", "zh-Hans"]
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    var rows: [(Double, Double, String)] = []
    for o in req.results ?? [] {
        if let t = o.topCandidates(1).first {
            rows.append((1 - Double(o.boundingBox.midY), Double(o.boundingBox.minX), t.string))
        }
    }
    rows.sort { abs($0.0 - $1.0) < 0.012 ? $0.1 < $1.1 : $0.0 < $1.0 }
    print("=== " + (path as NSString).lastPathComponent)
    for r in rows { print(String(format: "%.3f %.3f ", r.0, r.1) + r.2) }
}
