"""Count distinct four-word openings from the Afnan Library transcription of INBA 29."""
import argparse
import collections
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "aqdas"))
from original import words

SOURCE = "https://www.datocms-assets.com/74307/1662988693-inba_typed-bwc-029.doc"


def distribution(seq):
    return dict(sorted(collections.Counter(seq).items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", type=Path, help="UTF-8 export from the source Word file")
    parser.add_argument("--doc", type=Path, help="Original binary for its checksum")
    args = parser.parse_args()
    records = []
    page = None
    for n, line in enumerate(args.text.read_text(encoding="utf-8-sig").splitlines(), 1):
        pagemark = re.fullmatch(r"\s*ص\s*(\d+)\s*", line)
        if pagemark:
            page = int(pagemark[1])
        if not re.match(r"^[(\[\s]*بسم\s+الل", line):
            continue
        opening = words(" ".join(line.split()[:4]))
        if len(opening) != 4:
            raise ValueError(f"Opening needs inspection at line {n}")
        a, b, c, d = opening
        records.append(dict(line=n, preceding_page_mark=page, canonical=" ".join(opening),
                            prefix_letters=len(a+b), epithet_1_letters=len(c),
                            epithet_2_letters=len(d), equal_final_words=c==d,
                            letters=len(a+b+c+d), free_hamzas=(a+b+c+d).count("ء")))
    if not records:
        raise ValueError("No opening lines matched")
    distinct = {r["canonical"]:r for r in records}.values()
    canonical_prefix = [r for r in records if r["prefix_letters"]==7]
    lengths = lambda rows: distribution(r["letters"] for r in rows)
    result = dict(source=SOURCE, text_sha256=hashlib.sha256(args.text.read_bytes()).hexdigest(),
                  n=len(records), length_histogram=lengths(records),
                  no_hamza_length_histogram=distribution(r["letters"]-r["free_hamzas"] for r in records),
                  distinct=len(distinct), distinct_length_histogram=lengths(distinct),
                  seven_letter_prefix=len(canonical_prefix),
                  equal_final_words=sum(r["equal_final_words"] for r in records),
                  seven_six_six=sum(r["epithet_1_letters"]==r["epithet_2_letters"]==6
                                    for r in canonical_prefix),
                  seven_six_six_repeated=sum(r["epithet_1_letters"]==r["epithet_2_letters"]==6
                                             and r["equal_final_words"] for r in canonical_prefix))
    if args.doc:
        result["doc_sha256"] = hashlib.sha256(args.doc.read_bytes()).hexdigest()
    with (HERE/"openings.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)
    (HERE/"results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
