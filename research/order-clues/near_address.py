"""Check Q 1.5 allowing letter errors, missing conjunctions and split words.

The character search keeps every complete span with a start/end word boundary
(optionally after a leading conjunction) and at most 5 combined edits to the
outer phrases. Each inserted address may be one letter away from واياك and
the following action has 2 to 7 letters. Do not change readings in the input.
"""

from collections import Counter
from itertools import accumulate
from bisect import bisect_left, bisect_right
from functools import lru_cache
import re, sys
from nine_frame import books, ORDER, ADDRESSES, window
from number_lookup import write
from verify_100 import START, END

A, B = START.replace(" ", ""), END.replace(" ", "")
Q = "واياك"


def pieces(t):
    return {t[j : j + 4] for j in range(len(t) - 3)}


SUPPORT = pieces("اياك") | pieces("نعبد") | pieces("نستعين")


def one_away(s):
    # One dropped or changed letter, or one extra letter.
    return (
        "(?:"
        + "|".join(
            [s[:j] + ".?" + s[j + 1 :] for j in range(len(s))]
            + [s[:j] + "." + s[j:] for j in range(len(s) + 1)]
        )
        + ")"
    )


ADDR = re.compile("(?=" + one_away(Q) + ")")


@lru_cache(maxsize=40000)
def edit(a, b):
    if a == b:
        return 0
    row = list(range(len(b) + 1))
    for i, c in enumerate(a):
        new = [i + 1]
        for j, d in enumerate(b):
            new.append(min(row[j] + int(c != d), row[j + 1] + 1, new[-1] + 1))
        row = new
    return row[-1]


def starts(t):
    spots = {}
    for m in ADDR.finditer(t):
        j = m.start()
        choices = []
        for n in (4, 5, 6):
            if j + n <= len(t):
                d = edit(Q, t[j : j + n])
                if d <= 1:
                    choices.append((n, d))
        if choices:
            spots[j] = choices
    return spots


def left(t, edges, j):
    opts = []
    for a in range(max(0, j - 13), j - 2):
        if a not in edges and not (a > 0 and a - 1 in edges and t[a - 1] == "و"):
            continue
        d = edit(A, t[a:j])
        if d <= 5:
            opts.append((a, d, any(p in t[a:j] for p in SUPPORT)))
    return opts


def right(t, edges, j):
    opts = []
    for b in range(j + 6, min(len(t), j + 16) + 1):
        if b not in edges:
            continue
        d = edit(B, t[j:b])
        if d <= 5:
            opts.append((b, d, any(p in t[j:b] for p in SUPPORT)))
    return opts


def matches(t, spots, edges):
    # Store only the best parsing of each identical span.
    result = {}

    @lru_cache(maxsize=32768)
    def end_options(j):
        return right(t, edges, j)

    for j in spots:
        l = left(t, edges, j)
        if not l:
            continue
        layer = {j: (0, 0, 0, ())}
        for count in range(1, 41):
            after = {}
            for pos, (nedit, dev, split, path) in layer.items():
                for size, e in spots[pos]:
                    for length in range(2, 8):
                        end = pos + size + length
                        if end > len(t) - 6:
                            continue
                        nxt = (
                            nedit + e,
                            dev + abs(size + length - 9),
                            split + int(pos not in edges) + int(pos + size not in edges),
                            path + ((size, length),),
                        )
                        if end not in after or nxt < after[end]:
                            after[end] = nxt
            for y, (ne, dev, split, path) in after.items():
                for b, r, rs in end_options(y):
                    for a, h, ls in l:
                        if h + r > 5 or not (ls or rs):
                            continue
                        key = a, b
                        score = (
                            h + r,
                            ne,
                            dev,
                            split + int(y not in edges),
                            count,
                            h,
                            r,
                            j,
                            y,
                            path,
                        )
                        if key not in result or score < result[key]:
                            result[key] = score
            layer = {y: z for y, z in after.items() if y in spots}
            if not layer:
                break
    return result


def verify():
    assert edit(A, B) == edit(B, A) and edit("تسجد", "نسجد") == 1
    for adr, act in [("واياك", "نسجد"), ("اياك", "نسجد"), ("واىاك", "نسحد"), ("وايااك", "نسجد")]:
        for x, y in [(A, B), ("اياكثعبد", "واياكنستعي"), ("إياكنعبد", "وايكنستعين")]:
            s = x + adr + act + y
            assert (0, len(s)) in matches(s, starts(s), {0, len(s)})
    assert not matches(A + B, starts(A + B), {0, len(A), len(A) + 5, len(A + B)})


def write_matches(k, w, at, out):
    t = "".join(w)
    hits = starts(t)
    if not hits:
        return
    offset = [0, *accumulate(map(len, w))]
    results = matches(t, hits, set(offset))
    for (a, b), (e, f, d, g, n, x, y, left_end, right_start, pattern) in sorted(results.items()):
        i = bisect_right(offset, a) - 1
        last = bisect_left(offset, b) - 1
        mid = t[left_end:right_start]
        actions = []
        q = 0
        for size, length in pattern:
            actions.append(mid[q + size : q + size + length])
            q += size + length
        assert q == len(mid)
        out["hits"].append(
            dict(
                loc=[k, *at(i)],
                letter=a - offset[i] + 1,
                last=at(last),
                n=n,
                edits=e,
                addr_edits=f,
                delta=d,
                split=g,
                width=b - a,
                ends=[t[a:left_end], t[right_start:b]],
                middle3=t[(a + b) // 2 : (a + b) // 2 + 3],
                verbs=actions[:11],
                center=actions[n // 2] if n % 2 else None,
                near=window(w, i, last + 1),
            )
        )
        out["scores"][e] += 1


def words(k, w, at, out):
    # Independent token checks, deliberately not requiring the full verse.
    # Evidence for long runs needs at least two literal address words.
    literal = {j for j, t in enumerate(w[:-1]) if t in ADDRESSES}
    starts_approx = set()
    for j, t in enumerate(w[:-1]):
        if (
            j not in literal
            and len(t) in (3, 4, 5, 6)
            and ("ياك" in t or "ايا" in t or "اك" in t and "ي" in t or "ويا" in t)
            and min(edit(t, q) for q in ADDRESSES) <= 1
        ):
            starts_approx.add(j)
    for i, t in enumerate(w):
        if t not in ("نعبد", "ونعبد", "فنعبد"):
            continue
        for j in range(i + 1, min(i + 123, len(w))):
            if w[j] in ("نستعين", "ونستعين", "فنستعين"):
                out["two_verbs"][j - i] += 1
                if j - i != 2 or w[i + 1] not in ADDRESSES or i == 0 or w[i - 1] not in ADDRESSES:
                    out["other_verbs"].append(
                        [k, *at(i), j - i, w[i - 1 : i + 2] if i else w[:2], w[j - 1 : j + 1]]
                    )
    runs = {}
    for i in sorted(literal):
        # Allow one omitted address between two successive actions,
        # or a single altered address, or one extra token.
        for pos in (i, i - 2):
            if pos < 0 or pos not in literal | starts_approx:
                continue
            initial = int(pos not in literal)
            queue = [(pos, initial, [pos], "typo" if initial else "literal")]
            while queue:
                last, c, seq, issue = queue.pop()
                if last + 2 in literal:
                    queue.append((last + 2, c, seq + [last + 2], issue))
                elif len(seq) >= 3 and len(literal.intersection(seq)) >= 2:
                    # Express the observed addresses exactly. A missing word isn't supplied.
                    runs[pos, last] = seq, issue
                if not c:
                    for step, which, pool in [
                        (2, "typo", starts_approx),
                        (3, "extra word or missing address", literal),
                        (1, "two successive addresses", literal),
                    ]:
                        if last + step in pool:
                            queue.append((last + step, 1, seq + [last + step], which))
    for (s, e), (a, issue) in sorted(runs.items()):
        if any(u <= s and v >= e and (s, e) != (u, v) for u, v in runs):
            continue
        out["runs"].append(
            dict(
                loc=[k, *at(s)],
                last=at(e + 1),
                issue=issue,
                observed=[[w[p], w[p + 1]] for p in a[:15]],
            )
        )


def go(paths):
    verify()
    data = {
        s: dict(scores=Counter(), hits=[], two_verbs=Counter(), other_verbs=[], runs=[])
        for s in ORDER
    }
    for k, w, at in books(paths):
        row = data[k[:2]]
        write_matches(k, w, at, row)
        words(k, w, at, row)
    for k, d in data.items():
        print(k, len(d["hits"]), d["scores"], len(d["runs"]), len(d["other_verbs"]))
    exact = [
        x
        for x in data["BB"]["hits"]
        if x["edits"] == x["addr_edits"] == x["delta"] == x["split"] == 0
    ]
    assert {x["loc"][0] for x in exact} == {"BB00299", "BB00413"}
    return data


if __name__ == "__main__":
    write(go(sys.argv[1:4]), sys.argv[4])
