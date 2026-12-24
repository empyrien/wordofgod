"""Build the reader packets. Usage: python3 kit.py COLLECTION OUT_DIR

Writes key.json (code -> day, kept from readers), packets.json (code -> paragraphs)
and one text file per reader half. Prints counts only."""
import json, random, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
sys.path.insert(0, str(HERE.parent / "blind"))
import inventory
from predict import normalize

SEED = 20261215
GROUPS = {3: (241, 366), 4: (367, 466), 5: (467, 579), 6: (580, 710), 7: (711, 836),
          9: (837, 967), 11: (968, 1087), 12: (1088, 1193), 14: (1194, 1410)}
CONTROLS = {3: "Muḥammad", 4: "‘Alí", 5: "Fáṭimah", 6: "Ḥasan", 7: "Ḥusayn", 9: "Muḥammad al-Báqir"}
TESTS = [11, 12, 14]
FOLD = str.maketrans({"ک": "ك", "ی": "ي", "ى": "ي"})
PHRASE = re.compile(r"(?<!\S)[وفبل]?ذلك الحرف(?!\S)")  # the narrow unit of the protocol, marked in the key
WIDE = re.compile(r"حرف")  # addendum 1
CAP, CUT = 16, 1500


def main(folder, out):
    out = Path(out)
    raw = next(raw for pin, _, raw in inventory.records(Path(folder), "BB00005") if pin == "BB00005")
    paras = inventory.paragraphs(raw)
    rng = random.Random(SEED)
    letters = "BCDFGHJKLMNPQRSTVWXZ"
    codes = set()
    while len(codes) < len(GROUPS):
        codes.add(rng.choice(letters) + rng.choice(letters))
    codes = sorted(codes)
    rng.shuffle(codes)
    key, packets, counts = {}, {}, {}
    for (day, (a, b)), code in zip(GROUPS.items(), codes):
        text = {n: normalize(paras[n - 1]).translate(FOLD) for n in range(a, b + 1)}
        narrow = [n for n in text if PHRASE.search(text[n])]
        hits = [n for n in text if WIDE.search(text[n])]
        counts[day] = {"narrow": len(narrow), "wide": len(hits)}
        take = []
        for n in hits[:CAP]:
            for m in (n, n + 1):
                if m <= b and m not in take:
                    take.append(m)
        key[code] = {"day": day, "role": "control" if day in CONTROLS else "test",
                     "register": CONTROLS.get(day), "paragraphs": take, "harf_paragraphs": hits, "that_letter_paragraphs": narrow}
        packets[code] = [{"paragraph": m, "text": paras[m - 1][:CUT]} for m in take]
    # Two halves, each mixing controls and tests.
    half1 = [c for c in codes if key[c]["day"] in (3, 5, 7, 11, 14)]
    half2 = [c for c in codes if key[c]["day"] in (4, 6, 9, 12)]
    rng.shuffle(half1); rng.shuffle(half2)
    orders = {"reader-1": half1, "reader-2": half1[::-1], "reader-3": half2, "reader-4": half2[::-1]}
    for reader, order in orders.items():
        lines = []
        for code in order:
            lines.append(f"=== Packet {code} ===")
            for p in packets[code]:
                lines.append(f"[¶{p['paragraph']}] {p['text']}")
            lines.append("")
        (out / f"{reader}-packets.txt").write_text("\n".join(lines), encoding="utf-8")
    (out / "key.json").write_text(json.dumps({"seed": SEED, "orders": orders, "key": key}, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "packets.json").write_text(json.dumps(packets, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"phrase paragraphs by day": counts,
                      "packet sizes": {key[c]["day"]: len(packets[c]) for c in codes}}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
