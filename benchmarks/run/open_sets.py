"""python open_sets.py OUT: the two open test sets of real speech, from their sources. Needs pyarrow and ffmpeg.

european-parliament: speeches of January 2026, later than the training of most models.
conversation: the 30 recordings made in Portugal of "Português Falado - Documentos Autênticos" (CLUL and Instituto Camões, 1970 to 1997).
Its texts are not copied to this repository, because its sources do not agree on the licence.
"""

import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HUB = "https://huggingface.co/datasets/"
EP = HUB + "beshkenadze/europarl-floor-asr/resolve/7ece831885d160d2de6273ce7a1e28098a789636/data/pt/test-00000-of-00001.parquet"
TALK, TALK_AT = "Jarbas/SpokenPortugueseGeographicalSocialVarieties", "656c57e7067898957e2699f410e7022b4ab43875"


def get(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


def words(text):
    """What was said, without the marks of who speaks, the words cut short (q[...]) and the notes."""
    said = text[re.search(r"^\s*-+>? ", text, re.M).start() :]
    said = re.sub(r"^\s*-+>? ?", " ", said, flags=re.M)
    said = re.sub(r"\S*\[\.\.\.\]\S*|\[[^]]*\]|\([^)]*\)", " ", said)
    return re.sub(r"\s+", " ", said).strip()


def wav(data, to):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "-", "-ac", "1", "-ar", "16000", to], input=data, check=True)
    return str(to)


def main():
    import io

    import pyarrow.parquet as pq

    out = Path(sys.argv[1])
    (out / "european-parliament").mkdir(parents=True, exist_ok=True)
    (out / "conversation").mkdir(exist_ok=True)
    rows = pq.read_table(io.BytesIO(get(EP))).to_pylist()
    who = {n: f"v{i:02d}" for i, n in enumerate(dict.fromkeys(r["speaker"] for r in rows))}
    ep = [
        dict(
            id=r["id"],
            ref=r["reference"],
            voice=who[r["speaker"]],
            wav=wav(r["audio"]["bytes"], out / f"european-parliament/{i:03d}.wav"),
        )
        for i, r in enumerate(rows)
    ]
    files = json.loads(get(f"https://huggingface.co/api/datasets/{TALK}/revision/{TALK_AT}"))["siblings"]
    talk = []
    for name in sorted(
        (f["rfilename"] for f in files if re.fullmatch(r"Portugal/.*\.txt", f["rfilename"])), key=lambda n: Path(n).stem
    ):
        at = f"{HUB}{TALK}/resolve/{TALK_AT}/" + urllib.parse.quote(name[:-4])
        sound = wav(get(at + ".wav"), out / f"conversation/{len(talk):03d}.wav")
        talk.append(dict(id=Path(name).stem, ref=words(get(at + ".txt").decode()), voice=Path(name).stem, wav=sound))
    for name, items in (("european-parliament", ep), ("conversation", talk)):
        (out / f"{name}.json").write_text(json.dumps(items, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
        print(name, len(items))


if __name__ == "__main__":
    main()
