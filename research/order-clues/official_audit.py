"""Require a locally shared passage before interpreting BRL/PI differences.
Keep unconfirmed alignments in the provisional output. Distinguish a heading,
a visible preamble, a different editorial span and an altered word.
"""

from collections import Counter, defaultdict
from difflib import SequenceMatcher
import sys
import numpy as np
from official_openings import parse, partial, opening, spell, doubles, after, MARK, choose, write
from measure_random import SEED, TRIALS

CITIES = {
    "ط": ("طهران", "تهران", "الطاء"),
    "ش": ("شيراز", "الشين"),
    "ق": ("قزوين", "قم", "القاف"),
    "ص": ("اصفهان", "الصاد"),
}


def city_test(candidates):
    # The unit is a document. Codes after ارض are not the same as city names.
    labels = [a for a, _, _ in candidates]
    evidence = []
    hits = []
    stats = {}
    keys = ["ط", "ش", "ق", "ص"]
    for h, (x, w, id_) in enumerate(candidates):
        loc = {}
        for title, v in CITIES.items():
            for q in v:
                for j, t in enumerate(w):
                    before = w[j - 1] if j else ""
                    if t == q or t in ("و" + q, "ب" + q, "وب" + q, "ال" + q):
                        if q.startswith("ال") and before not in (
                            "ارض",
                            "بارض",
                            "وارض",
                            "وبارض",
                            "الارض",
                        ):
                            continue
                        loc.setdefault(q, []).append(j + 1)
        if any(t in ("ام", "وام", "بام") and u == "القري" for t, u in zip(w, w[1:])):
            loc["ام القري"] = [0]
        evidence.append(dict(id=id_, mark=x, terms=loc))
        hits.append(loc)
    for group in ("place", "place_or_letter"):
        mat = np.array(
            [
                [
                    int(
                        any(
                            t in m and (group != "place" or not t.startswith("ال"))
                            for t in CITIES.get(label, ())
                        )
                    )
                    for label in keys + ["_"]
                ]
                for m in hits
            ],
            dtype="int8",
        )
        lab = np.array([keys.index(a) if a in keys else len(keys) for a in labels])
        assert len(mat) == len(lab)
        obs = int(mat[np.arange(len(lab)), lab].sum())
        rng = np.random.default_rng(SEED)
        ci = Counter()
        for i in range(0, TRIALS, 5000):
            perm = rng.permuted(np.broadcast_to(lab, (min(TRIALS - i, 5000), len(lab))), axis=1)
            ci.update(map(int, mat[np.arange(len(lab)), perm].sum(axis=1)))
        stats[group] = dict(
            observed=obs,
            eligible=sum(int(a.any()) for a in mat),
            hist=ci,
            upper=(1 + sum(n for u, n in ci.items() if u >= obs)) / (1 + TRIALS),
        )
    return dict(
        labels=Counter(labels), mentions=[z for z in evidence if z["terms"]], checks=stats
    )


def first(w):
    return next((i for i in range(min(80, len(w) - 1)) if w[i : i + 2] == MARK), None)


def make_index(data):
    # Search any location in the PI record. Query 9-word spans, spaced
    # at intervals, including the tail. The same text may turn up in >1 work.
    q = defaultdict(list)
    for e, (_, v) in enumerate(data):
        w = sum(v, ())
        for j in range(0, len(w) - 8, 9):
            q[w[j : j + 9]].append(e)
    return q


def possible(data, books):
    index = make_index(data)
    found = defaultdict(Counter)
    for k, v in books.items():
        if len(v) < 9:
            continue
        seen = set()
        for n in range(len(v) - 8):
            s = v[n : n + 9]
            if s in index and s not in seen:
                seen.add(s)
                for e in set(index[s]):
                    found[e][k] += 1
    return found


def locate(x, y):
    # The four words must start at the same point after the preamble.
    # Compare the four words and the next five letters. Record the first change.
    a, b = spell(x[:4]), spell(y[:4])
    i, j = spell(x[4:])[:5], spell(y[4:])[:5]
    return dict(
        four_agree=a == b,
        tail5=i == j,
        delta=len(a) - len(b),
        split=x[:4] != y[:4],
        window=[a[-5:] + "/" + i, b[-5:] + "/" + j],
    )


def work_choice(ids, w, index, texts, hints, books):
    old, way = choose(w, ids, index, texts)
    ranked = hints.most_common(2)
    if way == "id":
        return old, "catalogue", old, hints[old]
    if ranked and ranked[0][1] >= 3 and (len(ranked) == 1 or ranked[0][1] > ranked[1][1]):
        return ranked[0][0], "body", old, ranked[0][1]
    # Exception for very short texts. Require literal identity through the
    # entire shorter document excluding not more than one prefatory line.
    if old and len(w) >= 9 and w == books[old]:
        return old, "verbatim", old, hints[old]
    return None, "unresolved", old, hints[old]


def compare(folder, src):
    data = list(parse(src))
    books, index, texts = partial(folder)
    cand = possible(data, books)
    info = Counter()
    changed = []
    diffs = []
    repeat = []
    moves = []
    legend = []
    margins = []
    unmatched = []
    index2 = defaultdict(list)
    stats = defaultdict(Counter)
    answers = defaultdict(list)
    for e, (ids, b) in enumerate(data):
        w = sum(b, ())
        k, how, old, hits = work_choice(ids, w, index, texts, cand[e], books)
        p = books.get(k, ())
        base = dict(anchor=ids[0], k=k, how=how, windows=hits)
        info[how] += 1
        if k:
            index2[k].append(ids[0])
        else:
            unmatched.append(dict(base, prior=old))
        if k != old:
            changed.append(dict(base, earlier=old))
        # Do not count a difference in run length unless nearby context aligns.
        if doubles(w) or doubles(p) or doubles(books.get(old, ())):
            items = []
            for g, v, o in (("brl", w, p), ("pi", p, w)):
                for t, n, s in doubles(v):
                    i = s - 1
                    left = v[max(i - 4, 0) : i]
                    right = v[i + n : i + n + 4]
                    spans = [
                        (j + 1, q)
                        for j in range(len(left), len(o))
                        if o[j - len(left) : j] == left
                        for q in range(0, 6)
                        if o[j + q : j + q + len(right)] == right
                    ]
                    items.append(
                        dict(
                            side=g,
                            at=s,
                            term=t,
                            count=n,
                            parallel=spans,
                            text=v[max(0, i - 4) : i + n + 4],
                        )
                    )
            repeat.append(dict(base, runs=items, provisional=old))
        if len(w[0]) == 1:
            legend.append((w[0], w[1:], ids[0]))
            info["isolated_in_own_paragraph"] += int(len(b[0]) == 1)
            info["with_PI"] += bool(k)
            info["same_single_lead"] += int(bool(k) and w[0] == p[0])
        a = first(w)
        d = first(p)
        if a is None and d is None:
            continue
        if a is not None:
            full = w[a:]
            start_in_p = [n for n, z in enumerate(b) if sum(map(len, b[:n])) == a]
            start = bool(start_in_p)
            info["occurs"] += 1
            info["after_heading"] += int(a > 0 and start)
            score = after(full[4:])
            sz = len(spell(full[:4]))
            for kind in ["any"] + (["two"] if opening(full) else []):
                if not score:
                    continue
                c = stats[kind]
                c["works"] += 1
                c[str(sz)] += 1
                if score["one"] or score["initial"]:
                    c["candidate"] += 1
                    c["complement"] += int(sz + score["chars"] == 19)
                    answers[kind].append(dict(base, size=sz, after=score, first=full[:7]))
            if a and len(w[a - 1]) == 1:
                margins.append(dict(base, prior=w[a - 1], opening=full[:5]))
            if not start or a:
                moves.append(dict(base, skip=a, paragraph=start, preceding=w[max(0, a - 2) : a]))
        if not p or d is None or a is None:
            info["unpaired"] += 1
            diffs.append(dict(base, brl_offset=a, pi_offset=d))
            continue
        x, y = w[a:], p[d:]
        stats["comparison"]["pairs"] += 1
        judge = locate(x, y)
        match = SequenceMatcher(None, x[:50], y[:50], autojunk=False)
        longest = max(t.size for t in match.get_matching_blocks())
        stats["comparison"]["shared_eight"] += int(longest >= 8)
        for metric in ["four_agree", "tail5", "split"]:
            stats["comparison"][metric] += int(judge[metric])
        if not judge["four_agree"] or not judge["tail5"] or judge["split"] or longest < 8:
            diffs.append(dict(base, brl=x[:7], pi=y[:7], agreement=judge, longest=longest))
    info["distinct"] = len(index2)
    print(dict(info), dict(stats.get("comparison", {})), len(diffs))
    return dict(
        counts=info,
        lengths=stats,
        adjudication=changed,
        not_matched=unmatched,
        overlaps={k: v for k, v in index2.items() if len(v) > 1},
        preambles=moves,
        prior=margins,
        initials=answers,
        comparison=diffs,
        twice=repeat,
        cities=city_test(legend),
    )


if __name__ == "__main__":
    write(compare(*sys.argv[1:3]), sys.argv[3])
