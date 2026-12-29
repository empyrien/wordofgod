"""Apply frozen manual context decisions; candidate rows need not be independent."""

import csv
import sys
from collections import Counter
from pathlib import Path

# Each entry identifies a distinct pin / target paragraph / QA paragraph.
CASES = {
    ("BH00002", 259, 1318): ("quote", "explicit QA attribution; martyrdom testimony"),
    ("BH00004", 438, 1283): (
        "quote",
        "opening of continuous quotation; collective comment in next paragraph",
    ),
    ("BH00004", 438, 1284): ("quote", "continuation of single quotation"),
    ("BH00004", 438, 1285): ("quote", "continuation of single quotation"),
    ("BH00006", 31, 625): ("quote", "explicit QA attribution"),
    ("BH00006", 233, 2324): (
        "explanation",
        "height of appearance explained in next paragraph; al-arsh vs al-ghars",
    ),
    ("BH00006", 234, 1284): (
        "explanation",
        "ruby ships applied to present community in next paragraph",
    ),
    ("BH00006", 237, 1210): ("explanation", "rebellion applied to opponents of present appearance"),
    ("BH00033", 3, 1317): (
        "explanation",
        "explicit QA attribution and application to present manifestation",
    ),
    ("BH00073", 49, 494): (
        "explanation",
        "QA wording adduced in elemental exposition; Báb not named here",
    ),
    ("BH00097", 21, 1284): (
        "explanation",
        "Ahsan al-qisas attribution; invitation to board present ship",
    ),
    ("BH00127", 34, 625): ("quote", "revelation on tongue of Ali before Nabil explicitly"),
    ("BH00135", 2, 69): (
        "explanation",
        "long quotation then ensuing tablet interprets its two figures and hours",
    ),
    ("BH00135", 9, 702): (
        "explanation",
        "own earlier QA words explicitly cited; tree applied to rejection",
    ),
    ("BH00159", 17, 1318): ("quote", "explicit QA attribution; clauses abbreviated and amended"),
    ("BH00173", 31, 1284): ("explanation", "ruby vessel prophecy applied to steadfastness"),
    ("BH00367", 14, 702): ("explanation", "Joseph and tree applied in subsequent explanation"),
    ("BH00367", 16, 648): (
        "explanation",
        "houri and tree identified before citation; altered description",
    ),
    ("BH00484", 2, 1284): ("quote", "explicit QA citation in proof of manifestations of power"),
    ("BH00670", 5, 625): ("quote", "explicit quote formula; long passage"),
    ("BH00705", 11, 625): (
        "allusion",
        "distinctive eight-word reuse of red light phrase in new context",
    ),
    ("BH01154", 3, 1318): (
        "explanation",
        "explicit attribution; applies self-sacrifice to martyrdom",
    ),
    ("BH01337", 8, 648): ("explanation", "saying applied to two martyrs; ala/ila variant"),
    ("BH06412", 3, 648): (
        "explanation",
        "Primal Point attribution; steadfast martyr; ala/li continuation",
    ),
}
QURAN = {
    172: "33:72",
    296: "4:48 or 4:116",
    298: "20:14",
    341: "12:18",
    786: "12:33",
    876: "12:37",
    1202: "12:53",
    1228: "2:87 or 2:253",
    1651: "7:176",
    1659: "4:48 or 4:116",
    2504: "2:156-157",
}


def classify(r):
    p = int(r["qa_paragraph"])
    k = r["pin"], int(r["paragraph"]), p
    if k in CASES:
        return CASES[k]
    if p in QURAN:
        return ("quran", "Common Quran passage or variation: " + QURAN[p])
    if p == 1890:
        return (
            "tradition",
            "Shared identity formula attributed in BH to hadith/Muhammad; exclusive QA source unestablished",
        )
    if p == 98:
        return ("tradition", "Traditional divine pre-existence expression; wider source possible")
    return (
        "formula",
        "Reviewed common devotional/cosmological expression or arbitrary source anchor; no distinctive QA citation",
    )


def main():
    out = Path(sys.argv[1])
    with (out / "hits.csv").open() as f:
        rows = list(csv.DictReader(f))
    labels = {}
    with (out / "labels.csv").open("w", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["code", "decision", "reason"])
        for r in rows:
            d, why = classify(r)
            labels[r["code"]] = d
            wr.writerow([r["code"], d, why])
    with (out / "pairs.csv").open() as f:
        pairs = list(csv.DictReader(f))
    with (out / "pair-judgments.csv").open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(pairs[0]) + ["decision"], lineterminator="\n")
        wr.writeheader()
        for row in pairs:
            x, y = labels[row["first"]], labels[row["second"]]
            d = "unestablished"
            if x in ("quote", "explanation") and y in ("quote", "explanation"):
                d = (
                    "continuous"
                    if row["pin"] == "BH00004"
                    and row["first_paragraph"] == row["second_paragraph"] == "438"
                    else "distinct"
                )
            wr.writerow(row | {"decision": d})
    print(Counter(labels.values()))
    cases = Counter((r["pin"], r["paragraph"], r["qa_paragraph"], labels[r["code"]]) for r in rows)
    with (out / "contexts.csv").open("w", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["pin", "paragraph", "qa_paragraph", "decision", "candidate_rows"])
        for k, n in sorted(cases.items()):
            wr.writerow([*k, n])
    print("cases", Counter(k[3] for k in cases))


if __name__ == "__main__":
    main()
