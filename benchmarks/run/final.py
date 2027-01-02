"""The final test of docs/protocol.md, from sound to answer. Run once, from a clean copy at the tagged commit.

python benchmarks/run/final.py MODELS.json FOLDER OUT [--rehearse]

MODELS.json: {"galo": [command], "galo-start": [...], "pintainho": [...], "pintainho-start": [...], "apple": [...]}, each a program that
takes WAV files and prints the path of each, then its text. FOLDER holds SET.json and the sound of each set. It refuses sound that is not
the one whose fingerprint the protocol published, and never runs a model again on a set it has answered. --rehearse takes
development sets in place of the final ones, to try the program without opening them.
"""

import hashlib
import json
import pathlib
import re
import subprocess
import sys

from galofone import together
from galofone.score import holm, paired, score
from galofone.text import brazilian

ROOT = pathlib.Path(__file__).resolve().parents[2]
JOINED = {"close": ["parliament-test-clean", "parliament-final-clean"], "far": ["parliament-test-far", "parliament-final-far"]}
APART = ["parliament-final-verbs-clean", "parliament-final-verbs-far"]
TALK, PAIRS = "talk-final", (("galo", "galo-start"), ("pintainho", "pintainho-start"))


def fingerprint(files):
    return hashlib.sha256("".join(hashlib.sha256(f.read_bytes()).hexdigest() for f in files).encode()).hexdigest()


def run(command, files):
    """What the program wrote for each file. A failure stops the test: the protocol says what to do then."""
    out = subprocess.run([*command, *map(str, files)], capture_output=True, text=True)
    if out.returncode:
        raise SystemExit(f"{command[0]} failed: {out.stderr[-500:]}")
    paths, text, now = {str(f) for f in files}, {}, None
    for line in out.stdout.splitlines():
        if line in paths:
            now = text.setdefault(line, [])
        elif now is not None:
            now.append(line)
    return [" ".join(text[str(f)]) for f in files]


def main():
    models, folder, out = json.load(open(sys.argv[1])), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
    rehearse = "--rehearse" in sys.argv
    joined = {"close": ["dev-clean"], "far": ["dev-far"]} if rehearse else JOINED
    apart, talk = ([], "talk") if rehearse else (APART, TALK)
    published = (ROOT / "docs/protocol.md").read_text(encoding="utf-8")
    out.mkdir(parents=True, exist_ok=True)
    items, wrote = {}, {}
    for s in [*joined["close"], *joined["far"], *apart, talk]:
        items[s] = json.load(open(folder / f"{s}.json", encoding="utf-8"))
        files = [folder / s / pathlib.Path(x["wav"]).name for x in items[s]]
        if not rehearse and not re.search(rf"`{s}`.*`{fingerprint(files)}`", published):
            raise SystemExit(f"{s}: this is not the sound the protocol names")
        for m, command in models.items():
            kept = out / f"{m}--{s}.json"
            if not kept.exists():
                kept.write_text(json.dumps(run(command, files), ensure_ascii=False), encoding="utf-8")
            wrote[m, s] = json.loads(kept.read_text(encoding="utf-8"))
            print(m, s, flush=True)

    def compare(new, old, sets):
        people = [dict(x, voice=f"{s}/{x['voice']}".replace("-clean", "").replace("-far", "")) for s in sets for x in items[s]]
        a, b = ([h for s in sets for h in wrote[m, s]] for m in (old, new))
        return dict(new=score(people, b), old=score(people, a), **paired(people, a, b))

    answer = {"main": {f"{n} {k}": compare(n, o, v) for n, o in PAIRS for k, v in joined.items()}}
    for r, p in zip(answer["main"].values(), holm([r["p"] for r in answer["main"].values()])):
        r["p, by Holm"] = round(p, 5)
    answer["apart"] = {f"{n} {s}": compare(n, o, [s]) for n, o in PAIRS for s in apart}
    rivals = [m for m in models if m not in sum(PAIRS, ())]
    answer["exploratory"] = {
        f"{n} against {m} {k}": compare(n, m, v) for n, _ in PAIRS for m in rivals for k, v in joined.items()
    }
    counts = {m: [together.count(x, h) for x, h in zip(items[talk], wrote[m, talk], strict=True)] for m in models}
    answer["talk"] = {m: [sum(c) for c in zip(*v)] for m, v in counts.items()}
    first = lambda m: [c[:4] for c in counts[m]]
    others = [(n, o) for n, o in PAIRS] + [(n, m) for n, _ in PAIRS for m in rivals]
    answer["talk, compared"] = {f"{n} against {o}": paired(items[talk], first(o), first(n)) for n, o in others}
    answer["forms of Brazil"] = {m: {s: sum(len(brazilian(t)) for t in wrote[m, s]) for s in items} for m in models}
    (out / "answer.json").write_text(json.dumps(answer, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(answer, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
