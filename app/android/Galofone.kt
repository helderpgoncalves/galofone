package io.github.galofone

/** Live European Portuguese speech to text. Use it from one thread at a time, not from the one that reads the microphone. */
class Galofone(rate: Int) : AutoCloseable {
    /** Does not change any more. */
    var text = ""
        private set

    /** May still change. */
    var pending = ""
        private set

    private var g = open(rate).also { require(it != 0L) { "cannot listen at $rate Hz" } }

    /** Mono sound between -1 and 1. */
    fun push(samples: FloatArray, n: Int = samples.size) = read(push(g, samples, n))

    /** No more sound: what was open becomes final. */
    fun finish() {
        read(finish(g))
        pending = ""
    }

    override fun close() {
        if (g != 0L) close(g)
        g = 0
    }

    private fun read(answer: String) {
        if (answer.isEmpty()) return
        val (done, rest) = answer.split("\n", limit = 2)
        if (done.isNotEmpty()) text += (if (text.isEmpty()) "" else " ") + done
        pending = rest
    }

    private companion object {
        init { System.loadLibrary("galofone") }

        @JvmStatic external fun open(rate: Int): Long
        @JvmStatic external fun push(g: Long, samples: FloatArray, n: Int): String
        @JvmStatic external fun finish(g: Long): String
        @JvmStatic external fun close(g: Long)
    }
}
