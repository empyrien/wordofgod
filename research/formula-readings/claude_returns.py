"""Known-source control: after an interposition, does quotation resume at the exact next verse?"""
from bisect import bisect_right
from collections import Counter
from math import comb

K = 4                   # a quotation is K exact words found in only one verse
NOVEL = 8               # an interposition has at least this many words foreign to the verses cited
WINDOW = 500            # longest interposition, in words
MIN_FAMILIES = 20       # fewer voting families is too little evidence
ALPHA = 0.01            # primary cutoff, for each tail
MOTIVATING = "BB00041"  # it prompted the idea, so its family gets no vote
FOLD = str.maketrans("\u0622\u0623\u0625\u0671\u0649\u06cc\u06a9\u0629\u0624\u0626",
                     "\u0627\u0627\u0627\u0627\u064a\u064a\u0643\u0647\u0648\u064a",
                     "\u0621\u0640\u0670" + "".join(map(chr, range(0x64B, 0x656))))

def fold(word):
    """One spelling for both sides; wa- is dropped whether written joined or apart."""
    return word.translate(FOLD).lstrip("\u0648")

def interposed(nums, vocab, a, b):
    """Is the gap between quotations a and b mainly words foreign to every verse they span?"""
    gap = nums[a[3]:b[2]]
    if len(gap) < NOVEL:
        return False
    near = set().union(*(vocab[v] for v in range(min(a[0], b[0]), max(a[1], b[1]) + 1)))
    return sum(n not in near for n in gap) >= max(NOVEL, len(gap) / 2)

def quotations(nums, seed, vocab):
    """List [first verse, last verse, start, end]; uninterrupted reading stays one quotation."""
    runs = []
    for i, gram in enumerate(zip(*(nums[k:] for k in range(K)))):
        v = seed.get(gram)
        onward = v and runs and 0 <= v - runs[-1][1] <= 1  # same verse or the one after
        if onward and not interposed(nums, vocab, runs[-1], (v, v, i)):
            runs[-1][1], runs[-1][3] = v, i + K
        elif v:
            runs.append([v, v, i, i + K])
    return runs

def analyse(rows, quran):
    ids, vocab, text, seed, code, events, total = {"": 0}, {}, [], {}, {}, [], 0
    for (sura, verse), words in sorted(quran.items()):
        v = 1000 * sura + verse  # 2:255 is 2255; neighbours differ by 1 only inside a sura
        vocab[v] = {ids.setdefault(fold(x), len(ids)) for x in words}
        text += [(ids[fold(x)], v) for x in words if fold(x)]
    for i in range(len(text) - K + 1):
        gram, verses = zip(*text[i:i + K])
        v = verses[0] if verses[0] == verses[-1] else 0
        seed[gram] = v if seed.get(gram, v) == v else 0  # 0 marks an ambiguous phrase
    seed = {gram: v for gram, v in seed.items() if v}
    citable = set(seed.values())
    for pin, family, _lang, stops, w in rows:
        code.update((x, ids.get(fold(x), -1)) for x in set(w) if x not in code)
        pos = [p for p, x in enumerate(w) if code[x]]
        nums, live = [code[w[p]] for p in pos], []
        for b in quotations(nums, seed, vocab):
            recent, live, total = [a for a in live if b[2] - a[3] <= WINDOW], [b], total + 1
            for a in recent:  # the first related quotation settles a
                move = ("next" if b[0] == a[1] + 1 else "previous" if b[1] == a[0] - 1 else
                        "skip" if b[0] == a[1] + 2 and a[1] + 1 in citable else None)
                if move is None:
                    live.append(a)
                elif interposed(nums, vocab, a, b):
                    start, stop = pos[a[3] - 1] + 1, pos[b[2]]  # 0-based word offsets into w
                    events.append({
                        "pin": pin, "family": family, "move": move, "cited": a[:2], "returned": b[:2],
                        "boundary": b[1] if move == "previous" else a[1], "gap": (start, stop),
                        "paragraphs": [bisect_right(stops, p) + 1 for p in (start - 1, stop)]})
    barred = {row[1] for row in rows if row[0].startswith(MOTIVATING)}
    cell, owner, net = Counter(), {}, Counter()
    for e in events:
        cell[e["family"], e["boundary"]] += 1 if e["move"] == "next" else -1
    for (family, boundary), score in sorted(cell.items()):  # each boundary counts in one family
        if score and family not in barred and owner.setdefault(boundary, family) == family:
            net[family] += 1 if score > 0 else -1
    plus, n = sum(s > 0 for s in net.values()), sum(s != 0 for s in net.values())
    p_next = sum(comb(n, k) for k in range(plus, n + 1)) / 2 ** n  # exact fair-sign null
    p_against = sum(comb(n, k) for k in range(plus + 1)) / 2 ** n
    verdict = ("TOO_LITTLE_EVIDENCE" if n < MIN_FAMILIES else "CONTROL_PASS" if p_next <= ALPHA else
               "STRICT_NEGATIVE" if p_against <= ALPHA else "FAIL")
    return {"verdict": verdict, "families_next": plus, "families_against": n - plus,
            "p_next": p_next, "p_against": p_against, "votes": dict(net), "boundary_owner": owner,
            "quotations": total, "positions": events, "new_ordered_language": "NOT_TESTED"}

def selftest():
    suras, few = range(1, 31), "TOO_LITTLE_EVIDENCE"  # source has hamzas, works do not
    src = {(s, v): [f"\u0623{s}.{v}.{k}" for k in range(6)] for s in suras for v in range(1, 7)}
    def plant(step, gap=12):  # cite verse 3, interpose, cite verse 3 + step
        return [(f"BB{s}", f"F{s}", "ar", [6, 6 + gap, 12 + gap], [x.replace("\u0623", "\u0627")
                 for x in src[s, 3] + ["x"] * gap + src[s, 3 + step(s)]]) for s in suras]
    good = plant(lambda s: 1)
    cases = [(good, "CONTROL_PASS"), (plant(lambda s: -1), "STRICT_NEGATIVE"),
             (plant(lambda s: 2), "STRICT_NEGATIVE"), (plant(lambda s: 1 if s % 2 else -1), "FAIL"),
             (plant(lambda s: 1, 0), few), ([(p, "one", *r) for p, _, *r in good], few),
             ([(p, f, *good[0][2:]) for p, f, *_ in good], few)]  # unbroken, editions, copies
    return all(analyse(texts, src)["verdict"] == want for texts, want in cases)

def run(rows, quran):
    return analyse(rows, quran) if selftest() else {"verdict": "INVALID_SELFTEST"}
