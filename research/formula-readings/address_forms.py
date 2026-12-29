"""Arabic agreement proposal from Claude Code, evaluation design in address-plan.md.
Only the preliminary classifier and form learner are used. The proposal's
unscored alignment and direction routine is preserved separately below.
"""
import unicodedata as U
from collections import Counter
from difflib import SequenceMatcher
from math import comb

TR = {0x64A: "ی", 0x649: "ی", 0x643: "ک", 0x629: "ه", 0x6D5: "ه", 0x6C1: "ه"}
def fold(w):
    w = "".join(c for c in U.normalize("NFKD", w) if U.category(c) in ("Lo", "Nd"))
    return w.translate(TR)
prep = lambda entry: [[x for x in map(fold, p) if x] for p in entry]  # paragraphs = word lists
S = lambda s: {fold(w) for w in s.split()}
CALL, SAY, PRAY = S("یا ای ایها ایتها"), S("قل قولی قولوا"), S("اللهم سبحانک")
GOD = S("الهی الله اله الهنا رب ربی ربنا مالک مولی مقصودی محبوبی سیدی")
FEM = S("امتی امة ورقتی ورقة کنیز بنت بنتی ابنة ابنتی")
MASC = S("عبدی عبد بنده غلام ابن")
MANY = S("قوم ملأ ملاء اهل معشر ناس ذین ملوک علماء عباد عبادی احباء احبائی اولیائی حزب دوستان")
KIN, PERSIAN = S("ابن ابنة بنت"), S("را از که است شد در")

def scopes(paras):  # A = to addressee, G = to God, C = to others, X = abstain; addressee M/F/P
    tagged, feat, cur = [], None, "X"
    for p in paras:
        cur = "A" if cur == "A" else "X"
        for i, w in enumerate(p):
            prev = p[i - 1] if i else ""
            if w in PRAY or (w == "الهی" and (prev in SAY or p[i + 1:i + 2] == [w])):
                cur = "G"
            elif w in CALL and prev not in CALL:
                j = next((k for k in range(i, len(p)) if p[k] not in CALL), i)
                run, head = p[i:j], p[j]
                core = head[2:] if head.startswith("ال") and len(head) > 4 else head
                f = ("F" if "ایتها" in run or core in FEM else
                     "P" if core in MANY or ("ایها" in run and core.endswith("ون")) else
                     "M" if "ایها" in run or core in MASC else None)
                if {head, core} & GOD:
                    cur = "G"
                elif prev in SAY or (feat and f and f != feat):
                    cur = "C"
                else:
                    feat, cur = feat or f, "A" if f else "X"
            tagged.append((w, cur))
    return [w for w, _ in tagged], [s for _, s in tagged], feat

def learn(train):  # form -> (masculine form, M/F/P, scope where it must agree)
    n, forms = {(s, f): Counter() for s in "AGCX" for f in "MFP"}, {}
    for entry in train:
        words, lab, f = scopes(entry)
        for w, s in zip(words, lab) if f else ():
            n[s, f][w] += 1
    for dom, f, ends in ("A", "F", ["ی", "ین"]), ("A", "P", ["وا", "م", "ون"]), ("G", "F", ["ه"]):
        m, t = n[dom, "M"], n[dom, f]
        ratio = 8 * (sum(t.values()) + 1) / (sum(m.values()) + 1)
        for w in [w for w in m if m[w] > 2 and w not in SAY and (dom == "A" or w.endswith("ا"))]:
            for x in [(w if dom == "A" else w[:-1]) + e for e in ends]:
                if t[x] > 2 and t[x] >= ratio * (m[x] + .5) and x not in FEM | MANY:
                    forms.setdefault(w, (w, "M", dom))
                    forms.setdefault(x, (w, f, dom))
    forms.update({"عبدک": ("عبدک", "M", "G"), "امتک": ("عبدک", "F", "G")})
    return forms

def agreement_test(A, B, forms, r0):
    """Predict B from A plus B's vocative. A and B are prepped; None means no result."""
    (a, la, fa), (b, lb, fb) = scopes(A), scopes(B)
    back, out = {v[:2]: x for x, v in forms.items()}, Counter()
    lem = lambda ws: [forms[w][0] if w in forms else w for w in ws]  # alignment ignores M/F/P
    blocks = SequenceMatcher(None, lem(a), lem(b), False).get_matching_blocks()
    pairs = [(m.a + k, m.b + k) for m in blocks if m.size > 4 for k in range(m.size)]
    if not fa or not fb or fa == fb or len(pairs) < 40:
        return None
    def site(i):
        return (a[i] in forms and la[i] != "X" and a[max(0, i - 1)] not in KIN
                and not PERSIAN & set(a[max(0, i - 4):i + 5])
                and all((forms[a[i]][0], f) in back for f in (fa, fb)))
    for i, j in pairs:
        if site(i) and la[i] == lb[j]:
            (_, x, dom), y = forms[a[i]], forms[b[j]][1]
            if la[i] != dom:
                out["held" if x == y else "leak"] += 1
            else:
                out["changed" if (x, y) == (fa, fb) else "B_keeps_A" if x == y == fa
                    else "A_keeps_B" if x == y == fb else "odd"] += 1
    n = sum(out[k] for k in ("changed", "B_keeps_A", "A_keeps_B", "odd"))
    tail = lambda r, q: sum(comb(n, k) * q**k * (1 - q)**(n - k) for k in range(r, n + 1))
    pa, pb = tail(out["A_keeps_B"], r0[fa]), tail(out["B_keeps_A"], r0[fb])
    guess = [back[forms[w][0], fb] if site(i) and la[i] == forms[w][2] else w
             for i, w in enumerate(a)]
    (i0, j0), (i1, j1) = pairs[0], pairs[-1]
    return dict(out, earlier="A" if pb < .01 <= pa else "B" if pa < .01 <= pb else "?",
                predicted=" ".join(guess[i0:i1 + 1]), actual=" ".join(b[j0:j1 + 1]))
