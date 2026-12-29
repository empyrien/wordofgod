"""List every paragraph by either author that may tie letters, names or amounts to the four elements.

python3 screen.py COLLECTION   writes screen.csv and, with a second argument, reader packets into that folder
"""
import csv, json, random, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
for p in ("partial-inventory", "blind"):
    sys.path.insert(0, str(HERE.parent / p))
import inventory
from predict import LETTER_NAMES, normalize

P = r"(?<!\w)(?:و|ف)?(?:ب|ل|ك|من)?(?:ال|ل)?"
ELEMENTS = {k: re.compile(P + v + r"(?!\w)") for k, v in dict(
    F="(?:نار|ناري|نارية|ناريه|اتش)",
    A="(?:هواء|هوا|هوائي|هوائية|هوائيه|هوايي|هواييه|هوي)",
    W="(?:ماء|مائي|مائية|مائيه|ماييه|اب)",
    E="(?:تراب|ترابي|ترابية|ترابيه|خاك)").items()}
COMMON = {"الف", "واو", "عين", "نون"}          # too frequent as ordinary words or too short to help
SPELLED = [s for s in LETTER_NAMES if s not in COMMON] + [s[:-1] for s in LETTER_NAMES if s.endswith("اء") and len(s) > 3]
LETTER = re.compile(r"(?<!\w)(?:و|ف)?(?:ب|ل|ك)?(?:ال|ل)?(?:حرف|حروف|احرف|" + "|".join(SPELLED) + r")(?:ه|ها)?(?!\w)")
NOUN = re.compile(r"(?<!\w)(?:و|ف|ب|ل)?(?:ال)?(?:عناصر|عنصر|طبائع|طبايع|اسطقس|اسطقسات)")
DEVELOPMENT = {("BB00003", n) for n in range(226, 233)}


def reasons(text):
    events = sorted((m.start(), k) for k, r in ELEMENTS.items() for m in r.finditer(text))
    why = set()
    if len({k for _, k in events}) == 4:
        why.add("four elements")
    for x, _ in events:
        kinds = {k for y, k in events if x <= y <= x + 150}
        if len(kinds) >= 3:
            why.add("three elements within 150 letters")
        if len(kinds) >= 2 and LETTER.search(text[max(0, x - 100):x + 250]):
            why.add("two elements beside a letter")
    if NOUN.search(text) and LETTER.search(text):
        why.add("the word element and a letter")
    return sorted(why)


def shown(paras, i):
    """The paragraph, or the parts of a long one around its elements, with a little of its neighbours."""
    words = paras[i].split()
    if len(words) > 350:
        keep = set()
        for n, w in enumerate(words):
            t = normalize(w)
            if any(r.fullmatch(t) for r in ELEMENTS.values()) or NOUN.match(t):
                keep.update(range(max(0, n - 60), min(len(words), n + 61)))
        out, last = [], -1
        for n in sorted(keep):
            if n != last + 1:
                out.append("[…]")
            out.append(words[n]); last = n
        words = out
    before = " ".join(paras[i - 1].split()[-60:]) if i else ""
    after = " ".join(paras[i + 1].split()[:60]) if i + 1 < len(paras) else ""
    return before, " ".join(words), after


def main():
    rows, packets = [], []
    for author in ("BB", "BH"):
        for pin, row, raw in inventory.records(Path(sys.argv[1]), author):
            paras = inventory.paragraphs(raw)
            for i, p in enumerate(paras):
                why = reasons(normalize(p))
                if why:
                    rows.append(dict(text=pin, paragraph=i + 1, words=len(p.split()), reasons="; ".join(why),
                                     development="yes" if (pin, i + 1) in DEVELOPMENT else ""))
                    packets.append((f"{pin}-{i + 1}", *shown(paras, i)))
    with open(HERE / "screen.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(len(rows), "paragraphs in", len({r["text"] for r in rows}), "texts,", sum(len(p[2].split()) for p in packets), "words shown")
    if len(sys.argv) > 2:
        out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
        random.Random(20261213).shuffle(packets)
        half = (len(packets) + 1) // 2
        key = {}
        for name, part in (("one", packets[:half]), ("two", packets[half:])):
            lines = []
            for n, (ident, b, t, a) in enumerate(part, 1):
                code = f"{name}-{n}"; key[code] = ident
                lines.append(f"### {code}\n\nBEFORE: {b}\n\nPASSAGE: {t}\n\nAFTER: {a}\n")
            (out / f"packet-{name}.md").write_text("\n".join(lines), encoding="utf-8")
        (HERE / "key.json").write_text(json.dumps(key, indent=0) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
