// Scores facial expression per image: mouth open (lip gap / mouth width), eye open (eye height / width), brow lift (brow-to-eye gap / face h).
import Vision
import AppKit
func pts(_ r: VNFaceLandmarkRegion2D?) -> [CGPoint] { r?.normalizedPoints ?? [] }
for p in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: p), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNDetectFaceLandmarksRequest()
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    guard let f = (req.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width }), let lm = f.landmarks else { print(p, "none"); continue }
    let il = pts(lm.innerLips), ol = pts(lm.outerLips)
    func span(_ a: [CGPoint], _ x: Bool) -> CGFloat { guard let mn = a.map({ x ? $0.x : $0.y }).min(), let mx = a.map({ x ? $0.x : $0.y }).max() else { return 0 }; return mx - mn }
    let mouth = span(ol, true) > 0 ? span(il, false) / span(ol, true) : 0
    let le = pts(lm.leftEye), re = pts(lm.rightEye)
    let eye = ((span(le, true) > 0 ? span(le, false) / span(le, true) : 0) + (span(re, true) > 0 ? span(re, false) / span(re, true) : 0)) / 2
    let lb = pts(lm.leftEyebrow), rb = pts(lm.rightEyebrow)
    let brow = ((lb.map{$0.y}.reduce(0,+) / CGFloat(max(1, lb.count))) - (le.map{$0.y}.reduce(0,+) / CGFloat(max(1, le.count))) + (rb.map{$0.y}.reduce(0,+) / CGFloat(max(1, rb.count))) - (re.map{$0.y}.reduce(0,+) / CGFloat(max(1, re.count)))) / 2
    let yaw = f.yaw?.doubleValue ?? 0
    print(p, String(format: "%.3f %.3f %.3f %.3f %.3f", mouth, eye, brow, yaw, f.boundingBox.width))
}
