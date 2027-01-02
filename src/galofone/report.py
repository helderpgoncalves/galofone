"""Write docs/benchmarks.md from the transcripts kept in benchmarks/. No number is typed by hand.

python -m galofone.report [--check]
"""

import json
import sys
from pathlib import Path

from .score import paired, score
from .text import brazilian

ROOT = Path(__file__).resolve().parents[2]
SETS = {
    "conversation": "Real conversation, 30 recordings from all over Portugal, 1970 to 1997",
    "european-parliament": "European Parliament, January 2026",
    "parliament-test-clean": "Parliament, close microphone",
    "parliament-test-far": "Parliament, across a measured room, 0 to 10 dB",
    "parliament-new-voices-clean": "Parliament, 34 other voices, close microphone",
    "parliament-new-voices-far": "Parliament, 34 other voices, across a measured room, 0 to 10 dB",
    "short-requests-clean": "Short requests read aloud, close microphone",
    "short-requests-far": "Short requests read aloud, across a measured room, 0 to 10 dB",
    "common-voice-clean": "Read sentences, close microphone",
    "common-voice-far": "Read sentences, simulated table",
}
BASE = "nano", "nano-q8"  # the starting model of Galo: the first that was run on a set


def load(root=ROOT):
    read = lambda f: json.loads(f.read_text(encoding="utf-8"))
    sets = {f.stem: read(f) for f in sorted((root / "benchmarks/sets").glob("*.json"))}
    runs = {}
    for f in sorted((root / "benchmarks/results").glob("*.json")):
        r = read(f)
        runs.setdefault(f.stem.split("--")[0], {})[r["set"]] = r
    return sets, runs


def render(root=ROOT):
    sets, runs = load(root)
    out = [
        "# Benchmarks",
        "",
        "Written by `python -m galofone.report` from the transcripts in `benchmarks/`; the tests fail if it is edited by hand.",
        "",
        "Word error rate in percent, lower is better, with its 95% interval, drawing whole voices. Each result file says the exact model and how it was run.",
        "",
    ]
    for s, title in SETS.items():
        items = sets[s]
        out += [
            f"## {title}",
            "",
            f"`{s}`: {len(items)} utterances, {len({x['voice'] for x in items})} voices.",
            "",
            "| Model | MB | Error | 95% interval | Swapped | Missing | Extra | Forms of Brazil | Against the starting model |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        base = next(n for n in BASE if s in runs[n])
        for name, r in sorted(((n, r[s]) for n, r in runs.items() if s in r), key=lambda x: score(items, x[1]["hyps"])["wer"]):
            q, against = score(items, r["hyps"]), "starting model"
            if name != base:
                p = paired(items, runs[base][s]["hyps"], r["hyps"])
                against = f"{p['difference']:+.2f} [{p['low']:+.2f}, {p['high']:+.2f}], better on {p['voices_better']} of {p['voices']} voices"
            out.append(
                f"| {name} (`{r['model']}`) | {r.get('size_mb') or ''} | {q['wer']:.2f} | {q['low']:.2f} to {q['high']:.2f} | {q['swapped']} | {q['missing']} | {q['extra']} | {sum(len(brazilian(h)) for h in r['hyps']) if isinstance(r['hyps'][0], str) else ''} | {against} |"
            )
        out.append("")
    out += [
        "## Reading these numbers",
        "",
        "- The last column compares the same utterances, voice by voice: a difference is real only if its interval leaves out zero.",
        '- "Across a room" is close speech played through room responses by calculation. It is not a recording of a table.',
        "- Conversation: interviews and talk recorded where people were, from the north to the Algarve, Madeira and the Azores."
        " References are the words written by linguists, hesitations and repeated words included. A model that tidies speech up"
        " pays for it, so read the order of the models and not the level. Parts cut short (*q[...]*) are left out of the references. Its texts are not"
        " copied here: `benchmarks/results` has the words, swapped, missing and extra of each recording, and `benchmarks/run/open_sets.py` makes"
        " the test again from its source.",
        "- European Parliament: the official report corrects what was said. Several of these members sat in the Portuguese parliament before, so"
        " **their voices may be in the training of Galo**, though not these speeches. It does not count as a test of new voices.",
        "- GigaAM v2 gave back nothing for 24 of the 126 close parliament recordings, and for some of the others, in the program we ran it with."
        " Each counts as all words missing. We did not find out whether the model or the program is the cause.",
        "- Parliament references come from the official record where it already matches an independent recogniser, which favours easy speech.",
        '- "Forms of Brazil" counts words that Portugal spells or says in another way, from the list in `galofone.text`.',
        "- Those references hold few verbs with a pronoun after them (*trata-se*): the recogniser they were matched with loses the verb.",
        "- The development and the test voices are heard through the same measured rooms, which training never uses.",
        "- Common Voice sentences written as in Brazil (*econômico*) were put in the spelling of Portugal, in the references only.",
        "- Common Voice may have been in the training data of the models compared, ours included through the model it starts from.",
        "- The read sentences are looked at during development, to see that a gain holds outside parliament. Only the parliament test"
        " voices are kept unseen until a model is finished.",
        "- `galo-development` is a model in training, not a release. Its training speech is parliament, like the parliament tests: there it"
        " plays at home. The read sentences and the requests are the fairer comparison with the others.",
        "- The 34 other voices and the requests are in no training of ours, but we look at them while we work. They are not the final test.",
        "- Recordings whose reference did not match what an independent recogniser heard were left out of the 34 other voices. Those where"
        " our teacher missed more than 70% of the words were left out of the requests. Both make the tests somewhat easier, for every model.",
        "- Apple is the `SpeechTranscriber` of macOS 26, which iOS 26 also has. It was run on a Mac, not on an iPhone.",
        "- The development sets choose checkpoints and are not reported as results.",
        "",
    ]
    return "\n".join(out)


def main():
    page, text = ROOT / "docs/benchmarks.md", render()
    if "--check" not in sys.argv:
        page.write_text(text, encoding="utf-8")
    elif page.read_text(encoding="utf-8") != text:
        raise SystemExit("docs/benchmarks.md does not match the transcripts: run python -m galofone.report")


if __name__ == "__main__":
    main()
