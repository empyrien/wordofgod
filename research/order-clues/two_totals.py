"""Two-stage sums on whole-word Qur'an banks. All string choices count, in either order."""

from collections import Counter, defaultdict
import re, sys
from circle_text import quran, joined
from positions import val
from number_lookup import windows, table, write
from stage import normalize
from paired import C1, C2, COMP


def prefix(s, n=2):
    return val("".join(s.split()[:n])) if len(s.split()) >= n else -1


P = prefix(COMP)
T = val(joined(COMP))
B1 = val(joined(C1))
B2 = val(joined(C2))
assert T == B1 + B2 == 1274 and prefix(C1) == P == 187


def tracks(q, trim, cut=19):
    # The inventory retains several locations for one spelling. The end/whole test is existential.
    d = defaultdict(list)
    for total, s, loc in windows(q):
        if not trim and loc[3]:
            continue
        if len(joined(s)) == cut:
            d[s].append(loc)
    return d


def filtered(q, bank, scope):
    return {
        s: [
            r
            for r in rr
            if scope == "all"
            or ((r[2] == len(q[r[0]])) and (scope == "end" or (r[1] == 1 and r[3] == 0)))
        ]
        for s, rr in bank.items()
        if scope == "all"
        or any(r[2] == len(q[r[0]]) and (scope == "end" or (r[1] == 1 and r[3] == 0)) for r in rr)
    }


def check(bank):
    n = len(bank)
    by_value = defaultdict(list)
    for w in bank:
        by_value[val(joined(w))].append(w)
    count = 0
    precount = 0
    pairs = []
    for x, u in list(by_value.items()):
        second = by_value.get(T - x, [])
        count += len(u) * len(second)
        for first in u:
            if prefix(first) == P:
                precount += 1
                for end in second:
                    pairs.append((first, end))

    def changed(w):
        return prefix(w, 1) - prefix(COMP, 1)

    def hasroot(w):
        return bool(re.search("ح.*س.*ب", w.split()[0]))

    subsets = {
        "initial_h": lambda a, b: a.startswith("ح"),
        "root": lambda a, b: hasroot(a),
        "final": lambda a, b: b.split()[-1] in ("نصير", "النصير"),
        "root_final": lambda a, b: hasroot(a) and b.split()[-1] in ("نصير", "النصير"),
        "shift_11": lambda a, b: abs(changed(a)) == 11,
        "plus_11": lambda a, b: changed(a) == 11,
        "both_end_letters": lambda a, b: a.startswith("ح") and b.endswith("ر"),
        "same_two_quoted": lambda a, b: a.startswith("حسبنا الله "),
    }
    return dict(
        bank=n,
        pairs=n * n,
        prefix_firsts=precount,
        prefix_only=precount * n,
        full_only=count,
        split_given={str(k): len(by_value.get(k, [])) for k in [B1, B2]},
        both=len(pairs),
        nfirst=len(set(x for x, y in pairs)),
        nsecond=len(set(y for x, y in pairs)),
        all_locations=sum(len(bank[x]) * len(bank[y]) for x, y in pairs),
        strict_order=(C1, C2) in pairs,
        backwards=(C2, C1) in pairs,
        narrow={label: sum(fn(a, b) for a, b in pairs) for label, fn in subsets.items()},
        exact_end_locations=[[bank[a], bank[b]] for a, b in pairs] if len(pairs) <= 12 else None,
    )


def any_length(q, trim):
    # Restrict arithmetic to sums below T only after counting all possible length combinations.
    words = defaultdict(dict)
    for x, s, r in windows(q):
        if (trim or not r[3]) and len(joined(s)) <= 38:
            words[len(joined(s))][s] = x
    joint = Counter()
    for n in range(1, 38):
        first = words[n]
        second = words[38 - n]
        values = Counter(second.values())
        firsts = Counter((x, val(w.split()[0])) for w, x in second.items())
        joint["all"] += len(first) * len(second)
        for a, x in first.items():
            options = values[T - x]
            joint["total"] += options
            if not options:
                continue
            if " " in a:
                if prefix(a) == P:
                    joint["both_inside"] += options
            else:
                joint["crossing"] += firsts[T - x, P - x]
    joint["single_contiguous_total"] = sum(x == T for x in words[38].values())
    joint["single_contiguous_both"] = sum(x == T and prefix(s) == P for s, x in words[38].items())
    return dict(joint)


def stores(cache, html):
    from circle_text import printlist, ALT, PLATES, conjunctions

    post = {i: conjunctions(normalize(t)) for i, n, t in table(html)}
    pi = printlist(cache)
    out = {}
    for label, ls in [
        ("twenty", pi),
        ("variants", {**pi, **ALT}),
        ("album", PLATES),
        ("post", post),
        (
            "merged",
            {
                i: v
                for i, v in enumerate(
                    dict.fromkeys(
                        [*pi.values(), *ALT.values(), *PLATES.values(), *post.values()]
                    ),
                    1,
                )
            },
        ),
    ]:
        bank = {s: [i] for i, s in ls.items() if len(joined(s)) == 19}
        full = {s: [i] for i, s in ls.items()}
        out[label] = dict(fixed=check(bank), unrestricted=check(full))
    return out


def run(cache, html, paths):
    results = {}
    for label, path in zip(("simple", "json"), paths):
        q = quran(path, label)
        data = {}
        for trim in [False, True]:
            z = tracks(q, trim)
            data["flexible" if trim else "literal"] = {
                **{s: check(filtered(q, z, s)) for s in ["all", "end", "whole"]},
                "total38": any_length(q, trim),
            }
        results[label] = data
    return dict(values=[P, T, B1, B2], banks=results, shortlists=stores(cache, html))


if __name__ == "__main__":
    write(run(sys.argv[1], sys.argv[2], sys.argv[3:5]), sys.argv[5])
