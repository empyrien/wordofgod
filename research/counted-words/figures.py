"""Compare the figures in the typed texts with the words beside them. Usage: python3 figures.py COLLECTION"""
import csv, json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory
K = inventory.normalize

ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUES = dict(zip(ABC, (*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000)))
FOLD = str.maketrans("پچژگةؤئء", "بجزكهويا")
DOTS = ["بتثني", "جحخ", "دذ", "رز", "سش", "صض", "طظ", "عغ", "فق"]
SWAP = {a: [b for b in g if b != a] for g in DOTS for a in g}
KNOWN = {152, 669, 66}
REFER = {K(w) for w in "سنه سنة سال هجري صفحه ص باب واحد آيه سوره سورة الباب الواحد السنة سنين صفحة".split()}
DIGIT = re.compile(r"\d+")
DEALS, SEED = 9999, 14122026


def letters(word):
    return word.translate(FOLD)


def value(word):
    word = letters(word)
    return sum(VALUES[c] for c in word) if all(c in VALUES for c in word) else None


def tabled(pin, k):
    return pin == "BB00108" or pin == "BB00005" and (1424 <= k <= 1435 or 1509 <= k <= 1527) or pin == "BB00047" and k == 23


def strip(text):
    for pair in (r"\([^()]*\)", r"\[[^\[\]]*\]", r"\{[^{}]*\}"):
        text = re.sub(pair, " ", text, flags=re.S)
    return re.sub(r"^\W*\d+", " ", text)


def tokens(text):
    out, end = [], 0
    for m in DIGIT.finditer(text):
        out += K(text[end:m.start()]).split() + [(int(m.group()), len(m.group()))]
        end = m.end()
    return out + K(text[end:]).split()


def places(folder):
    seen, counts = {}, Counter()
    for pin, _, raw in inventory.records(folder):
        for k, text in enumerate(inventory.paragraphs(raw), 1):
            row = tokens(strip(text))
            words = [t for t in row if isinstance(t, str)]
            at = 0
            for t in row:
                if isinstance(t, str):
                    at += 1
                    continue
                number, size = t
                author = pin[:2]
                counts[author, "figures outside brackets"] += 1
                if not 2 <= size <= 4 or number < 20:
                    continue
                if tabled(pin, k):
                    counts[author, "in a table"] += 1
                    continue
                before, after = words[max(0, at - 3):at], words[at:at + 3]
                if number in KNOWN:
                    counts[author, "known forms of Bahá"] += 1
                    continue
                if REFER & set(before[-2:] + after[:2]):
                    counts[author, "dates and references"] += 1
                    continue
                key = author, number, tuple(before), tuple(after)
                if key in seen:
                    seen[key]["repeats"] += 1
                else:
                    seen[key] = dict(author=author, pin=pin, paragraph=k, number=number, digits=len(str(number)),
                                     before=before, after=after, repeats=0)
    return list(seen.values()), counts


def groups(p):
    b, a = p["before"], p["after"]
    return [b[-n:] for n in (1, 2, 3) if len(b) >= n] + [a[:n] for n in (1, 2, 3) if len(a) >= n]


def sums(p):
    out = defaultdict(list)
    for g in groups(p):
        v = [value(w) for w in g]
        if None not in v:
            out[sum(v)].append(" ".join(g))
    return out


def changes(text):
    """Every text that differs by the dots of one letter, with the change in value."""
    for i, c in enumerate(letters(text)):
        for d in SWAP.get(c, ()):
            yield VALUES[d] - VALUES[c], text[:i] + d + text[i + 1:]


def near(p):
    out = defaultdict(list)
    for total, texts in sums(p).items():
        for t in texts:
            for step, new in changes(t):
                out[total + step].append((t, new))
    return out


def deal(rows, table, rng):
    strata = defaultdict(list)
    for i, r in enumerate(rows):
        strata[r["author"], r["digits"]].append(i)
    real = sum(r["number"] in t for r, t in zip(rows, table))
    found = []
    for _ in range(DEALS):
        n = 0
        for idx in strata.values():
            numbers = [rows[i]["number"] for i in idx]
            rng.shuffle(numbers)
            n += sum(x in table[i] for i, x in zip(idx, numbers))
        found.append(n)
    return dict(places=len(rows), hits=real, expected=round(sum(found) / DEALS, 2), p=(1 + sum(f >= real for f in found)) / (DEALS + 1))


def holm(tests):
    order, top = sorted(tests, key=lambda t: t["p"]), 0
    for i, t in enumerate(order):
        top = max(top, min(1, t["p"] * (len(order) - i)))
        t["adjusted"] = round(top, 4)


def main():
    rows, counts = places(Path(sys.argv[1]))
    rng = random.Random(SEED)
    exact = [sums(r) for r in rows]
    result = {"left_out": {f"{a}: {b}": n for (a, b), n in sorted(counts.items())}, "tests": {}}
    for author in ("BB", "BH"):
        pick = [i for i, r in enumerate(rows) if r["author"] == author]
        result["tests"][f"A {author}"] = deal([rows[i] for i in pick], [exact[i] for i in pick], rng)
    rest = [i for i, r in enumerate(rows) if r["number"] not in exact[i]]
    close = {i: near(rows[i]) for i in rest}
    result["tests"]["C"] = deal([rows[i] for i in rest], [close[i] for i in rest], rng)
    holm(list(result["tests"].values()))
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(HERE / "places.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("pin paragraph number before after repeats equal_words one_change link".split())
        for i, r in enumerate(rows):
            out.writerow([r["pin"], r["paragraph"], r["number"], " ".join(r["before"]), " ".join(r["after"]), r["repeats"],
                          " / ".join(exact[i].get(r["number"], [])),
                          " / ".join(f"{a} > {b}" for a, b in close.get(i, {}).get(r["number"], [])),
                          inventory.link(r["pin"], r["paragraph"])])
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
