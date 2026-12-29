"""Call run(rows). When an allusion formula in the Bab (BB) introduces a wording, do works of Baha'u'llah (BH)
introduce that exact wording by a DIFFERENT formula more often than they do an equally widespread clause taken
intact from the same BB work? One setting, one statistic, one verdict, no fallback."""
import random
from collections import defaultdict, namedtuple

K, GAP, FMIN, FMAX, FLIPS, SEED, NONE = 4, 25, 2, 64, 9999, 1, frozenset()
Slot = namedtuple("Slot", "text kinds fam lang pin par i j formula")
# Allusion formulas, in the comparison spelling used below (ى > ي, ة > ه).
WHO = "الله عز جل تعالي سبحانه رسول النبي الصادق الباقر الرضا الامام امير علي".split()
CUE = dict.fromkeys(("ميفرمايد", "مي فرمايد", "ميفرمايند", "مي فرمايند"), "he-says-fa")
CUE["نازل شده"] = "sent-down"
for p in ("", "و", "ف"):
    CUE.update({p + c + "قوله": "his-saying" for c in ("", "ب", "ل", "ك")})
    CUE.update({f"{p}{c} {v}": "he-said" for c in ("كما", "حيث") for v in ("قال", "يقول")})
    CUE.update({f"{p}{v} {x}": "he-said" for v in ("قال", "يقول") for x in WHO})
    CUE.update({f"{p}{c} {v}": "sent-down" for c in ("كما", "ما", "قد", "لقد") for v in ("نزل", "انزل")})
    CUE.update({p + c: "allusion" for c in ("اليه الاشاره", "اشاره الي", "الاشاره الي", "اشار الي")})
FIRST = {c.split()[0] for c in CUE}
# Control formulas: they also point forward and open a clause, but claim no earlier text.
# Bare ان, وان and بان are left out because in Persian lines they can be the demonstrative.
OPEN = set("قل وقل فقل انه وانه فانه بانه لانه فان لان كه بگو".split())
# Passed over before the wording starts, in both arms: openers, speakers, honorifics, source names.
SKIP = OPEN | set(WHO) | set(
    "وتعالي تبارك وعز وجل وعلا ذكره شانه ثنائه جلاله اسمه بيانه الحق من قائل عليه عليهم السلام سلام صلي "
    "واله وسلم المؤمنين الحسين في كتابه كتاب الكتاب القران الفرقان المجيد الكريم الحكيم العزيز محكم "
    "سوره الحديث هذا المقام مقام اخر است".split())

def cue(w, i, b):  # (type, length) of an allusion formula starting at word i, else None
    for n in (2, 1) if w[i] in FIRST else ():
        if i + n <= b and " ".join(w[i:i + n]) in CUE:
            return CUE[" ".join(w[i:i + n])], n

def paragraphs(rows, side):  # spelling is folded for comparison only; word positions stay as supplied
    for pin, fam, lang, stops, words in rows:
        if pin[:2] == side:
            w, a = [x.replace("ى", "ي").replace("ة", "ه").replace("\u200c", "") for x in words], 0
            for par, b in enumerate([*stops, len(w)], 1):
                if a < min(b, len(w)):
                    yield pin, fam, lang, par, w, a, min(b, len(w))
                    a = b

def scan(rows, side):  # each forward-pointing formula with the K words it governs; empty kinds = control
    for pin, fam, lang, par, w, a, b in paragraphs(rows, side):
        i, last = a, a - GAP - 1
        while i < b:
            head = cue(w, i, b)
            if not head and w[i] not in OPEN:
                i += 1
                continue
            kinds, j, c = NONE, i, head
            while j < b and (c or w[j] in SKIP):
                kinds, j = (kinds | {c[0]}, j + c[1]) if c else (kinds, j + 1)
                c = cue(w, j, b) if head and j < b else None
            if j + K <= b and (head or i - last > GAP) and not any(cue(w, x, b) for x in range(j, j + K)):
                yield Slot(" ".join(w[j:j + K]), kinds, fam, lang, pin, par, i, j, " ".join(w[i:j]))
            i, last = j, j if head else last

def where(s):  # word positions are 1-based within the record
    return (f"{s.text} | {s.pin} family={s.fam} lang={s.lang} paragraph={s.par} formula={s.i + 1}-{s.j} "
            f"wording={s.j + 1}-{s.j + K} | {s.formula} [{'+'.join(sorted(s.kinds)) or 'control'}]")

def run(rows):
    rows = sorted(((pin, fam or pin, *rest) for pin, fam, *rest in rows), key=lambda r: r[0])
    mixed = {r[1] for r in rows if r[0][:2] == "BB"} & {r[1] for r in rows if r[0][:2] == "BH"}
    rows = [r for r in rows if r[1] not in mixed]
    found = list(scan(rows, "BB"))
    cued = [s for s in found if s.kinds]
    want, cued_texts = {s.text for s in found}, {s.text for s in cued}
    have, under, pool, by_work = defaultdict(set), defaultdict(list), defaultdict(list), defaultdict(float)
    for _, fam, _, _, w, a, b in paragraphs(rows, "BH"):
        for j in range(a, b - K + 1):
            text = " ".join(w[j:j + K])
            if text in want and len(have[text]) <= FMAX:
                have[text].add(fam)
    for s in scan(rows, "BH"):
        if s.kinds and s.text in want:
            under[s.text].append(s)
    band = {t: len(f).bit_length() for t, f in have.items() if FMIN <= len(f) <= FMAX}
    for q in found:
        if q.text in band and q.text not in cued_texts:
            pool[q.fam, q.lang, band[q.text]].append(q)
    def again(text, kinds):  # BH slots that introduce this wording by a wholly different formula
        return [h for h in under.get(text, ()) if not h.kinds & kinds]
    used, trials = set(), []
    for s in cued:
        free = [q for q in pool[s.fam, s.lang, band.get(s.text)] if q.text not in used]
        if free and s.text not in used:
            q = min(free, key=lambda q: (q.pin != s.pin, abs(q.j - s.j), q.j))
            used |= {s.text, q.text}
            x, y = (len({h.fam for h in again(t, s.kinds)}) / len(have[t]) for t in (s.text, q.text))
            trials.append((x, y, s, q))
            by_work[s.fam] += x - y
    diffs, seen, rng = list(by_work.values()), sum(by_work.values()), random.Random(SEED)
    beat = sum(sum(v if rng.random() < 0.5 else -v for v in diffs) >= seen - 1e-9 for _ in range(FLIPS))
    p_value = (1 + beat) / (1 + FLIPS)
    real, ctrl = (sum(t[k] for t in trials) / max(1, len(trials)) for k in (0, 1))
    linked = sorted((t for t in trials if t[0]), key=lambda t: -round(t[0] * len(have[t[2].text])))
    enough = len(trials) >= 80 and len(by_work) >= 25
    good = p_value <= 0.01 and real >= 2 * ctrl and real - ctrl >= 0.03 and len(linked) >= 10
    return {"verdict": "UNINFORMATIVE" if not enough else "PASS" if good else "NULL",
            "mixed_families_dropped": len(mixed), "eligible_wordings": sum(t in band for t in cued_texts),
            "pairs": len(trials), "bb_works": len(by_work), "linked_wordings": len(linked),
            "cued_rate": real, "control_rate": ctrl, "p": p_value,
            "examples": [(where(s), where(again(s.text, s.kinds)[0]), where(q)) for _, _, s, q in linked[:12]]}

if __name__ == "__main__":  # toy corpora: BH re-cues the wording (want PASS), then only repeats it (want NULL)
    t = lambda tag, n=K: [f"{tag}.{k}" for k in range(n)]
    for link in (["كما", "قال"], ["x"]):
        toy = [(f"BB{n}", f"b{n}", "ar", [], t(f"u{n}", 30) + ["قوله"] + t(f"r{n}") + t(f"v{n}", 30)
                + ["فانه"] + t(f"c{n}")) for n in range(90)]
        toy += [(f"BH{n}", f"h{n}", "ar", [], link + t(f"r{n % 90}") + t(f"c{n % 90}")) for n in range(180)]
        print(run(toy)["verdict"])
