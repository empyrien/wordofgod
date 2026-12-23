"""Compare the committed words with the fixed map, without guessing a missing reading."""
import argparse
import csv
import io
from pathlib import Path
import sys
import unicodedata

from windows import assignments


HERE = Path(__file__).resolve().parent
FIELDS = "id status word place visible_letters_and_basis neighbour_or_numerals alternatives recognition".split()
MAP = {
    "head": "الله", "center": "محمد", "left": "فاطمة", "right": "علي",
    "lower left": "حسين", "lower right": "حسن",
}


def name(s):
    # No emendation, transposition, or use of nearby indices or digit values.
    s = unicodedata.normalize("NFKC", s).replace("ـ", "").replace("ی", "ي").strip()
    s = "".join(ch for ch in s if unicodedata.category(ch) not in ("Mn", "Cf"))
    return "فاطمة" if s == "فاطمه" else s


def compare(a, b, expected):
    if a["status"] != "clear" or b["status"] != "clear":
        return "unresolved"
    if name(a["word"]) != name(b["word"]) or name(a["word"]) in ("", "-", "—"):
        return "unresolved"
    return "match" if name(a["word"]) == expected else "different"


def load(session, views):
    with (HERE / ("reader-" + session + ".tsv")).open(encoding="utf-8", newline="") as f:
        r = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if r.fieldnames != FIELDS:
            raise ValueError("Header in " + session)
        rows = list(r)
    active = [q for q in views if q["session"] == session]
    if sorted(q["id"] for q in active) != sorted(x["id"] for x in rows):
        raise ValueError("Packet mismatch " + session)
    by_id = {x["id"]: x for x in rows}
    for x in rows:
        if None in x or any(v is None for v in x.values()):
            raise ValueError("Fields in " + x["id"])
        if x["status"] not in {"clear", "tentative", "none", "unclear"}:
            raise ValueError("Status in " + x["id"])
    return {q["region"]: by_id[q["id"]] for q in active}


def results(pairs):
    with (HERE / "views.csv").open(encoding="utf-8", newline="") as f:
        views = list(csv.DictReader(f))
    design = list(assignments())
    if len(views) != 36 or len(design) != len(views):
        raise ValueError("Window count")
    for v, d in zip(views, design):
        if any(v[k] != str(x) for k, x in d.items()):
            raise ValueError("Incorrect assignment")
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow("pair,region,expected,first_id,first_status,first_word,second_id,second_status,second_word,result".split(","))
    for pair in pairs:
        first, second = (load(session, views) for session in pair)
        for region, expected in MAP.items():
            a, b = first[region], second[region]
            writer.writerow([pair, region, expected, a["id"], a["status"], a["word"],
                             b["id"], b["status"], b["word"], compare(a, b, expected)])
    return output.getvalue()


def test():
    word = {"status": "clear", "word": "حَسَن"}
    other = {"status": "clear", "word": "حُسَین"}
    for alternate in ("حُسَیْن", "حـسين", "حُسَيْن"):
        assert name(alternate) == "حسين"
    assert name("فاطمه") == "فاطمة"
    assert name("الله") == name("ﷲ")
    assert name("الله") != name("هو الله")
    assert compare(word, word, "حسن") == "match"
    assert compare(word, word, "حسين") == "different"
    assert compare(word, other, "حسن") == "unresolved"
    for status in ("tentative", "unclear", "none"):
        assert compare(word, dict(word, status=status), "حسن") == "unresolved"
    assert len({q["id"] for q in assignments()}) == 36
    print("Checked spelling, different names, missing identifications and assignments.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--test", action="store_true")
    p.add_argument("--candidate", action="store_true", help="only the first plate")
    args = p.parse_args()
    if args.test:
        test()
    else:
        sys.stdout.write(results(["AB"] if args.candidate else ["AB", "CD", "EF"]))


if __name__ == "__main__":
    main()
