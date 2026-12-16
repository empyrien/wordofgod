"""Stage 1. Parse unlabelled numbers, enumerate a whole-verse dictionary, and freeze forecasts."""

import json, re, sys, html
from hashlib import sha256
from pathlib import Path
from collections import defaultdict, Counter
from circle_text import quran, joined
from positions import val

EXPOSED = {1, 3, *range(11, 18), 19, 21, 22, 28, 31, 33, 34, 35, *range(37, 41), 42, 43}
OTHER = {2018, 426, 515, 1006, 1452, 836}


def table(file):
    data = Path(file).read_text(encoding="utf8")
    rows = re.split("<br */?>", data, flags=re.I)
    mid = next(i for i, r in enumerate(rows) if r.startswith("16\t") and "\t836\t" in r)
    for r in rows[mid - 19 : mid + 45]:
        m = re.match(r"^(\d+)\t([^\t]+?)[ \t](\d+)\t", r)
        if m:
            yield int(m[1]), int(m[3]), html.unescape(m[2])


def numbers(file):
    result = [(i, n) for i, n, _ in table(file)]
    assert [i for i, n in result] == [i for i in range(1, 48) if i != 41]
    return result


def decimal(path):
    return [(int(i), int(n)) for i, n in json.loads(Path(path).read_text(encoding="utf8"))]


def windows(q, limit=10**9):
    for ref, w in q.items():
        vals = [val(u) for u in w]
        assert min(vals) > 0
        for j, first in enumerate(w):
            limited = first.startswith("و") and len(first) > 1
            x = 0
            for k in range(j, len(w)):
                x += vals[k]
                if x - (6 if limited else 0) > limit:
                    break
                s = " ".join(w[j : k + 1])
                if x <= limit:
                    yield x, s, (ref, j + 1, k + 1, 0)
                if limited:
                    yield x - 6, s[1:], (ref, j + 1, k + 1, 1)


def dictionary(q, keys):
    lookup = defaultdict(lambda: defaultdict(list))
    for x, s, r in windows(q, max(keys)):
        if x in keys:
            lookup[x][s].append(r)
    return lookup


def digest(v):
    return sha256("\n".join(sorted(v)).encode()).hexdigest()


def ident(d):
    out = dict(size=len(d), occurrences=sum(map(len, d.values())), sha256=digest(d))
    if len(d) == 1:
        x = next(iter(d))
        out["location"] = d[x][0]
        out["nchars"] = len(joined(x))
        out["words"] = len(x.split())
    return out


def small(d, n):
    return {s: r for s, r in d.items() if len(joined(s)) == n}


def concat(d):
    out = defaultdict(list)
    for s, v in d.items():
        out[joined(s)].extend(v)
    return out


def calls(q, rows):
    d = dictionary(q, {x for _, x in rows})
    forecasts = []
    for i, n in rows:
        z = d[n]
        w = small(z, 19)
        forecasts.append(
            dict(
                row=i,
                number=n,
                exposed=i in EXPOSED or n in OTHER,
                number_only=ident(z),
                n19=ident(w),
                joined_number=ident(concat(z)),
                joined_n19=ident(concat(w)),
            )
        )
    return forecasts


def write(z, path):
    Path(path).write_text(json.dumps(z, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    if sys.argv[1] == "numbers":
        write(numbers(sys.argv[2]), sys.argv[3])
    elif sys.argv[1] == "call":
        forecasts = calls(quran(sys.argv[2], "simple"), decimal(sys.argv[3]))
        write(forecasts, sys.argv[4])
        for key in ["number_only", "n19"]:
            print(key, Counter(min(t[key]["size"], 2) for t in forecasts))
    else:
        raise SystemExit(
            "Use numbers table.html rows.json OR call simple.txt rows.json calls.json"
        )
