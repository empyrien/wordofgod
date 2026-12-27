"""Find obligatory displacements. Claude Code, raw design, 27 December.
Boundary credit in this module still includes skip_only. The inquiry excludes it.
Run this module directly for the author's synthetic tests.
"""
from itertools import combinations, permutations


def chains(words, place):
    """Per unit: (best word total ending there, number of ways)."""
    out = []
    for i, p in enumerate(place):
        prior = [out[j] for j in range(i) if place[j] < p]
        best = max((s for s, _ in prior), default=0)
        ways = sum(n for s, n in prior if s == best) or 1
        out.append((best + words[i], ways))
    return out


def compare(A, B, minimum=6):
    if not all(u.split() for u in A + B):
        raise ValueError("blank unit")
    shared = [u for u in A if A.count(u) == B.count(u) == 1]
    words = [len(u.split()) for u in shared]
    place = [B.index(u) for u in shared]
    left = chains(words, place)
    right = chains(words[::-1], [-p for p in place[::-1]])[::-1]
    optimum = max((s for s, _ in left), default=0)
    optima = sum(n for s, n in left if s == optimum) or 1

    units = {}
    for u, w, (ls, ln), (rs, rn) in zip(shared, words, left, right):
        best = ls + rs - w  # best total that includes u
        hits = ln * rn if best == optimum else 0  # optima that include u
        status = ("displaced" if hits == 0 else
                  "retained" if hits == optima else "ambiguous")
        units[u] = dict(status=status, words=w, best_with=best,
                        loss=optimum - best, optima_with=hits)
    for u in set(A + B) - set(shared):
        status = "repeated" if u in A and u in B else "missing"
        units[u] = dict(status=status, words=len(u.split()))

    def joins(*copies):
        return {p for c in copies for p in zip(c, c[1:])}

    touching = joins(A, B)  # adjacent, in reading order
    skip_only = joins(shared, sorted(shared, key=B.index)) - touching

    def runs(copy):
        found, run = [], []
        for u in copy + [None]:  # None closes the last run
            status = units[u]["status"] if u else "end"
            if status == "displaced":
                run.append(u)
            elif status != "retained":  # barrier
                if len(run) >= minimum:
                    found.append(dict(units=run, boundaries=[
                        (*p, p not in touching, p in skip_only)
                        for p in zip(run, run[1:])]))
                run = []
        return found

    return dict(optimum=optimum, optima=optima, units=units,
                runs_A=runs(A), runs_B=runs(B))


def test():
    R = [f"r{i} a b c d" for i in range(7)]
    D = [f"d{i}" for i in range(1, 7)]
    W = [u for pair in zip(R, D) for u in pair] + R[6:]  # r0 d1 ... d6 r6
    back, block = D[::-1], [(6, 0, 0)]

    def shape(A, B):  # per run: units, credited, skip_only
        got = compare(A, B)
        return [[(len(r["units"]), *map(sum, list(zip(*r["boundaries"]))[2:]))
                 for r in got[k]] for k in ("runs_A", "runs_B")]

    assert shape(W, back + R) == [[(6, 5, 0)], block]  # reversed in B
    for extra in [], ["z", "z"]:  # B skips z, then repeats it
        assert shape(W[:11] + ["z"] + W[11:], back + R + extra) == [[], block]
    assert shape(W, D[:5] + ["z"] + D[5:] + R) == [[(6, 1, 1)], []]  # A skips z
    # equal sums, then one extra word
    for x, want in ("x x", [[], block]), ("x x x", [[(8, 5, 0)], [(8, 1, 0)]]):
        assert shape(W[:11] + [x, "y", "v"] + W[11:],
                     back + R[:6] + ["y", "v", x] + R[6:]) == want
    P = list(map(str, range(500)))
    tied = compare(P, [P[i ^ 1] for i in range(500)])
    assert tied["optima"] == 2 ** 250
    assert tied["units"]["0"]["status"] == "ambiguous"

    A = "a;b b;c;d d;e;f f f;g".split(";")
    for B in map(list, permutations(A, 6)):  # every order, one line skipped
        got, S = compare(A, B, 2), [u for u in A if u in B]
        legal = [c for k in range(7) for c in combinations(S, k)
                 if sorted(c, key=B.index) == list(c)]
        size = [len(" ".join(c).split()) for c in legal]
        best = [c for c, s in zip(legal, size) if s == max(size)]
        assert (got["optimum"], got["optima"]) == (max(size), len(best))
        for u in S:
            assert got["units"][u]["optima_with"] == sum(u in c for c in best)
        for copy, key in (A, "runs_A"), (B, "runs_B"):
            for c in best:
                rest = "|".join(u for u in copy if u not in c)
                assert all("|".join(r["units"]) in rest for r in got[key])


if __name__ == "__main__":
    test()
    print("all tests passed")
