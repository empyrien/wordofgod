"""Find place letters with a word of explanation close by. Made after the tests; a list for reading, not a result.

python3 explained.py COLLECTION   writes explained.csv
"""
import csv, sys
from pathlib import Path
from towns import HERE, K, load
CUE = {K.norm(x) for x in "مقصود المقصود مقصودش مراد المراد يعني اعني تفسير معني عباره عبارت مذكور مرموز رمز حروف حرف موسوم سمي سميت المسماه المسمي معروف المعروف مشهور اسمها باسم".split()}
out = []
for pin, row, w, c in load(Path(sys.argv[1])):
    for i, l in c:
        near = set(w[max(0, i - 6):i + 9]) & CUE
        if near:
            out.append([pin, l, " ".join(sorted(near)), " ".join(w[max(0, i - 16):i + 18])])
with (HERE / "explained.csv").open("w", newline="", encoding="utf-8") as f:
    o = csv.writer(f, lineterminator="\n"); o.writerow("text letters cue passage".split()); o.writerows(out)
print(len(out))
