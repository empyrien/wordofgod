"""Can a pair be identified in an ordered library without input words or target sums?
Count every pair. Dictionary by shape avoids a full quadratic loop.
"""

import sys
from collections import defaultdict, Counter
from circle_text import quran, joined
from number_lookup import windows, write
from positions import val
from paired import C1, C2
from two_totals import filtered


def extract(q):
    out = {n: defaultdict(list) for n in range(16, 23)}
    for x, s, loc in windows(q):
        n = len(joined(s))
        if n in out:
            out[n][s].append(loc)
    return out


def properties(t):
    w = t.split()
    u = joined(t)
    size = len(w)
    widths = tuple(map(len, w))
    four = size == 4
    z = {}
    z["all"] = True
    if four:
        z["four"] = True
    if size >= 3:
        z["third"] = w[2]
        if four:
            z["primary"] = w[2]
            if len(w[2]) == 4:
                z["primary_four_letters"] = w[2]
            if widths[0] + widths[1] == 9:
                z["middle_start"] = w[2]
                if len(w[2]) == 4:
                    z["middle_start_four_letters"] = w[2]
                    if w[3].startswith("ال"):
                        z["and_article"] = w[2]
        if len(w[0] + w[1]) == 9:
            z["middle_start_any_words"] = w[2]
    if size >= 2:
        z["penultimate"] = w[-2]
    if len(u) == 19:
        z["middle_character"] = u[9]
        z["middle_block"] = u[9:15]
        if four:
            z["four_and_center"] = u[9]
            if size >= 3:
                z["primary_and_center"] = (w[2], u[9])
            if widths[0] + widths[1] == 9:
                z["widths_only"] = widths[2:]
                z["widths_and_third"] = (widths[2:], w[2])
    return z


def runbank(bank, expanded, proof=None):
    groups = defaultdict(lambda: defaultdict(list))
    for t in bank:
        for k, key in properties(t).items():
            groups[k][key].append(t)
    response = {}
    # Repeated word requirement alone admits either direction and every self-pair.
    for k, by in sorted(groups.items()):
        if not expanded and k not in ("primary", "four", "all"):
            continue
        verbal = 0
        same = 0
        accepted = 0
        focal = False
        examples = []
        for label, words in by.items():
            same += len(words)
            verbal += len(words) * (len(words) - 1)
            if len(words) < 2:
                continue
            by_total = defaultdict(list)
            for t in words:
                by_total[val(joined(t))].append(t)
            known = C1 in words and C2 in words if k != "all" else (C1 in bank and C2 in bank)
            if known:
                focal = True
            for a in words:
                w = a.split()
                if len(w) < 2:
                    continue
                goal = val(joined(a)) + 2 * val(w[0] + w[1])
                if goal not in by_total:
                    continue
                for b in by_total[goal]:
                    assert b != a
                    accepted += 1
                    if len(examples) < 10 and k in (
                        "primary",
                        "third",
                        "primary_and_center",
                        "middle_start",
                        "penultimate",
                    ):
                        examples.append([bank[a][0], bank[b][0]])
                    if k == "primary" and proof:
                        print(a, "|", b, bank[a][0], bank[b][0], file=proof)
        response[k] = dict(trivial=same, verbal=verbal, balanced=accepted, focal=focal)
        if examples:
            response[k]["first_locations"] = examples
    return response


def alternate(bank):
    groups = defaultdict(list)
    for t in bank:
        u = t.split()
        if len(u) == 4:
            groups[u[2]].append(t)
    counts = Counter()
    for g in groups.values():
        by = Counter(val(joined(s)) for s in g)
        for t in g:
            x = val(joined(t))
            for i in [1, 2, 3]:
                p = val("".join(t.split()[:i]))
                for m in [-3, -2, -1, 1, 2, 3]:
                    counts[str(i) + "_" + str(m)] += by[x + p * m]
    return counts


def count(q, proof, spelling):
    pool = extract(q)
    ans = {}
    for cut in [False, True]:
        by = {}
        for scope in ["end", "all"]:
            outcome = {}
            for n, allrows in pool.items():
                base = {
                    s: [r for r in places if cut or not r[3]]
                    for s, places in allrows.items()
                    if cut or any(not r[3] for r in places)
                }
                d = filtered(q, base, scope)
                if proof:
                    print(spelling, cut, scope, n, file=proof)
                stats = runbank(d, n == 19, proof)
                if n == 19:
                    stats["alternates"] = alternate(d)
                    assert stats["alternates"]["2_2"] == stats["primary"]["balanced"]
                    assert stats["primary"]["focal"]
                outcome[n] = stats
            by[scope] = outcome
        ans["flex" if cut else "literal"] = by
    return ans


if __name__ == "__main__":
    proof = open(sys.argv[4], "w", encoding="utf8") if len(sys.argv) > 4 else None
    out = {
        tag: count(quran(source, tag), proof, tag)
        for source, tag in zip(sys.argv[1:3], ["simple", "uthmani"])
    }
    write(out, sys.argv[3])
    if proof:
        proof.close()
