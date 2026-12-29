"""Find names written in code with قبل (before) or بعد (after), decode them, and look for the plain name in the same text.

python3 code.py COLLECTION dev|test
"""
import bisect, collections, csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "recipient-names"))
import common as K

NAMES = (set(K.TABLE.values()) | set("قلي مير سيد ولي بابا نظر شاه عطا عطار منشي".split())) - set("نبيل ورقه ثمره طوبي احد عظيم اقبال امين".split())
NAMES -= {n for n in NAMES if len(n) < 3}
NABIL = "نبيل"
LETTER = {}
for spellings, letter in (("الف ا", "ا"), ("با باء ب", "ب"), ("تا تاء ت", "ت"), ("ثا ثاء ث", "ث"), ("جيم ج", "ج"), ("حا حاء ح", "ح"), ("خا خاء خ", "خ"),
                          ("دال د", "د"), ("ذال ذ", "ذ"), ("را راء ر", "ر"), ("زا زاء زاي ز", "ز"), ("سين س", "س"), ("شين ش", "ش"), ("صاد ص", "ص"),
                          ("ضاد ض", "ض"), ("طا طاء ط", "ط"), ("ظا ظاء ظ", "ظ"), ("عين ع", "ع"), ("غين غ", "غ"), ("فا فاء ف", "ف"), ("قاف ق", "ق"),
                          ("كاف ك", "ك"), ("لام ل", "ل"), ("ميم م", "م"), ("نون ن", "ن"), ("ها هاء ه", "ه"), ("واو", "و"), ("يا ياء ي", "ي")):
    for s in spellings.split():
        LETTER[s] = letter
        if len(s) > 1:
            LETTER["ال" + s] = letter
TITLES = set("جناب اقا ميرزا ملا حاجي حاج شيخ استاد كربلايي كربلائي مشهدي سيد اسم عبد ابن مرحوم خان".split())
PLACES = set("ارض اهل في مدينه مدينة ديار بلد بلاد".split())
WORDS = set("را يا با تا ها ا".split())  # also ordinary words of Persian or Arabic


def tokens(raw):
    """Words, with two names written as one word taken apart."""
    out = []
    for w in K.normalize(raw.decode("utf-8-sig")).split():
        if w not in NAMES and w not in LETTER:
            for k in range(3, len(w) - 2):
                if w[:k] in NAMES and w[k:] in NAMES:
                    out += [w[:k], w[k:]]
                    break
            else:
                out.append(w)
        else:
            out.append(w)
    return out


def part(w, after=False):
    """A name, نبيل or a letter, without prefixed particles and the final alif of the accusative."""
    if w in LETTER:
        return None if after and w in WORDS else ("letters", LETTER[w])
    for p in ("", "ب", "ل", "بال", "لل", "ال", "و", "وال"):
        if w.startswith(p):
            x = w[len(p):]
            for y in (x, x[:-1] if x.endswith("ا") else x):
                if y == NABIL or y in NAMES:
                    return ("name", y)
                if p and len(y) > 2 and y in LETTER:
                    return ("letters", LETTER[y])
    return None


def codes(w):
    """Every coded name as (position, first part, second part), in the order in which the name is to be read."""
    done = 0
    for i in range(1, len(w) - 1):
        if w[i] not in ("قبل", "بعد") or i <= done or (i > 1 and w[i - 2] in PLACES):
            continue
        after = w[i] == "بعد"
        a, b = part(w[i - 1], after), part(w[i + 1], after)
        if not a or not b or (w[i + 1] == "را" and a[0] == "name"):
            continue
        if b[0] == "letters":  # «حاء و سين», «ها قبل دال قبل يا»
            j = i + 2
            while j + 1 < len(w) and w[j] in ("و", "قبل") and not after and (c := part(w[j + 1])) and c[0] == "letters":
                b = ("letters", b[1] + c[1]); j += 2
            done = j - 1
        if a[0] == "letters":
            j = i - 2
            while j > 0 and w[j] == "و" and (c := part(w[j - 1])) and c[0] == "letters":
                a = ("letters", c[1] + a[1]); j -= 2
        if after:
            a, b = b, a
        yield i, a, b


def bare(s):
    return s[:1] + s[1:].replace("ا", "")


def fits(name, letters):
    """The name begins with these letters. An alif inside the name may be left out."""
    return bare(name).startswith(bare(letters))


def kind(a, b):
    values = (a[1], b[1])
    if values in (("علي", NABIL), ("علي", "محمد")):
        return None  # the Báb
    if a[0] == b[0] == "letters":
        return None if values in (("ب", "ه"), ("ه", "ب")) else "letters"  # Bahá
    if "letters" in (a[0], b[0]):
        return "initial"
    return "nabil" if NABIL in values else "plain"


def found(text, a, b, k):
    """Is the decoded name in the text in plain writing?"""
    if k == "letters":
        s = a[1] + b[1]
        return any(fits(n, s) for n in text["single"])
    want = []
    for t, v in (a, b):
        v = "محمد" if v == NABIL else v
        want.append((lambda n, v=v: n == v) if t == "name" else (lambda n, v=v: fits(n, v)))
    return any(want[0](x) and want[1](y) for x, y in text["pairs" if k == "plain" else "full"])


def load(folder):
    out = []
    for pin, row, raw in K.inventory.records(Path(folder)):
        if not pin.startswith("BH"):
            continue
        w = tokens(raw)
        pairs = {(x, y) for x, y in zip(w, w[1:]) if x in NAMES and y in NAMES}
        full = pairs | {(a[1], b[1]) for _, a, b in codes(w) if a[0] == b[0] == "name" and NABIL not in (a[1], b[1])}
        single = {y for x, y in zip(w, w[1:]) if x in TITLES and y in NAMES} | {n for p in pairs for n in p}
        seen = {}
        for i, a, b in codes(w):
            if (k := kind(a, b)) and (a, b) not in seen:
                seen[a, b] = (k, " ".join(w[max(0, i - 3):i + 5]))
        out.append(dict(pin=pin, recipient=row["Recipient"], words=len(w), pairs=pairs, full=full, single=single, codes=seen))
    return out


def poisson_binomial(ps, hits):
    d = [1.0]
    for p in ps:
        d = [(d[i] if i < len(d) else 0) * (1 - p) + (d[i - 1] * p if i else 0) for i in range(len(d) + 1)]
    return min(1.0, sum(d[hits:]))


def controls(texts, field, size=200):
    """For each text the 200 others with the most similar number of plain names, and then length."""
    ranked = sorted(texts, key=lambda t: (len(t[field]), t["words"], t["pin"]))
    place = {t["pin"]: i for i, t in enumerate(ranked)}
    def near(t, code):
        i, n, out = place[t["pin"]], 1, []
        while len(out) < size and n < len(ranked):
            for j in (i - n, i + n):
                if 0 <= j < len(ranked) and code not in ranked[j]["codes"]:
                    out.append(ranked[j])
            n += 1
        return out[:size]
    return near


def swap(a, b):
    return b, a


def main(folder, half):
    texts = load(folder)
    near = {f: controls(texts, f) for f in ("pairs", "full", "single")}
    common = collections.Counter(p for t in texts for p in t["pairs"])
    rows = []
    for t in texts:
        if int(t["pin"][-1]) % 2 != (half == "test"):
            continue
        for (a, b), (k, context) in t["codes"].items():
            if k == "plain" and min(common[a[1], b[1]], common[b[1], a[1]]) < 5:
                continue  # only names used in both orders can test the order
            field = {"letters": "single", "plain": "pairs"}.get(k, "full")
            c = near[field](t, (a, b))
            r = dict(pin=t["pin"], kind=k, first=a[1], second=b[1], context=context, names_in_text=len(t[field]),
                     found=int(found(t, a, b, k)), chance=sum(found(x, a, b, k) for x in c) / len(c))
            if k == "plain":
                r["reversed_found"] = int(found(t, b, a, k)); r["reversed_chance"] = sum(found(x, b, a, k) for x in c) / len(c)
            rows.append(r)
    out = {"half": half, "texts": len({r["pin"] for r in rows})}
    for k in ("nabil", "initial", "letters", "plain"):
        x = [r for r in rows if r["kind"] == k]
        out[k] = dict(codes=len(x), with_any_plain_name=sum(r["names_in_text"] > 0 for r in x), found=sum(r["found"] for r in x),
                      expected=round(sum(r["chance"] for r in x), 2), p=poisson_binomial([r["chance"] for r in x], sum(r["found"] for r in x)))
        groups = collections.defaultdict(list)
        for r in x:
            groups[r["first"], r["second"]].append(r)
        ps = []
        for g in groups.values():  # one vote for each coded form
            q = 1.0
            for r in g:
                q *= 1 - r["chance"]
            ps.append(1 - q)
        hits = sum(any(r["found"] for r in g) for g in groups.values())
        out[k]["one_vote_per_form"] = dict(forms=len(groups), found=hits, expected=round(sum(ps), 2), p=poisson_binomial(ps, hits))
        if k == "plain":
            out[k]["reversed"] = dict(found=sum(r["reversed_found"] for r in x), expected=round(sum(r["reversed_chance"] for r in x), 2),
                                      p=poisson_binomial([r["reversed_chance"] for r in x], sum(r["reversed_found"] for r in x)))
            # The test of order: among texts with just one of the two orders, how often is it the coded one?
            d = [r for r in x if r["found"] != r["reversed_found"]]
            odds = []
            for r in d:
                f, g = r["chance"] * (1 - r["reversed_chance"]), r["reversed_chance"] * (1 - r["chance"])
                odds.append(f / (f + g) if f + g else .5)
            n = sum(r["found"] for r in d)
            out[k]["order"] = dict(texts_with_one_order=len(d), coded_order=n, expected=round(sum(odds), 2), p=poisson_binomial(odds, n))
    ps = sorted((out[k]["order"]["p"] if k == "plain" else out[k]["p"], k) for k in ("nabil", "initial", "letters", "plain"))
    last = 0
    for i, (p, k) in enumerate(ps):
        last = max(last, min(1, p * (4 - i)))
        out[k]["adjusted_p"] = last
    (HERE / f"{half}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(HERE / f"{half}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["pin", "kind", "first", "second", "context", "names_in_text", "found", "chance", "reversed_found", "reversed_chance"], lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
