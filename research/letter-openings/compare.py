"""Compare two blind readings of the openings of INBA 3 with the typed text, and repeat the count of multiples of 171.

Usage: python3 compare.py readings.json ../changed-word-reading/second-text-letters.csv ../changed-word-reading/manuscript-check/results.csv settled.json photographs.csv photographs.json

readings.json holds {"A": {id: place}, "B": {id: place}}. settled.json holds {id: [letters, reason]} for places the
author looked at again; it may be {}.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "changed-word-reading")]
import header_review as earlier
from opening_letters import count


def read(place):
    return "unread" if place["letters"] == "unread" else earlier.letters(place["letters"]) + "?" * place["letters"].count("?")


def main():
    readings = json.load(open(sys.argv[1], encoding="utf-8"))
    typed = {int(r["chapter"]): r for r in csv.DictReader(open(sys.argv[2], encoding="utf-8"))}
    before = {int(r["chapter"]): r for r in csv.DictReader(open(sys.argv[3], encoding="utf-8")) if r["check"] == "letters"}
    settled = json.load(open(sys.argv[4], encoding="utf-8"))
    rows, strict, final = [], {}, {}
    for n in range(1, 112):
        have, other = (earlier.letters(typed[n][k]) for k in ("inba3_reads", "second_text_reads"))
        if n in before:
            r = before[n]
            got = {"typed transcription": have, "second text": other}.get(r["manuscript_has"])
            rows.append(dict(chapter=n, typed=have, second_text=other, reader_1=earlier.letters(r["reader_1_read"]), reader_2=earlier.letters(r["reader_2_read"]),
                             result="read earlier: " + r["manuscript_has"], taken="unsettled" if got is None else got, value="" if not got else earlier.score(got), note=r["note"]))
            if got:
                strict[n] = final[n] = got
            continue
        key = f"c{n:03d}"
        a, b = (read(readings[k][key]) for k in "AB")
        if a == b and "?" not in a and a != "unread":
            result, got = ("confirmed" if a == have else "corrected"), a
            if got:
                strict[n] = got
        else:
            result, got = "readers differ", None
        note = ""
        if key in settled:
            got, note = settled[key]
            result += ", looked at again"
        if got:
            final[n] = got
        rows.append(dict(chapter=n, typed=have, second_text=other, reader_1=a, reader_2=b, result=result,
                         taken="unsettled" if got is None else got, value=earlier.score(got) if got else "", note=note))
    with open(sys.argv[5], "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    new = [r for r in rows if r["chapter"] not in before]
    summary = {"chapters read now": len(new), "results": Counter(r["result"] for r in new),
               "both readers agree": count(strict), "with places looked at again": count(final),
               "letters used": Counter("".join(final.values()))}
    Path(sys.argv[6]).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    for r in new:
        if r["result"] != "confirmed":
            print(r)


if __name__ == "__main__":
    main()
