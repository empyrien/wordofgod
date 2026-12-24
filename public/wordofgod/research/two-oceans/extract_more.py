"""Second sample: «يعني» and «معني/تفسير/تاويل …» with a word the rule covers among the twelve words before. Usage: python3 extract_more.py COLLECTION"""
import csv, json, re, sys
from collections import Counter
from extract import HERE, BEFORE, AFTER, SAME, Path, inventory, norm

MARK = re.compile(r"(?<!\S)(?:يعني|مراد (?:از|من)|المراد (?:من|به|منه)|(?:معني|تفسير|تاويل) (?:اين|هذه|هذا|ان|قوله|قول|ايه))(?!\S)")
WORDS = dict(
    G=r"وجه|لقا|لقايه|لقايي|عرش|يد|ربك|ربكم|ربهم|ربنا|ربه|الرب|رب|الرحمن|ياتي|ياتيهم|الله|الهي|خداوند|خدا|يزدان",
    D=r"قيامت|القيامه|قيامه|ساعت|الساعه|ساعه|حشر|يوم|محشر|بعث|صور|الصور|حساب|ميزان|الميزان|القارعه|الواقعه|الحاقه|الطامه",
    W=r"عبادت|العباده|نعبد|اعبدوا|يعبدون|ليعبدون|صلوه|الصلوه|سجده|سجود|دعا|ادعوني|نستعين|نماز",
    P=r"صراط|الصراط|سبيل|السبيل|هدايت|الهدي|هدي|اهدنا|طريق|الطريق",
    B=r"مومن|المومن|مومنين|المومنين|المومنون|امنوا|ابرار|الابرار|المقربين|المقربون",
    U=r"كافر|الكافر|كافرين|الكافرين|الكافرون|كفروا|كفار|الكفار|مشرك|مشركين|المشركين|المشركون|ضالين|الضالين|المغضوب|ظالمين|الظالمين|فاسقين|الفاسقين|منافق|المنافقين")
TERM = {k: re.compile(rf"(?<!\S)و?ب?ل?(?:{v})(?!\S)") for k, v in WORDS.items()}
NEAR = 12


def main():
    rows, seen, total, kinds = [], set(), 0, Counter()
    for pin, row, raw in inventory.records(Path(sys.argv[1]), "BH"):
        words = [(w, i) for i, p in enumerate(inventory.paragraphs(raw), 1) for w in norm(p).split()]
        text, starts, at = " ".join(w for w, _ in words), {}, 0
        for k, (w, _) in enumerate(words):
            starts[at] = k
            at += len(w) + 1
        for m in MARK.finditer(text):
            total += 1
            a, n = starts[m.start()], len(m.group().split())
            near = " ".join(w for w, _ in words[max(0, a - NEAR):a])
            if not m.group().startswith(("يعني",)):
                near += " " + " ".join(w for w, _ in words[a + n:a + n + NEAR])
            found = [k for k, r in TERM.items() if r.search(near)]
            after = [w for w, _ in words[a + n:a + n + AFTER]]
            key = " ".join(after[:SAME])
            if not found or key in seen:
                continue
            seen.add(key)
            kinds.update(found)
            rows.append([f"F{len(rows) + 1:03}", pin, words[a][1], " ".join(w for w, _ in words[max(0, a - BEFORE):a]), m.group(), " ".join(after),
                         inventory.link(pin, words[a][1])])
    with (HERE / "places-more.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["id", "text", "paragraph", "before", "marker", "after", "link"]); w.writerows(rows)
    print(json.dumps({"places": total, "with a word the rule covers": len(rows), "texts": len({r[1] for r in rows}), "by word": kinds}))


if __name__ == "__main__":
    main()
