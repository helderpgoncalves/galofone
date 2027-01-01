import GalofoneC

/// Live European Portuguese speech to text. Use it from one queue, never from the audio callback.
public final class Galofone {
    public private(set) var text = ""  // does not change any more
    public private(set) var pending = ""  // may still change
    private let g: OpaquePointer

    /// `rate`: samples a second, as the microphone gives them.
    public init?(rate: Double) {
        guard let g = galofone_new(UInt32(rate)) else { return nil }
        self.g = g
    }

    deinit { galofone_free(g) }

    /// Mono sound between -1 and 1.
    public func push(_ samples: UnsafeBufferPointer<Float>) {
        read(galofone_push(g, samples.baseAddress, samples.count))
    }

    /// No more sound: what was open becomes final.
    public func finish() {
        read(galofone_finish(g))
        pending = ""
    }

    private func read(_ answer: UnsafePointer<CChar>?) {
        guard let answer, answer.pointee != 0 else { return }
        let lines = String(cString: answer).split(separator: "\n", maxSplits: 1, omittingEmptySubsequences: false)
        if !lines[0].isEmpty { text += (text.isEmpty ? "" : " ") + lines[0] }
        pending = lines.count > 1 ? String(lines[1]) : ""
    }
}
