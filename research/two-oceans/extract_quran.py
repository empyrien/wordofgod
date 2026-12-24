"""Third sample: Qur’an verses that Bahá’u’lláh quotes, with the words around them. Usage: python3 extract_quran.py COLLECTION quran.json"""
import csv, json, re, sys
from collections import Counter, defaultdict
from extract import HERE, Path, inventory, norm

RUN, COMMON, BEFORE, AFTER, NEAR = 5, 8, 25, 90, 40
MEAN = re.compile(r"(?<!\S)و?(?:ال)?(?:مقصود|مراد|يعني|معني|معاني|تفسير|تاويل|مقصودش|معنيش|اراد)(?!\S)")
skeleton = lambda w: re.sub("[اويه]", "", w) or w


def quran(path):
    grams = {}
    for s in json.loads(Path(path).read_text(encoding="utf-8")):
        words = [(skeleton(w), v["id"]) for v in s["verses"] for w in norm(v["text"].replace("ٱ", "ا")).split()]
        for i in range(len(words) - RUN + 1):
            grams.setdefault(tuple(w for w, _ in words[i:i + RUN]), f"{s['id']}:{words[i][1]}")
    return grams


def main():
    grams, found, spread = quran(sys.argv[2]), [], defaultdict(set)
    for pin, row, raw in inventory.records(Path(sys.argv[1]), "BH"):
        words = [(w, i) for i, p in enumerate(inventory.paragraphs(raw), 1) for w in norm(p).split()]
        sk, k = [skeleton(w) for w, _ in words], 0
        while k <= len(sk) - RUN:
            g = tuple(sk[k:k + RUN])
            if g not in grams:
                k += 1
                continue
            e = k + RUN
            while e < len(sk) and tuple(sk[e - RUN + 1:e + 1]) in grams:
                e += 1
            spread[g].add(pin)
            found.append((pin, words, k, e, grams[g], g))
            k = e
    rows, seen = [], set()
    for pin, words, a, e, ref, g in found:
        text = lambda i, j: " ".join(w for w, _ in words[max(0, i):j])
        if len(spread[g]) > COMMON or not MEAN.search(text(a - 12, a) + " " + text(e, e + NEAR)):
            continue
        key = text(e, e + 12)
        if key in seen:
            continue
        seen.add(key)
        rows.append([f"Q{len(rows) + 1:03}", pin, words[a][1], ref, text(a - BEFORE, a), text(a, e), text(e, e + AFTER), inventory.link(pin, words[a][1])])
    with (HERE / "places-quran.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["id", "text", "paragraph", "verse", "before", "quoted", "after", "link"]); w.writerows(rows)
    print(json.dumps({"quotations": len(found), "not stock phrases": sum(len(spread[f[5]]) <= COMMON for f in found), "near a word for meaning": len(rows),
                      "texts": len({r[1] for r in rows}), "largest": Counter(r[1] for r in rows).most_common(5)}))


if __name__ == "__main__":
    main()
