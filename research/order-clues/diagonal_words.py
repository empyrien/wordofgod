"""Look for earlier and external associations between the three changing slots."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby
import sys
from diagonal_packet import PIN, N, grid, diagonal, offsets
from distance_cases import digest
from read_streams import family
from number_lookup import write
from verbs import rows


def lookup(keys):
    result = defaultdict(list)
    for x in sorted(set(keys)):
        result[x].append((x, True))
        result["و" + x].append((x, False))
    return dict(result)


class Links:
    def __init__(self, g):
        self.g = g
        self.first = lookup(t[2] for t in g)
        self.second = lookup(t[3] for t in g)
        self.verb = lookup(t[5] for t in g)
        self.groups = defaultdict(Counter)
        self.hits = defaultdict(dict)
        self.relation = defaultdict(list)
        self.end = {}
        self.short = {}
        self.end3 = {}
        self.tables = defaultdict(list)
        for t in g:
            v = t[5]
            assert len(v) == 6 and v.startswith("است")
            tail = v[3:]
            self.end[tail] = v
            if v[-1] == v[-2]:
                self.short[v[:-1]] = v
        assert len(self.end) == N
        for s in range(-11, 12):
            for r in range(N):
                u = diagonal(g, r, s)
                x, y, v = u[2], u[3], u[5]
                self.tables[s].append(dict(row=r + 1, positions=offsets(r, s), sha256=digest(u)))
                for tag, target in [
                    ("noun", (x, y)),
                    ("subject", (x, v)),
                    ("modifier", (y, v)),
                    ("triple", (x, y, v)),
                ]:
                    self.relation[tag, target].append((s, r + 1))

    @lru_cache(maxsize=250000)
    def tails(self, x):
        # Contiguous three letters at any position within the proposed action.
        a = {self.end[x[i : i + 3]] for i in range(len(x) - 2) if x[i : i + 3] in self.end}
        b = {v for term, v in self.short.items() if term in x}
        return tuple((v, v in a) for v in sorted(a | b))

    def record(self, region, source, indices, kind, pattern, term, strict):
        if (pattern, term) not in self.relation:
            return
        group = region, kind, pattern, term
        if group not in self.hits:
            self.hits[group] = dict(
                n=0, strict=0, families=set(), strict_families=set(), examples=[]
            )
        hit = self.hits[group]
        k, para = source
        hit["n"] += 1
        hit["families"].add(family(k))
        if strict:
            hit["strict"] += 1
            hit["strict_families"].add(family(k))
        if len(hit["examples"]) < 3 or region in ("prior", "elsewhere"):
            hit["examples"].append([k, para, [i + 1 for i in indices], int(strict)])

    def paragraph(self, k, n, w, region):
        nt = len(w)
        self.groups[region].update(paragraphs=1, words=nt)
        source = k, n
        for i, t in enumerate(w):
            if t not in self.first and t not in self.second:
                continue
            for label, dic in (("subject", self.first), ("modifier", self.second)):
                for a, p in dic.get(t, ()):
                    for j in range(i + 1, min(nt, i + 6)):
                        for v, ok in self.verb.get(w[j], ()):
                            self.record(
                                region, source, (i, j), "exact_after", label, (a, v), p and ok
                            )
            for a, p in self.first.get(t, ()):
                # Existing and altered nominal associations.
                near = self.second.get(w[i + 1], ()) if i + 1 < nt else ()
                for b, q in near:
                    self.record(region, source, (i, i + 1), "adjacent", "noun", (a, b), p and q)
                # At most five intervening words between the three tokens in total.
                for j in range(i + 1, min(nt, i + 7)):
                    for b, q in self.second.get(w[j], ()):
                        for h in range(j + 1, min(nt, i + 8)):
                            for v, full in self.tails(w[h]):
                                if full:
                                    self.record(
                                        region,
                                        source,
                                        (i, j, h),
                                        "forward_three",
                                        "triple",
                                        (a, b, v),
                                        p and q,
                                    )
                # The supplementary, two-sided test. For a full epithet the second word
                # cannot be the apparent verb, and must occur without a conjunction.
                for j in range(max(0, i - 5), min(nt, i + 6)):
                    if j == i:
                        continue
                    for v, full in self.tails(w[j]):
                        for suffix in ("", "_short") if full else ("_short",):
                            for mode in ("around", "before") if j == i - 1 else ("around",):
                                z = mode + suffix
                                self.record(region, source, (i, j), z, "subject", (a, v), p)
                                if j == i + 1:
                                    continue
                                for b, q in near:
                                    if q:
                                        self.record(
                                            region,
                                            source,
                                            (i, i + 1, j),
                                            z,
                                            "triple",
                                            (a, b, v),
                                            p,
                                        )

    def results(self):
        res = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: [0] * 4)))
        sites = []
        for (region, kind, pattern, term), m in sorted(self.hits.items()):
            pairs = self.relation[pattern, term]
            # The same pair can indicate several rows or slopes. Do not count frequency
            # as extra support for a row.
            for s, j in pairs:
                r = res[region][kind + "_" + pattern][s]
                r[0] += int(m["strict"] > 0)
                r[1] += 1
                r[2] += m["strict"]
                r[3] += m["n"]
            sites.append(
                dict(
                    region=region,
                    test=kind + "_" + pattern,
                    pairs=pairs,
                    found=m["n"],
                    strict=m["strict"],
                    families=len(m["families"]),
                    strict_groups=len(m["strict_families"]),
                    examples=m["examples"],
                )
            )
        small = {}
        for region in sorted(self.groups):
            small[region] = {}
            for code, d in sorted(res[region].items()):
                small[region][code] = [d[s] for s in range(-11, 12)]
        return dict(
            volumes=self.groups,
            slopes=list(range(-11, 12)),
            table=small,
            sites=sites,
            layouts={str(s): v for s, v in self.tables.items()},
        )


def run(paths):
    g, p = grid(paths[0])
    engine = Links(g)
    omitted = set()
    for k, items in groupby(rows(*paths), key=lambda x: x[1]):
        if k != PIN and family(k) == family(PIN):
            omitted.add(k)
            continue
        for _, _, n, w in items:
            if k == PIN and n == 22:
                continue
            c = k[:2] if k != PIN else "prior" if n == 21 else "elsewhere"
            engine.paragraph(k, n, w, c)
    data = engine.results()
    data["omitted"] = sorted(omitted)
    data["note"] = (
        "Search each paragraph separately, excluding the entire seed paragraph and its other family members. Prior means paragraph 21, elsewhere all other paragraphs in the same work. Roof of 23 distinct rows per slope. Arrays in ascending slope order from -11 to +11 show [rows strict, rows inclusive, occurrences strict, occurrences inclusive]. Zero-only tests suppressed. Inclusive strips at most one leading conjunction where allowed. The same occurrence can support two rows sharing the same noun. Sites give [slope,row] pairs. Examples are [pin,paragraph,positions from one in role order,strict flag]. All hits for the source work, first three elsewhere. The _short versions also include the restricted shortening in action-plan.md. No linguistic meaning is assumed from three matching letters."
    )
    return data


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
