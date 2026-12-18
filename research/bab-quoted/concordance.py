"""List every passage of ten or more words that Bahá'u'lláh's texts share with the Báb's. Written after the sample was frozen.

Usage: python3 concordance.py COLLECTION QURAN_JSON
"""
import csv
import sys
from collections import Counter

import extract


def table(bab, baha, quotes, _):
    rows = [q for q in quotes if q["matched"] >= extract.MATCHED]
    rows.sort(key=lambda q: (q["source"], q["source_paragraph"], q["source_start"], q["pin"], q["paragraph"]))
    with open(extract.HERE / "quotations.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["bab_id", "bab_title", "bab_paragraph", "bahaullah_id", "bahaullah_title", "bahaullah_paragraph",
                    "words_shared", "other_bab_texts_with_it", "word_of_saying_before", "opening_words"])
        for q in rows:
            _, at, pieces = baha[q["pin"]][1][q["paragraph"] - 1]
            w.writerow([q["source"], bab[q["source"]][0].get("Title", ""), q["source_paragraph"], q["pin"],
                        baha[q["pin"]][0].get("Title", ""), q["paragraph"], q["matched"], q["sources"] - 1,
                        "yes" if extract.cued(baha, q) else "no", " ".join(pieces[at[q["start"]]:at[q["start"]] + 8])])
    print(len(rows), "passages in", len({q["pin"] for q in rows}), "texts from", len({q["source"] for q in rows}), "works,",
          len({(q["source"], q["source_paragraph"]) for q in rows}), "paragraphs")
    print(Counter(q["source"] for q in rows).most_common(8))
    most = Counter()
    for k in {(q["source"], q["source_paragraph"], q["pin"]) for q in rows}:
        most[k[:2]] += 1
    print("quoted in most texts", most.most_common(10))


if __name__ == "__main__":
    sys.argv.append("--write")
    extract.write = table
    extract.main()
