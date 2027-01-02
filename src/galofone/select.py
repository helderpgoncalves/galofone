"""Choose what is worth learning from, and repair the labels by vote.

Three texts exist for every utterance: the large model, an older recogniser and the edited gazette.
 - a word is replaced only where the other two agree with each other against the large model
   (it writes Brazilian forms such as "déficit"; the other two know "défice")
 - an utterance is kept when nearly every word, and the first and the last one, was written by a second source too:
   a word cut in half at either end, or heard by the large model alone, is not something to learn from
python -m galofone.select LABELS.jsonl... --out OUT.jsonl
"""

import argparse
import collections
import difflib
import json
import re

import jiwer

from .text import brazilian, european, fluent, modern, norm, spoken

PRONOUN = re.compile(r"(\w+)-(se|me|te|lhes?|nos|vos|[oa]s?|l[oa]s?|n[oa]s?)\b", re.I)
SHORT = {"sr", "sra", "srs", "sras", "dr", "dra", "drs", "dras"}  # abbreviations are not mistakes
WORD = re.compile(r"\w+(?:['’]\w+)?")


def sitting(r):
    return "_".join(r["ID"].split("_")[:3])


def places(words, other):
    """For each word, the single word standing in its place in the other text, if there is one."""
    at = {}
    for _, a, b, c, d in difflib.SequenceMatcher(None, words, other, autojunk=False).get_opcodes():
        if b - a == d - c:
            at.update(zip(range(a, b), other[c:d]))
    return at


def repair(text, auto, gazette):
    found = list(WORD.finditer(text))
    mine = [norm(m[0]) for m in found]
    a, g = places(mine, norm(auto).split()), places(mine, norm(gazette).split())
    out, end, swaps = [], 0, []
    for i, m in enumerate(found):
        new = a.get(i)
        if (
            new
            and new == g.get(i)
            and new != mine[i]
            and len(new) > 2
            and mine[i] not in SHORT
            and not re.search(r"\d", new + mine[i])
        ):
            swaps.append((mine[i], new))
            out += [text[end : m.start()], new.capitalize() if m[0][0].isupper() else new]
            end = m.end()
    return "".join(out) + text[end:], swaps


def mend(label, text, auto):
    """Give back the verbs the older recogniser's text lost: it holds "se" where "trata-se" was said.

    Only where the pronoun is there and the verb before it is the one word missing. Without this the filter would drop
    the very sentences that sound most like Portugal.
    """
    verbs = {(norm(m[1]), norm(m[2])) for m in PRONOUN.finditer(label)}
    x, y, out = text.split(), auto.split(), []
    for tag, a, b, c, d in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if tag == "delete" and b - a == 1 and b < len(x) and (x[a], x[b]) in verbs:
            out.append(x[a])
        out += y[c:d]
    return " ".join(out)


def doubt(label, *others):
    """Share of words nobody else wrote, or that both others wrote and the label lacks; and whether an end is among them."""
    x, (a, g) = label.split(), (o.split() for o in others)
    shared = lambda u, v: {
        i for m in difflib.SequenceMatcher(None, u, v, autojunk=False).get_matching_blocks() for i in range(m.a, m.a + m.size)
    }
    heard = shared(x, a) | shared(x, g)
    lacking = len(shared(a, g) - shared(a, x))
    return (len(x) - len(heard) + lacking) / max(len(x), 1), not {0, len(x) - 1} <= heard


def main():
    p = argparse.ArgumentParser()
    p.add_argument("labels", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--apart", help="folder of the corpus: leave out every voice and sitting of its dev and test splits")
    p.add_argument("--aside", help='{"voices": [...], "sittings": [...]} of the training split, also kept for tests')
    p.add_argument("--agree", type=float, default=0.2)
    p.add_argument("--doubt", type=float, default=0.03)
    p.add_argument("--hours-per-voice", type=float, default=4)
    a = p.parse_args()
    why, swaps, voice, seen, hours = collections.Counter(), collections.Counter(), collections.Counter(), set(), 0
    people, sittings = set(), set()
    if a.apart:
        from .audio import rows

        kept_apart = rows(a.apart, "dev") + rows(a.apart, "test")
        if not kept_apart:
            raise SystemExit(f"no dev or test split in {a.apart}")
        people, sittings = {str(r["speaker_id"]) for r in kept_apart}, {sitting(r) for r in kept_apart}
    if a.aside:
        more = json.load(open(a.aside))
        people, sittings = people | {str(x) for x in more["voices"]}, sittings | {str(x) for x in more["sittings"]}
    with open(a.out, "w") as out:
        for f in a.labels:
            for r in map(json.loads, open(f)):
                text, sw = repair(r["text"], r["transcription"] or "", r["wrd"] or "")
                text = modern(european(fluent(text)))
                x = spoken(text)
                y = mend(text, x, spoken(r["transcription"] or ""))
                n, who = len(x.split()), r["speaker_id"]
                unsure, cut = doubt(x, y, spoken(r["wrd"] or ""))
                gap = jiwer.wer(y, x) if y and x else 1
                reason = (
                    "voice of a test"
                    if str(who) in people
                    else "sitting of a test"
                    if sitting(r) in sittings
                    else "empty"
                    if n < 3
                    else "long"
                    if r["duration"] > 30
                    else "loop"
                    if r["looped"]
                    else "pace"
                    if not 0.7 <= n / r["duration"] <= 5
                    else "disagree"
                    if gap > a.agree
                    else "doubtful words"
                    if unsure > a.doubt
                    else "doubtful end"
                    if cut and a.doubt < 1
                    else "vocabulary of Brazil"
                    if brazilian(text)
                    else "repeated"
                    if x in seen
                    else "voice"
                    if voice[who] > a.hours_per_voice * 3600
                    else "kept"
                )
                why[reason] += 1
                if reason != "kept":
                    continue
                seen.add(x)
                swaps.update(sw)
                voice[who] += r["duration"]
                hours += r["duration"] / 3600
                out.write(
                    json.dumps(
                        {k: r[k] for k in ("ID", "file", "at", "duration", "speaker_id", "date")}
                        | dict(text=text, gap=round(gap, 3), doubt=round(unsure, 3)),
                        ensure_ascii=False,
                    )
                    + "\n"
                )
    print(json.dumps(dict(why=why, hours=round(hours, 1), voices=len(voice), swapped=sum(swaps.values()))))
    print(swaps.most_common(60))


if __name__ == "__main__":
    main()
