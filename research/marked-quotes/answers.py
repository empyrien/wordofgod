"""Write answers.csv: the marked places that both readers take as an explained quotation.

Usage: python3 answers.py   (after score.py)
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
with open(HERE / "explained.csv", encoding="utf-8") as f:
    rows = [r for r in csv.DictReader(f) if r["explained"] == "1"]
with open(HERE / "answers.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["place_id", "baha_place", "bab_place", "marker", "quoted_1", "quoted_2", "means_1", "means_2", "about_1", "about_2"])
    for r in rows:
        w.writerow([r["place_id"], f"{r['pin']} ¶{r['paragraph']}", f"{r['source']} ¶{r['source_paragraph']}", r["marker"],
                    r["q1"], r["q2"], r["m1"], r["m2"], r["about1"], r["about2"]])
print(len(rows), "rows")
