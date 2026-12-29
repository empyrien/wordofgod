"""Test 6 and reading 7. Usage: python3 stones.py COLLECTION"""
import csv, itertools, json, re, sys
from score import DAYS, END, GROUPS, HERE, PRE, book

STONES = {1: PRE + r"الماس" + END, 3: PRE + r"ياقوت" + END, 4: PRE + r"لعلا?" + END}
EVERY = {"diamond": r"(?<!\S)[وفب]?(?:الالماس|الماسا?|لالماس|الماسه)" + END, "ruby (yaqut)": PRE + r"ياقوت\S*", "pale ruby (la'l)": PRE + r"لعلا?" + END,
         "emerald": PRE + r"زمرد\S*"}


def main():
    _, groups = book(sys.argv[1])
    size = {d: len(" ".join(p).split()) for d, p in groups.items()}
    left = [d for d in DAYS if d not in (5, 6, 7)]
    count = {d: {g: sum(len(re.findall(x, p)) for p in groups[g]) for g in DAYS} for d, x in STONES.items()}
    rate = {d: {g: count[d][g] / size[g] for g in left} for d in STONES}
    share = {d: {g: (r[g] / sum(r.values()) if sum(r.values()) else 0) for g in left} for d, r in rate.items()}
    deals = [sum(share[d][g] for d, g in zip(STONES, x)) for x in itertools.permutations(left, 3)]
    real = sum(share[d][d] for d in STONES)
    out = dict(score=round(real, 3), chance=round(sum(deals) / len(deals), 3), p=round(sum(x >= real - 1e-12 for x in deals) / len(deals), 5), deals=len(deals),
               counts={str(d): c for d, c in count.items()})
    (HERE / "stones.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(out)
    rows = []
    for label, x in {**EVERY, "address": r"(?<!\S)[وف]?ان يا ?(?=\S)"}.items():
        for g in DAYS:
            for i, text in enumerate(groups[g]):
                for m in re.finditer(x, text):
                    rows.append([label, g, GROUPS[g][0] + i, " ".join(text[:m.start()].split()[-12:]), m[0].strip(), " ".join(text[m.end():].split()[:10])])
    with (HERE / "stones-and-addresses.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["search", "group", "paragraph", "before", "word", "after"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
