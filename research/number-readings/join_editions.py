"""Compare unchanged number sequences from three selected cases across editions."""
from bisect import bisect_right
from collections import Counter
from html import unescape
from itertools import accumulate
from pathlib import Path
import re
import sys
from after import HERE, load, save, readzip, h, inv, ab, phrase, string, listnums
from first_cards import destinations
from prepare import forms

PAGES = {
    "ar1": ("fad", "https://oceanoflights.org/bahaullah-st-115-ar/", "أن يا ذبيح",
            "93682be405dc3692cf91a09fb33d1ea5bb41beae30b65262e341b1d22553c1aa"),
    "fa2": ("kimi", "https://oceanoflights.org/bahaullah-st-197-06-fa/", "و بعضی حجر را عالم اصغر",
            "2e86445d3548d509b6c5f02596a95716c5ed5111e26ff6c063dc405e1d828df3"),
}
CASES = ("133", "2325", "2917")


def alternate(root, code):
    name, url, start, digest = PAGES[code]
    page = (root / (name + ".html")).read_text(encoding="utf8")
    i = page.index(start)
    text = page[i:page.index("</div>", i)]
    tokens = forms(unescape(re.sub("<[^>]*>", " ", text)))
    if h(string(tokens)) != digest:
        raise ValueError(f"Text or markup at {url} has changed. Compare the editions manually.")
    return tokens


def first_difference(a, b):
    return next((i+1 for i, (v, w) in enumerate(zip(a, b)) if v != w),
                min(len(a),len(b))+1 if len(a) != len(b) else "")


def aligned(a, b, pos):
    """Locate the old word by its letters and eight flanking letters on both sides."""
    left, right = "".join(a), "".join(b)
    ends = list(accumulate(map(len,b)))
    start = sum(map(len,a[:pos-1]))
    end = start + len(a[pos-1])
    assert start >= 8 and end+8 <= len(left)
    tag = left[start-8:end+8]
    j = right.find(tag)
    if j < 0 or right.find(tag, j+1) != -1:
        return "", "unknown"
    begin = j+8
    stop = begin+end-start
    lo = 1+bisect_right(ends,begin)
    hi = 1+bisect_right(ends,stop-1)
    if lo != hi:
        return f"{lo}-{hi}", "split"
    return lo, "whole" if b[lo-1] == a[pos-1] else "within"


def source_letters(raw, cases):
    found = {}
    ids = {r["source"] for r in cases}
    for line in (raw/"forms.tsv").open(encoding="utf8"):
        if line.partition("\t")[0] in ids:
            pin, _, *words = line.rstrip().split("\t")
            found.setdefault(pin, []).extend(inv.normalize(w) for w in words)
    return {k:"".join(v) for k,v in found.items()}


def check(raw, root, out):
    pi = destinations(raw)
    alt = {code:alternate(root, code) for code in PAGES}
    summary, places, comp, chain, fractions, sensitivity = [], [], [], [], [], []
    for code in PAGES:
        a,b = [list(map(inv.normalize, t[code])) for t in (pi, alt)]
        i = first_difference(a,b)
        summary.append(dict(code=code, url=PAGES[code][1], sha256=PAGES[code][-1],
                            words_pi=len(a), words_alt=len(b), first_token_difference=i,
                            pi_at_i=string(a[i-1:i+1]), alt_at_i=string(b[i-1:i+1]),
                            first_unspaced_difference=first_difference("".join(a),"".join(b))))
    paths = {r["path"]:r for r in readzip(HERE/"first-lookup/paths.csv.gz")}
    seeds = {r["id"]:r for r in load(HERE/"first-sample/frozen.csv")}
    sites = readzip(HERE/"first-lookup/locations.csv.gz")
    origins = {r["site"]:r for r in sites}
    relevant = [r for r in sites if r["id"] in ("3","51") and r["arm"] == "actual"]
    texts = source_letters(raw, relevant)
    def letters(r):
        i = int(r["index"])-1
        return texts[r["source"]][i:i+32]
    def numbers(r):
        return listnums(seeds[r["id"]]["steps"])+listnums(r["steps"])
    for r in relevant:
        assert r["method"] == "letter"
        full = numbers(r)[:32]
        assert tuple(ab[c] for c in letters(r)[:len(full)]) == full
    for pid in CASES:
        path = paths[pid]
        route = origins[path["sites"]]
        code = route["code"]
        old, new = pi[code], alt[code]
        a,b = [list(map(inv.normalize, t)) for t in (old,new)]
        vals = numbers(route)
        pos = tuple(accumulate(vals))
        assert pos == listnums(seeds[route["id"]]["actual"]) + listnums(route["positions"])
        pool = [r for r in relevant if r["id"] == route["id"]]
        for n in range(4,17):
            same = [r for r in pool if numbers(r)[:n] == vals[:n]]
            chain.append(dict(path=pid, through=n, values=string(vals[:n]), source=letters(route)[:n],
                              starts=len(same), works=len({r["source"] for r in same}),
                              spellings=len({letters(r)[:n] for r in same}),
                              same_spelling=sum(letters(r)[:n]==letters(route)[:n] for r in same),
                              following_values=len({numbers(r)[n] for r in same if len(numbers(r))>n})))
        if pid == "2325":
            counts = Counter((letters(r)[:5], numbers(r)[5] if len(numbers(r)) > 5 else "")
                             for r in pool if numbers(r)[:5] == vals[:5])
            fractions = [dict(spelling=k[0], sixth=k[1], count=v) for k,v in counts.most_common()]
        if code == "fa2":
            assert letters(route)[4] == "ء" and vals[4]==1
            other = tuple(accumulate(vals[:4]+vals[5:]))
            for name, q in (("recorded",pos),("without_hamza_5",other)):
                sensitivity.append(dict(path=pid, case=name, positions=string(q[:10]), reading=phrase(old, q[:10])))
        for j,p in enumerate(pos[:28],1):
            q,kind = aligned(a,b,p)
            fits = p <= len(new)
            places.append(dict(path=pid, item=j, value=vals[j-1], position=p, old=old[p-1],
                               new=new[p-1] if fits else "", same=fits and a[p-1] == b[p-1],
                               context_at=q, match=kind))
        for n in (4,10,16,22,28):
            fits = len(pos)>=n and pos[n-1]<=len(new)
            comp.append(dict(path=pid, length=n, fits=fits,
                             equal=sum(a[p-1]==b[p-1] for p in pos[:n]) if fits else "",
                             first_change=next((p for p in pos[:n] if a[p-1]!=b[p-1]),"") if fits else ""))
    out.mkdir()
    for name, rows in (("editions",summary),("steps",places),("comparison",comp),("prefixes",chain),
                       ("sixth",fractions),("hamza",sensitivity)):
        save(out/(name+".csv"), rows)


if __name__=="__main__":
    check(*map(Path, sys.argv[1:]))
