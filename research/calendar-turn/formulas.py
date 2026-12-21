"""How often would ordinary local wording give the observed return?"""

from forecast import BY_WORD, HERE, earlier, family, EXCLUDE, lines, prefixes, store
from collections import Counter, defaultdict
import sys
from screen import collapse

FILE = HERE / "formulas.json.gz"
EXTRA = [
    "قصدت المقام الاعلي والافق الابهي",
    "المقام الاعلي والافق الابهي",
    "الرفيق الاعلي وامن اذ ظهر المنظر الاكبر",
    "اسمه الاعظم",
    "الافق الاعلي وقطع السبيل",
    "الملأ الاعلى واهل سرادق الابهي",
    "الملأ الاعلى واهل سرادق الاكبر",
    "يا قلم الاعلي اذكر في هذا الحين",
    "شهد ربنا ومقصودنا بوحدانية ذاته وفردانية نفسه",
    "في كل الاحوال علي اظهار امره واعلاء كلمته",
    "قصدت المقام الاعلي والافق الابهي الي ان حضرت",
]


def count(source, pi):
    out = defaultdict(list)
    matches = defaultdict(list)
    patterns = {
        s: "".join(collapse(q) for q in s.replace("أ", "ا").replace("ى", "ي").split())
        for s in EXTRA
    }
    for k, n, w in source:
        row = prefixes(w)
        name = "known" if pi and family(k) in EXCLUDE else k[:2] if pi else "inba"
        word = [t for _, t in row]
        if any(
            z in " ".join(w)
            for z in (
                "الاعلي",
                "المقام",
                "الافق",
                "العرش",
                "مقصودنا",
                "اسمه",
                "الاحوال",
                "سرادق",
            )
        ):
            joined = "".join(collapse(q) for q in word)
            for s, pat in patterns.items():
                if pat in joined:
                    matches[s].append([k, n])
        for j, (pos, v) in enumerate(row):
            if v not in ("الاعلي", "الافق", "سرادق"):
                continue
            ahead = row[j + 1 : j + 20]
            before = word[j - 1] if j else ""

            def put(case, where=0):
                a, t = ahead[where] if len(ahead) > where else (0, "")
                out[name + "/" + case].append([k, n, pos, a, t])

            if v == "الافق":
                put("horizon")
                if ahead and ahead[0][1] in BY_WORD:
                    put("horizon-chart")
                continue
            if v == "سرادق":
                put("pavilion")
                continue
            first = next(
                (i for i, (a, b) in enumerate(ahead) if a - pos <= 19 and b in BY_WORD),
                None,
            )
            if first is not None:
                put("next", first)
            if len(ahead) < 1:
                continue
            q, t = ahead[0]
            put("single", 1)
            if t.startswith("ال") and (w[q - 1].startswith("وال") or w[q - 2] == "و"):
                put("definite", 1)
            if before == "الملا":
                put("assembly")
            if t == "الافق":
                put("ala-horizon", 1)
                if before == "المقام":
                    put("station", 1)
                    if w[q - 1].startswith("وال") or w[q - 2] == "و":
                        put("station-and", 1)
            if t in ("اهل", "واهل") and word[j + 2 : j + 3] == ["سرادق"]:
                put("tent", 2)
    return dict(sites=out, matches=matches)


def stats(s):
    return {
        label: [
            len(vals),
            len({family(k) if isinstance(k, str) else k for k, *_ in vals}),
            Counter(t for *_, t in vals).most_common(6),
        ]
        for label, vals in s["sites"].items()
    }


def run(folder, old):
    return dict(previous=count(earlier(old), True), volumes=count(lines(folder), False))


if __name__ == "__main__":
    x = run(*sys.argv[1:3])
    store(FILE, x, "--save" in sys.argv)
    for k, d in x.items():
        for label, v in stats(d).items():
            if label.startswith("BH/") or "station" in label:
                print(label, v)
        print(k, [(a, len(b)) for a, b in d["matches"].items()])
