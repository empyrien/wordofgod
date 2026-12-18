"""Noticed afterwards: rerun the six planned tests (1) with paragraphs ending in the editor's mark «انتهى» dropped,
and (2) with that and a corrected classification, in which a prayer opening found inside the first 15 words after a
heading word must be unambiguous: the single words الهي, رب and ربي, which also mean "divine" and "lord" in running
Persian, no longer count there.

Usage: python3 sensitivity.py COLLECTION
Writes sensitivity.json beside this script. Not a planned test: reported as a check on the planned ones.
Also counts, for the same tablets, how many have د or a Persian verb ending among modal letters,
beside the Arabic tablets of ../baha-modes-rhyme/texts.csv.
"""

import csv
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import measure  # noqa: E402

END_MARK = "انتهي"


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    out = {"note": "noticed afterwards; paragraphs whose last word is انتهي dropped", "alpha": measure.ALPHA}
    texts = run(Path(sys.argv[1]), out, "")
    measure.INLINE = [(p, l) for p, l in measure.INLINE if p not in (["الهي"], ["رب"], ["ربي"])]
    run(Path(sys.argv[1]), out, "corrected_")
    finish(texts, out)


def run(collection, out, prefix):
    texts = measure.load(collection)
    for t in texts:
        last = [w for w in measure.endings(t["paras"]) if w != END_MARK]
        letters = [w[-1] for w in last]
        t["n"], t["modal"], t["R"] = len(letters), measure.modal(letters), measure.agreement(letters)
    rng = random.Random(measure.SEED)
    for s, name in (("A", "A_bahaullah_persian"), ("B", "B_bahaullah_mixed")):
        try:
            result = measure.tests(texts, s, rng)
        except ZeroDivisionError:
            result = "not run: no prayer with three or more retained paragraphs"
        out[prefix + name] = {"tests": result, "by_kind": measure.describe(texts, s),
                              "prayers": [t["pin"] for t in texts if t["sample"] == s and t["kind"] == "P"]}
    return texts


def finish(texts, out):
    # Share of tablets with dal among modal letters, Persian/mixed here against the Arabic study's tablets.
    share = {}
    for s in "AB":
        v = [t for t in texts if t["sample"] == s and t["kind"] == "V" and t["modal"]]
        share[s] = {"tablets": len(v), "with_dal": sum("د" in t["modal"] for t in v)}
    arabic = [r for r in csv.DictReader(open(HERE.parent / "baha-modes-rhyme" / "texts.csv", encoding="utf-8"))
              if r["author"] == "BH" and r["kind"] == "V" and r["modal"]]
    share["arabic_tablets_of_baha_modes_rhyme"] = {"tablets": len(arabic), "with_dal": sum("د" in r["modal"].split() for r in arabic),
                                                  "note": "with انتهي not dropped, as measured in that study"}
    out["tablets_with_dal_modal"] = share
    (HERE / "sensitivity.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: (v["tests"] if isinstance(v, dict) and "tests" in v else v) for k, v in out.items()}, ensure_ascii=False, indent=1))
    for name in out:
        if isinstance(out[name], dict) and "by_kind" in out[name]:
            print(name, len(out[name]["prayers"]), {k: v["modal_letters"] for k, v in out[name]["by_kind"].items()})


if __name__ == "__main__":
    main()
