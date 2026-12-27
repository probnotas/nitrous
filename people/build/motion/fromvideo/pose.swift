// Reads a walk out of a phone video with the body tracking built into macOS. Build: xcrun swiftc -O pose.swift -o pose   Use: ./pose VIDEO out.json, then clean.py out.json clean.json
import Vision; import AVFoundation; import ImageIO; import Foundation
let args = CommandLine.arguments, src = URL(fileURLWithPath: args[1]); var out: [[String: Any]] = []
let names: [(String, VNHumanBodyPose3DObservation.JointName)] = [("root",.root),("spine",.spine),("neck",.centerShoulder),("head",.centerHead),("top",.topHead),("armL",.leftShoulder),("foreL",.leftElbow),("handL",.leftWrist),("armR",.rightShoulder),("foreR",.rightElbow),("handR",.rightWrist),("thighL",.leftHip),("shinL",.leftKnee),("footL",.leftAnkle),("thighR",.rightHip),("shinR",.rightKnee),("footR",.rightAnkle)]
func read(_ h: VNImageRequestHandler, _ t: Double) {
  let r = VNDetectHumanBodyPose3DRequest(); do { try h.perform([r]) } catch { print("FAILED:", error); return }
  guard let o = r.results?.first else { out.append(["t": t]); return }
  var j: [String: [Float]] = [:], p: [String: [Double]] = [:]
  for (n, k) in names { if let q = try? o.recognizedPoint(k) { let m = q.position.columns.3; j[n] = [m.x, m.y, m.z] }; if let q = try? o.pointInImage(k) { p[n] = [q.x, q.y] } }
  let c = o.cameraOriginMatrix; out.append(["t": t, "joints": j, "image": p, "height": o.bodyHeight, "camera": [[c.columns.0.x,c.columns.0.y,c.columns.0.z],[c.columns.1.x,c.columns.1.y,c.columns.1.z],[c.columns.2.x,c.columns.2.y,c.columns.2.z],[c.columns.3.x,c.columns.3.y,c.columns.3.z]]])
}
var dir: ObjCBool = false; FileManager.default.fileExists(atPath: src.path, isDirectory: &dir); let began = Date()
if dir.boolValue {
  let step = args.count > 3 ? Int(args[3])! : 1, files = try! FileManager.default.contentsOfDirectory(atPath: src.path).filter { $0.hasPrefix("walk_") && $0.hasSuffix(".jpg") }.sorted()
  for (i, f) in files.enumerated() where i % step == 0 { autoreleasepool { read(VNImageRequestHandler(url: src.appendingPathComponent(f)), Double(i) / 30) } }
} else {
  let a = AVURLAsset(url: src), sem = DispatchSemaphore(value: 0)
  Task { let tr = try await a.loadTracks(withMediaType: .video)[0], turn = try await tr.load(.preferredTransform), rd = try AVAssetReader(asset: a), o = AVAssetReaderTrackOutput(track: tr, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA]); rd.add(o); rd.startReading()
    let ang = atan2(turn.b, turn.a), way: CGImagePropertyOrientation = abs(ang) < 0.1 ? .up : abs(ang - .pi/2) < 0.1 ? .right : abs(ang + .pi/2) < 0.1 ? .left : .down
    while let s = o.copyNextSampleBuffer(), let b = CMSampleBufferGetImageBuffer(s) { autoreleasepool { read(VNImageRequestHandler(cvPixelBuffer: b, orientation: way), CMSampleBufferGetPresentationTimeStamp(s).seconds) } }; sem.signal() }
  sem.wait()
}
try! JSONSerialization.data(withJSONObject: out).write(to: URL(fileURLWithPath: args[2]))
print("READ:", out.count, "pictures,", out.filter { $0["joints"] != nil }.count, "with a person, in", Int(Date().timeIntervalSince(began)), "s")
