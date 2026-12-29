"""Tabulate the two readings of twelve openings in Princeton 41 beside INBA 3 and the two typed texts.

Usage: python3 princeton.py princeton-readings.json photographs.csv princeton.csv princeton.json
"""
import csv
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import header_review as earlier
from score import tail

CHAPTERS = [5, 16, 17, 21, 24, 27, 54, 65, 78, 92, 96, 105]


def main():
    readings = json.load(open(sys.argv[1], encoding="utf-8"))
    inba = {int(r["chapter"]): r for r in csv.DictReader(open(sys.argv[2], encoding="utf-8"))}
    rows = []
    for k, n in enumerate(CHAPTERS, 1):
        a, b = (earlier.letters(readings[p][f"q{k:02d}"]["letters"]) for p in ("P1", "P2"))
        r = inba[n]
        row = dict(chapter=n, inba3_typed=r["typed"], second_text=r["second_text"], inba3_photographs=r["taken"], princeton_reader_1=a, princeton_reader_2=b,
                   where=readings["P1"][f"q{k:02d}"]["where"])
        row.update({f"value_{name}": earlier.score(form) for name, form in (("inba3_typed", r["typed"]), ("second_text", r["second_text"]), ("inba3_photographs", r["taken"]), ("princeton", a if a == b else ""))})
        rows.append(row)
    with open(sys.argv[3], "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    hits = {name: sorted({r[name] for r in rows if earlier.score(r[name]) % 171 == 0}) for name in ("inba3_typed", "second_text", "inba3_photographs", "princeton_reader_1")}
    alm = sorted({r["taken"][3:] for r in inba.values() if r["taken"].startswith(earlier.PREFIX) and len(r["taken"]) > 3})
    both = sorted(set(hits["inba3_photographs"]) & set(hits["princeton_reader_1"]))
    result = dict(readers_agree=sum(r["princeton_reader_1"] == r["princeton_reader_2"] for r in rows), places=len(rows), strings_divisible_by_171=hits,
                  in_both_photographed_manuscripts=both, chance_of_at_least_that_many_in_inba3_alm_strings=round(tail(alm, len(both)), 3))
    Path(sys.argv[4]).write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
