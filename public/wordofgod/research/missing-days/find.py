"""Find pieces of the Book of Five Modes by their fixed phrases. Usage: python3 find.py COLLECTION [TYPED.txt ...]"""
import csv, json, re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parent / "day-register"), str(HERE.parent / "partial-inventory")]
import inventory
from score import norm as base, GROUPS

def norm(s):
    s = re.sub(r"(?<!\S)شي ي?(?!\S)", "شي", base(s))
    return re.sub(r"(?<!\S)و (?=\S)", "و", re.sub(r"(?<!\S)يا (?=الهي)", "يا", s))

# The five modes of the 60 known pieces begin at these paragraphs of BB00005.
STARTS = [1, 34, 55, 82, 107, 130, 159, 181, 200, 223, 241, 272, 289, 311, 339, 367, 393, 409, 428, 448, 467, 496, 517, 542,
          561, 580, 610, 638, 658, 686, 711, 742, 766, 788, 810, 837, 868, 888, 911, 941, 968, 1001, 1020, 1044, 1068, 1088,
          1168, 1182, 1187, 1194, 1305, 1330, 1359, 1383, 1411, 1448, 1475, 1498, 1541, 1567]
NAMES = {1: "اله", 2: "اوحد", 3: "احد", 4: "احيي", 5: "اقوم", 6: "ابهي", 7: "اجلل", 8: "اعز", 9: "اجمل", 10: "اعظم",
         11: "انور", 12: "اقدم", 13: "اكمل", 14: "اقرب", 15: "احكم", 16: "اقدر", 17: "اعلم"}
MISSING = (8, 10, 13, 15, 16)
W = r"(?!\S)"
MODES = {
    "1 verses": r"قل الله \S+ فوق كل ذي \S+ لن يقدر ?ان يمتنع عن مليك سلطان",
    "2 prayer": r"سبحانك اللهم (?:يا ?الهي )?لاشهدنك",
    "3 homily": r"^(?:بسم الله \S+ \S+ )?الحمد لله الذي قد \S+ .{0,60}(?:الممكنات|الموجودات|السموات|الحمديات)",
    "4 commentary": r"الحمد لله الذي لا اله الا ?هو ?\S+ \S+ وانما البها\S* ",
    "5 Persian": r"^(?:بسم الله \S+ \S+ )?\S+ \S+ .{0,60}(?:سزاوار بوده وهست|سزا ?است) كه"}


def hits(paras):
    """Every (mode, paragraph) with a fixed phrase. A mode is recorded at its first paragraph after a gap of ten."""
    out = []
    for i, p in enumerate(paras, 1):
        for m, x in MODES.items():
            if re.search(x, p) and not any(a == m and i - b <= 10 for a, b in out):
                out.append((m, i))
    return out


def name_days(paras):
    """Days whose name stands twice after «In the Name of God»."""
    text = "\n".join(paras)
    return sorted(d for d, n in NAMES.items() if re.search(rf"بسم الله ال{n} ال{n}{W}", text))


def pairs(paras):
    """The doubled superlatives «the Most X, the Most X» anywhere in the text, with their counts."""
    c = Counter()
    for p in paras:
        for x in re.findall(r"(?<!\S)(?:هو)?ال(ا\S{2,3}) ال\1(?!\S)", p):
            c[x] += 1
    return c


def main():
    folder = Path(sys.argv[1])
    rows, known = [], {}
    for pin, row, raw in inventory.records(folder, "B"):
        paras = [norm(p) for p in inventory.paragraphs(raw)]
        if pin == "BB00005":
            for k, (a, b) in enumerate(zip(STARTS, STARTS[1:])):
                want = list(MODES)[k % 5]
                known.setdefault(want, []).append(want in {m for m, _ in hits(paras[a - 1:b - 1])})
            continue
        h = hits(paras)
        days = name_days(paras)
        if h or set(days) & set(MISSING):
            rows.append([pin, sum(len(p.split()) for p in paras), len(paras), "; ".join(f"{m[2:]} ¶{i}" for m, i in h[:40]),
                         " ".join(map(str, days)), " ".join(f"{x}:{n}" for x, n in pairs(paras).most_common(5))])
    for f in sys.argv[2:]:
        # A typed volume has no reliable paragraphs: windows of sixty words, step thirty.
        words = norm(re.sub(r"[ \t\r\n]+", " ", Path(f).read_text(encoding="utf-8-sig", errors="replace"))).split()
        for m, x in MODES.items():
            x = x.replace("^(?:بسم الله \\S+ \\S+ )?", "(?<!\\S)")
            text = " ".join(words)
            for z in re.finditer(x, text):
                at = text.count(" ", 0, z.start())
                near = words[max(0, at - 30):at + 400]
                rows.append([Path(f).stem + f" word {at}", 400, "", m[2:], " ".join(map(str, name_days([" ".join(near)]))),
                             " ".join(f"{a}:{n}" for a, n in pairs([" ".join(near)]).most_common(5))])
    with (HERE / "candidates.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["text", "words", "paragraphs", "fixed phrases", "days named after the basmala", "doubled superlatives"])
        w.writerows(rows)
    print({m: f"{sum(v)}/{len(v)}" for m, v in known.items()}, len(rows))


if __name__ == "__main__":
    main()
