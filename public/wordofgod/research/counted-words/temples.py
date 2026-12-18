"""Predict faulty names in the nineteen temples from their numbers, and compare a second list. Usage: python3 temples.py COLLECTION"""
import json, re, sys
from pathlib import Path
from figures import HERE, K, VALUES, changes, inventory, value


def main():
    texts = {pin: inventory.paragraphs(raw) for pin, _, raw in inventory.records(Path(sys.argv[1]), "BB") if pin in ("BB00005", "BB00108")}
    second = {}
    for k in range(3, 22):
        names = [K(x) for x in re.split(r"[-–]", texts["BB00108"][k - 1])]
        second[k - 2] = [n for n in names if n]
    cells, odd = [], []
    for row in range(1, 20):
        raw = texts["BB00005"][1508 + row - 1]
        parts = re.findall(r"[^\d]+|[\d ]+", raw)
        words, numbers = [], []
        for p in parts:
            if re.search(r"\d", p):
                numbers.append([int(n) for n in p.split()][::-1])
            elif K(p):
                words.append(K(p).split())
        # The label is «الهيكل» and an ordinal. «والعشر», the rest of the ordinal, ends the first group from row 11 on.
        words[0] = [w for w in words[0][2:] if w != "والعشر"]
        for line, (w, n) in enumerate(zip(words, numbers)):
            if row > 10 and line == 0:
                n = n[::-1]  # typed in the order of the words here, see addendum.md
            if row == 1:
                w = [x for x in (re.sub("^يا", "", y) for y in w) if x]
            if row == 19 and line == 1:
                w = w[:-2] + [" ".join(w[-2:])]
            if len(w) != len(n):
                odd.append(dict(row=row, line=line + 1, words=w, numbers=n))
                continue
            for j, (a, b) in enumerate(zip(w, n)):
                cells.append(dict(row=row, column=j + 1 + 5 * line, word=a, number=b, value=sum(value(x) for x in a.split())))
    for c in cells:
        names = second.get(c["row"], [])
        whole = c["row"] in (1, 2, 3, 4) and len(names) >= 11
        c["second"] = names[c["column"] - 1] if (whole or c["column"] == 1) and len(names) >= c["column"] else None
        c["second_value"] = value(c["second"].replace(" ", "")) if c["second"] else None
        if c["value"] != c["number"]:
            c["predicted"] = sorted({new for step, new in changes(c["word"]) if c["value"] + step == c["number"]})
    bad = [c for c in cells if c["value"] != c["number"]]
    out = dict(cells=len(cells), word_has_number=len(cells) - len(bad), unaligned=odd,
               one_prediction=sum(len(c["predicted"]) == 1 for c in bad),
               with_second=sum(len(c["predicted"]) == 1 and bool(c["second"]) for c in bad),
               confirmed=sum(len(c["predicted"]) == 1 and c["second"] == c["predicted"][0] for c in bad),
               faulty=bad, all=cells)
    (HERE / "temples.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("all", "faulty")}, ensure_ascii=False))
    for c in bad:
        print(c)


if __name__ == "__main__":
    main()
