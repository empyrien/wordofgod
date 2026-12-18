"""List every short quotation that both readers, in either stage, find quoted and explained.

Usage: python3 answers.py
Reads explained.csv and stage2-explained.csv here (written by score.py) and writes answers.csv.
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
BROWSER = "https://portlandiator.github.io/PI_browser/?id={}&paragraph={}&lang=original"


def main():
    out = []
    for stage, name in ((1, "explained.csv"), (2, "stage2-explained.csv")):
        with open(HERE / name, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["explained"] != "1":
                    continue
                about = r["about1"] if r["about1"] == r["about2"] else f"{r['about1']}/{r['about2']}"
                means = r["m1"] if r["m1"] == r["m2"] else f"{r['m1']}/{r['m2']}"
                out.append(dict(stage=stage, place_id=r["place_id"], bahaullah=f"{r['pin']} ¶{r['paragraph']}",
                                bab=f"{r['source']} ¶{r['source_paragraph']}", quoted_as=r["q1"] if r["q1"] == r["q2"] else f"{r['q1']}/{r['q2']}",
                                applied_to=about, means=means, marked=r["marked"], note=r["note1"] or r["note2"],
                                bahaullah_link=BROWSER.format(r["pin"], r["paragraph"]),
                                bab_link=BROWSER.format(r["source"], r["source_paragraph"])))
    out.sort(key=lambda r: (r["bab"].split()[0], int(r["bab"].split("¶")[1])))
    with open(HERE / "answers.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "explained short quotations")


if __name__ == "__main__":
    main()
