"""Score the five tests of the protocol. Usage: python3 score.py COLLECTION"""
import csv, json, random, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory
from predict import normalize

SEED, DEALS = 20261212, 99999
GROUPS = {1: (1, 129), 2: (130, 240), 3: (241, 366), 4: (367, 466), 5: (467, 579), 6: (580, 710), 7: (711, 836),
          9: (837, 967), 11: (968, 1087), 12: (1088, 1193), 14: (1194, 1410), 17: (1411, 1566)}
DAYS = list(GROUPS)
FOLD = str.maketrans({"ة": "ه", "ؤ": "و", "ئ": "ي", "ء": None})
norm = lambda s: normalize(s).translate(FOLD)
PRE = r"(?<!\S)(?:[وفبل]{0,2}(?:ال|لل)?)"      # و ف ب ل and the article, optional
THE = r"(?<!\S)(?:[وفبل]{0,2}(?:ال|لل))"        # article required
END = r"(?!\S)"
SON = r" (?:بن|ابن) "
TESTS = {
    "1 figure stated": {
        2: [r"(?<!\S)[وفبل]?(?:يظهره|تظهرنه|يظهرنه)" + END],
        3: [PRE + r"محمدا?" + END + r"(?! (?:بن|ابن|علي)(?!\S))", r"(?<!\S)[وفبل]?رسول الله" + END],
        4: [r"(?<!\S)[وفب]?رجع علي" + END + r"(?! (?:بن|ابن)(?!\S))", r"(?<!\S)(?:بن|ابن) علي" + END + r"(?! (?:بن|ابن)(?!\S))",
            PRE + r"علي (?:قبل|و ?فاطمه|و ?الحسن|(?:بن|ابن) ابي ?طالب)" + END, r"(?<!\S)[وفبل]?امير ?المومنين" + END],
        5: [PRE + r"فاطمه" + END, PRE + r"بتول" + END],
        6: [THE + r"حسن" + END],
        7: [r"(?<!علي بن )(?<!علي ابن )" + PRE + r"حسين" + END],
        9: [r"(?<!\S)[وفبل]?محمد" + SON + r"علي" + END, PRE + r"باقر" + END]},
    "2 figure implied by the order": {
        11: [PRE + r"موسي" + END, THE + r"كاظم" + END],
        12: [r"(?<!\S)[وفبل]?علي" + SON + r"موسي" + END, THE + r"رضا" + END],
        14: [r"(?<!\S)[وفبل]?علي" + SON + r"محمد" + END, THE + r"هادي" + END, THE + r"نقي" + END]},
    "3 recipient": {
        # Day 3 (ديان) and day 7 (سيد) are left out: the two readers of the register did not confirm the word.
        4: [PRE + r"وحيد" + END], 5: [PRE + r"كريم" + END], 6: [PRE + r"شجره" + END],
        9: [PRE + r"عظيم" + END],
        11: [PRE + r"حسين" + END, PRE + r"وهابي" + END], 12: [PRE + r"كاتب" + END, PRE + r"ابراهيم" + END]}}
HIDDEN = {3: ["محمد"], 4: ["وحيد"], 5: ["فاطمه", "كريم"], 6: ["الحسن"], 7: ["الحسين", "حسين"], 9: ["باقر", "عظيم"],
          11: ["حسين"], 12: ["كاتب", "ابراهيم"]}


def book(folder):
    raw = next(raw for pin, _, raw in inventory.records(Path(folder), "BB00005") if pin == "BB00005")
    paras = inventory.paragraphs(raw)
    return paras, {d: [norm(p) for p in paras[a - 1:b]] for d, (a, b) in GROUPS.items()}


def rates(count, size):
    return {d: count[d] / size[d] for d in DAYS}


def overlapping(name, stream):
    return sum(stream.startswith(name, i) for i in range(len(stream)))


def evaluate(table, rng, deals=DEALS):
    """table: {day: {group: rate}} for every prediction. Returns the statistic, the mean by chance and p."""
    share = {d: {g: (r[g] / sum(r.values()) if sum(r.values()) else 0) for g in DAYS} for d, r in table.items()}
    real = sum(share[d][d] for d in table)
    keys, high, total = list(table), 0, 0
    for _ in range(deals):
        x = sum(share[d][g] for d, g in zip(keys, rng.sample(DAYS, len(keys))))
        high += x >= real - 1e-12
        total += x
    return real, total / deals, (1 + high) / (deals + 1), share


def main():
    folder = sys.argv[1]
    _, groups = book(folder)
    words = {d: " ".join(p).split() for d, p in groups.items()}
    size = {d: len(w) for d, w in words.items()}
    out, rows = {"words": size, "tests": {}}, []
    tables = {}
    for test, predictions in TESTS.items():
        counts = {d: {g: sum(len(re.findall(x, p)) for x in patterns for p in groups[g]) for g in DAYS} for d, patterns in predictions.items()}
        tables[test] = counts
    for test, f in (("4 first letters", 0), ("5 last letters", -1)):
        stream = {g: "".join(w[f] for w in words[g]) for g in DAYS}
        tables[test] = {d: {g: sum(overlapping(n, stream[g]) for n in names) for g in DAYS} for d, names in HIDDEN.items()}
    for test, counts in tables.items():
        rate = {d: rates(c, size) for d, c in counts.items()}
        real, mean, p, share = evaluate(rate, random.Random(SEED))
        first = [d for d in counts if counts[d][d] and rate[d][d] == max(rate[d].values())]
        out["tests"][test] = dict(score=round(real, 3), chance=round(mean, 3), p=p, predictions=len(counts), own_group_first=first)
        for d, c in counts.items():
            rows.append([test, d, *(c[g] for g in DAYS), round(share[d][d], 3), sorted(rate[d].values(), reverse=True).index(rate[d][d]) + 1])
    running = 0
    for i, (test, r) in enumerate(sorted(out["tests"].items(), key=lambda x: x[1]["p"])):
        running = max(running, min(1, r["p"] * (len(out["tests"]) - i)))
        r["adjusted_p"] = round(running, 5)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with (HERE / "counts.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["test", "day", *(f"group {d}" for d in DAYS), "share of own group", "rank of own group"])
        w.writerows(rows)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
