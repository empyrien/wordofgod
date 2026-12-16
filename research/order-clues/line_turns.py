"""Mapped plate readings. No anticipated positions enter the location step."""

import json
import sys
from pathlib import Path
from collections import Counter
from number_lookup import write
from stage import read
from circle_text import conjunctions
from epistle_openings import ORDER, letters


def cut(w, left, right):
    target = tuple((left + " " + right).split())
    loc = [i for i in range(len(w)) if w[i : i + len(target)] == target]
    assert len(loc) == 1
    return loc[0] + len(left.split())


def as_written(f):
    rows = {i: [] for i in range(1, 21)}
    for k, n, t in read(f):
        if k not in ORDER:
            continue
        i = ORDER.index(k) + 1
        if n > {1: 1, 20: 2}.get(i, 3):
            rows[i].append(t)
    return rows


def raw_end(raw, at):
    n = 0
    for line in raw:
        parts = conjunctions(line).split()
        if at <= len(parts):
            target = "".join(parts[:at])
            for i in range(1, len(line.split()) + 1):
                if "".join(line.split()[:i]) == target:
                    return n + i
            raise AssertionError
        n += len(line.split())
        at -= len(parts)
    raise AssertionError


def moduli(ans):
    out = {}
    for field in ("end", "raw_end"):
        stats = Counter(row[field] for row in ans)
        out[field] = dict(
            n=len(ans),
            freq=dict(sorted(stats.items())),
            distance={j - 172: stats[j] for j in range(167, 178)},
            mods={
                m: [sum(n for q, n in stats.items() if q % m == j) for j in range(m)]
                for m in range(15, 24)
            },
        )
    return out


def matches(words, end, sources):
    out = []
    for suffix in ("all", "last2", "last"):
        for which, inv in sources.items():
            scan = "".join(
                inv if suffix == "all" else inv[-2:] if suffix == "last2" else inv[-1:]
            )
            u = ""
            j = end
            while j and len(u) < len(scan):
                j -= 1
                u = words[j] + u
            if u == scan:
                out.append((suffix, which))
    return out


def overlap(docs, rows):
    out = {}
    for offset in range(-5, 6):
        by = {}
        for width in range(1, 5):
            bag = Counter()
            for r in rows:
                end = r["end"] + offset
                w = docs[r["i"]]["body"]
                bag[w[end - width : end]] += 1
            by[width] = dict(
                pairs=sum(v * (v - 1) // 2 for v in bag.values()),
                repeats=[(q, v) for q, v in sorted(bag.items()) if v > 1],
            )
        out[offset] = by
    return out


def main(paths):
    base = Path(__file__).resolve().parent
    readings = json.loads((base / "turn-readings.json").read_text())
    calls = json.loads((base / "turn-forecasts.json").read_text())
    docs = letters(paths)
    raw = as_written(paths[0])
    sources = {i: d["words"][2:] for i, d in docs.items()}
    ans = []
    for i, d in docs.items():
        left, right, grade, note = readings[str(i)]
        if not left:
            continue
        w = d["body"]
        assert w == tuple(t for line in raw[i] for t in conjunctions(line).split())
        # In 14 the quoted left context starts inside bi-kull. Same boundary.
        if i == 14:
            left = "ب" + left
        end = cut(w, left, right)
        calls_i = calls[str(i)]
        assert calls_i["at172"] == w[171]
        found = {}
        for z in range(-5, 6):
            names = matches(w, end + z, sources)
            if names:
                found[z] = names
        out = dict(
            i=i,
            grade=grade,
            end=end,
            raw_end=raw_end(raw[i], end),
            delta=end - 172,
            distance_to_mod1=(end - 1 + 9) % 19 - 9,
            last=w[end - 1],
            forecast=w[171],
            same_word=w[171] == w[end - 1],
            match_last_two=w[170:172] == w[end - 2 : end],
            within_five=abs(end - 172) <= 5,
            match_title=found,
            mirror=[(z, t) for z, ns in found.items() for t, m in ns if m == 20 - i and i != 10],
        )
        ans.append(out)
    main = [u for u in ans if u["i"] <= 17]
    high = [u for u in main if u["grade"] == "high"]
    good = [u for u in main if u["grade"] != "low"]
    sizes = {
        k: moduli(q)
        for k, q in [
            ("primary", main),
            ("substantial", good),
            ("high", high),
            ("including20", main + ans[-1:]),
        ]
    }
    assert len(main) == 17
    return dict(
        observations=ans,
        tests=sizes,
        suffixes=overlap(docs, main),
        suffixes_exclude_low=overlap(docs, good),
    )


if __name__ == "__main__":
    write(main(sys.argv[1:4]), sys.argv[4])
