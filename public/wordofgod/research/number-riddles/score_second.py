"""The frozen score for the second pair of readers, with the stricter limit of the addendum.

python3 score_second.py COLLECTION
"""
import json, sys
from pathlib import Path
import shutil, tempfile
sys.dont_write_bytecode = True
import score

HERE = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    for new, old in ((1, 3), (2, 4)):
        shutil.copy(HERE / f"reader-{old}.json", Path(tmp) / f"reader-{new}.json")
    score.HERE = Path(tmp)
    score.main()
    out = json.loads((Path(tmp) / "result.json").read_text(encoding="utf-8"))
for blank in out["blanks"].values():
    same = len({m["substance"] for m in blank["first_match"] if m}) == 1 and all(blank["first_match"])
    blank["p_adjusted_and_doubled"] = round(min(1, 2 * blank["p_adjusted"]), 5)
    blank["both_readers_same_substance"] = same
    blank["solved"] = same and blank["p_adjusted_and_doubled"] < .05
(HERE / "result-2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
