"""Is the new model really better? Compared voice by voice, not sentence by sentence.

python -m galofone.compare OLD.json NEW.json SET.json   (results written by galofone.evaluate)
"""

import json
import sys

from .score import paired, score

if __name__ == "__main__":
    old, new, items = (json.load(open(f)) for f in sys.argv[1:])
    r = paired(items, old["hyps"], new["hyps"])
    print(json.dumps(dict(set=new["set"], old=score(items, old["hyps"])["wer"], new=score(items, new["hyps"])["wer"], **r)))
    print("better" if r["high"] < 0 else "worse" if r["low"] > 0 else "no clear difference")
