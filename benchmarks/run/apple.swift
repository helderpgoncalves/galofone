import AVFoundation
import Foundation
import Speech
// apple MODULE(speech|dictation) PRESET FILES... : prints path, then text
let a = CommandLine.arguments
func say(_ s: String) { FileHandle.standardError.write((s + "\n").data(using: .utf8)!) }
let pt = Locale(identifier: "pt_PT")
if a[1] == "list" {
    print("available", SpeechTranscriber.isAvailable)
    print("transcriber", await SpeechTranscriber.supportedLocales.map(\.identifier).filter { $0.hasPrefix("pt") })
    print("dictation", await DictationTranscriber.supportedLocales.map(\.identifier).filter { $0.hasPrefix("pt") })
    print("installed", await SpeechTranscriber.installedLocales.map(\.identifier), await DictationTranscriber.installedLocales.map(\.identifier))
    exit(0)
}
func module() -> any SpeechModule {
    a[1] == "speech" ? SpeechTranscriber(locale: pt, preset: .transcription) : DictationTranscriber(locale: pt, preset: .longDictation)
}
if let r = try await AssetInventory.assetInstallationRequest(supporting: [module()]) { say("installing"); try await r.downloadAndInstall(); say("installed") }
for f in a[2...] {
    let m = module(), an = SpeechAnalyzer(modules: [m])
    let out = Task { () -> String in
        var s = ""
        if let t = m as? SpeechTranscriber { for try await r in t.results where r.isFinal { s += String(r.text.characters) } }
        if let t = m as? DictationTranscriber { for try await r in t.results where r.isFinal { s += String(r.text.characters) } }
        return s
    }
    if let end = try await an.analyzeSequence(from: AVAudioFile(forReading: URL(fileURLWithPath: f))) { try await an.finalizeAndFinish(through: end) } else { await an.cancelAndFinishNow() }
    print(f); print(try await out.value.replacingOccurrences(of: "\n", with: " "))
}
