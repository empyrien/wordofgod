"""Make the six R1 predictions from other works. No answer file is read."""
import json
from collections import Counter
from pathlib import Path
import re
import sys
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
from inventory import records, normalize, paragraphs, SNAPSHOT

LETTERS = "رعردقب"
SIGNALS = set("اللهم الهي اسالك اسئلك سبحانك باسمائك اسمائك".split())
FORM = re.compile("ا[" + "".join(sorted(set(LETTERS))) + "][ء-ي]{1,3}يتك")


def predict(folder):
    series = {scope: Counter() for scope in ["all", "prayer"]}
    dropped = []
    for pin, _, raw in records(folder, "BB"):
        if pin == "BB00247":
            continue
        for index, p in enumerate(paragraphs(raw), 1):
            if "تك" not in p and "تک" not in p:
                continue
            words = normalize(p).split()
            candidates = [w for w in words if FORM.fullmatch(w)]
            if not candidates:
                continue
            # Suppress a potential repeated sequence containing three successive initials.
            seq = "".join(w[1] for w in candidates)
            if any(LETTERS[i:i+3] in seq for i in range(len(LETTERS)-2)):
                dropped.append([pin, index])
                continue
            series["all"].update(set(candidates))
            if SIGNALS.intersection(words):
                series["prayer"].update(set(candidates))
    result = {"commit": SNAPSHOT["commit"], "excluded": dropped}
    for scope, cnt in series.items():
        ranking = sorted(cnt, key=lambda word: (-cnt[word], word))
        result[scope] = [[[w, cnt[w]] for w in ranking if w[1] == c][:3] for c in LETTERS]
    return result


if __name__ == "__main__":
    print(json.dumps(predict(Path(sys.argv[1])), ensure_ascii=False, indent=2))
