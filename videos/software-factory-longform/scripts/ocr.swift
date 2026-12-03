// Prints "path<TAB>text<TAB>x y w h" (image px, top-left origin) for every recognised text line whose text matches the pattern (case-insensitive).
import Vision
import AppKit
let pat = try! NSRegularExpression(pattern: CommandLine.arguments[1], options: [.caseInsensitive])
for p in CommandLine.arguments.dropFirst(2) {
    guard let img = NSImage(contentsOfFile: p), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest(); req.recognitionLevel = .accurate; req.usesLanguageCorrection = false
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    let W = Double(cg.width), H = Double(cg.height)
    for o in req.results ?? [] {
        guard let c = o.topCandidates(1).first else { continue }
        let s = c.string
        if pat.firstMatch(in: s, range: NSRange(s.startIndex..., in: s)) == nil { continue }
        let b = o.boundingBox
        print("\(p)\t\(s)\t\(Int(b.minX * W)) \(Int((1 - b.maxY) * H)) \(Int(b.width * W)) \(Int(b.height * H))")
    }
}
