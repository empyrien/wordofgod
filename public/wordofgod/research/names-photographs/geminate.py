"""Score the prediction in geminate-prediction.md.

usage: python3 geminate.py geminate-readings.json geminate-result.json
"""

import json
import sys
from pathlib import Path

from score import norm

PREDICTED = {20: ("ضارا", "ضاررا"), 21: ("ظالا", "ظاللا")}  # (short, long)


def main():
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = []
    for place, (short, long_) in PREDICTED.items():
        middles = [norm(next(a for a in r["answers"] if a["place"] == place)["w2"]) for r in data["readers"]]
        if all(m == short for m in middles):
            verdict = "hit"
        elif all(m == long_ for m in middles):
            verdict = "miss"
        else:
            verdict = "unresolved"
        out.append({"place": place, "short": short, "long": long_, "middle_words": middles, "verdict": verdict})
    Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
