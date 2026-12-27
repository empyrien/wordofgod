"""python3 bab_seams.py target.txt reference.txt"""
import math, random, re, sys, unicodedata as U
from collections import Counter

ALIF, DARK = "\u0627", "بتثجخدذزشضظغفو"
FOLD = str.maketrans("\u064a\u0649\u0643\u0629\u0671\u06d5", "\u06cc\u06cc\u06a9\u0647\u0627\u0647",
                     "\u0621\u0640\u200c\u200d\u200e\u200f")
LIGHT = "احرسصطعقكلمنهي".translate(FOLD)

def cola(text):
    t = "".join(c for c in U.normalize("NFKD", text) if not U.combining(c))
    return [c.split() for c in re.split(r"[^\w ]|\d", t.translate(FOLD)) if c.strip()]

def select(text, twins=DARK, like=True, alif=True):
    out, last = [], -2
    for n, c in enumerate(text):
        if n - last < 2: continue
        for i, j in ((i, j) for i in range(len(c)) for j in range(i + 2, min(i + 8, len(c) + 1))):
            s = "".join(c[i:j])
            if (len(s) % 2 and s[0] in twins and s[-1] in twins and (s[0] == s[-1]) == like
                    and (s[len(s) // 2] == ALIF) == alif):
                out.append(c[i:j]); last = n
                break
    return out

def judge(ref):
    common = {w for w, _ in Counter(w for c in ref for w in c).most_common(80)}
    form = lambda w: w if w in common else ("ال~" if re.match("[وفب\u06a9]*ال", w) else "~") + w[-1]
    pairs = [(form(a), form(b)) for c in ref for a, b in zip(c, c[1:])]
    both, left, right = Counter(pairs), Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    def bond(x, y):
        x, y = form(x), form(y)
        return math.log((both[x, y] + .5) / (left[x] * right[y] / len(pairs) + .5))
    return bond

def pvalue(ps, bond, rng):
    total = lambda q: sum(bond(a[-1], b[0]) for a, b in zip(q, q[1:]))
    seen, hits = total(ps), 0
    for _ in range(1999):
        q = [p for k in range(0, len(ps), 6) for p in rng.sample(ps[k:k+6], len(ps[k:k+6]))]
        hits += total(q) >= seen - 1e-9
    return (hits + 1) / 2000

def run(target, ref):
    rng, cut = random.Random(5), len(ref) * 4 // 5
    bond, real = judge(ref[:cut]), [w for c in ref[cut:] for w in c]
    sets = {"target": select(target), "light twins": select(target, LIGHT),
            "unlike twins": select(target, like=False), "wrong centre": select(target, alif=False)}
    ps, control = sets["target"], []
    if len(ps) < 30 or sum(map(len, ps)) > len(real): return "STOP: too little text"
    for x in ps:
        control.append(real[:len(x)]); del real[:len(x)]
    p = {k: pvalue(v, bond, rng) for k, v in [("real prose", control), *sets.items()]}
    print(p)
    if p["real prose"] > .01: return "STOP: judge cannot recognise real prose"
    if p["target"] > .01: return "STOP: pieces do not connect"
    if min(p[k] for k in list(sets)[1:]) <= .05: return "STOP: near-misses do as well"
    sheet = [("shuffled", rng.sample(ps, len(ps))), ("real prose", control), *sets.items()]
    rng.shuffle(sheet)
    open("key.txt", "w").write("\n".join(k for k, _ in sheet))
    open("sheet.txt", "w", encoding="utf-8").write(
        "\n\n".join(" | ".join(" ".join(x) for x in v[:30]) for _, v in sheet))
    return "READ sheet.txt blind"

TOY = """قال الراوي دخلت البلد ليلا. والناس نيام. مشيت بنور القلب وحدي. وسكن الليل.
سألت ربي فنلت الشرف عنده. وطلع الصبح. صبرت طويلا وذقت العفو أخيرا."""
assert sum(select(cola(TOY)), []) == "دخلت البلد بنور القلب فنلت الشرف وذقت العفو".split()
print("selector control passed")
if __name__=='__main__' and len(sys.argv) == 3:
    print(run(*(cola(open(f, encoding="utf-8").read()) for f in sys.argv[1:])))
