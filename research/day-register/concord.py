"""Every place in the book with a word of the register. Usage: python3 concord.py COLLECTION"""
import csv, re, sys
from score import DAYS, END, GROUPS, HERE, PRE, TESTS, book

WORDS = {"return": r"(?<!\S)(?:[وفبل]{0,2}(?:ال|لل)?)(?:رجع|رجعت|رجعه|رجعا|يرجع|رجوع|رجعتهم|راجع|ارجع|رجعوا|ترجع|يرجعن|رجعي)" + END,
         "first to believe": r"(?<!\S)[وفبل]?اول (?:من|مومن|المومنين|ما) ?(?:امن|اتبع|اجاب|صدق)?",
         "good word": r"(?<!\S)[وفبل]{0,2}(?:ال)?كلمه (?:ال)?طيبه" + END,
         "letter": PRE + r"حرف" + END}


def main():
    _, groups = book(sys.argv[1])
    rows = []
    searches = {**{k: (v, None) for k, v in WORDS.items()},
                **{f"{t[2:]}, day {d}": ("|".join(f"(?:{x})" for x in p), d) for t, q in TESTS.items() for d, p in q.items()}}
    for label, (pattern, own) in searches.items():
        for g in DAYS:
            for i, text in enumerate(groups[g]):
                for m in re.finditer(pattern, text):
                    left, right = text[:m.start()].split()[-9:], text[m.end():].split()[:9]
                    rows.append([label, g, GROUPS[g][0] + i, " ".join(left), m[0], " ".join(right), "" if own is None else int(g == own)])
    with (HERE / "places.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["search", "group", "paragraph", "before", "word", "after", "in the day's own group"])
        w.writerows(rows)
    print(len(rows))


if __name__ == "__main__":
    main()
