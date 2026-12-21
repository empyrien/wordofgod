"""A length and genre diagnostic. No possible payloads emitted."""

import sys
import re
from collections import Counter
from materials import documents, family, save


def flags(d):
    prayer = bool(re.search(r"\bPMP#\d{3}\b", d.refs))
    start = [x[0] for words in d.paragraphs.values() for x in words][:16]
    called = bool(set(start) & set("الهي اللهم الها پروردگارا خدايا".split())) or (
        "يا",
        "رب",
    ) in zip(start, start[1:])
    return prayer, called


def analyze(D):
    out = {}
    for key, test in [
        ("all", lambda x: True),
        ("collection", lambda x: x[0]),
        ("address", lambda x: x[1]),
        ("either", lambda x: any(x)),
    ]:
        chosen = [d for d in D.values() if test(flags(d))]
        info = dict(
            n=len(chosen),
            languages=Counter(d.code for d in chosen),
            any_name=sum(bool(d.runs) for d in chosen),
            distinct_lengths=len({d.letters for d in chosen}),
            at3000=[d.k for d in chosen if d.letters == 3000],
        )
        for kind, op in [
            ("letters", lambda n: n),
            ("full", lambda n: n // 30),
            ("ceiling", lambda n: (n + 29) // 30),
        ]:
            counts = Counter((d.code, op(d.letters)) for d in chosen)
            names = Counter((d.code, op(d.letters)) for d in chosen if d.runs)
            info[kind] = dict(
                largest=max(counts.values(), default=0),
                in_pairs=sum(v for v in counts.values() if v >= 2),
                largest_with_names=max(names.values(), default=0),
                groups_of_six=sum(v >= 6 for v in names.values()),
                groups_of_ten=sum(v >= 10 for v in names.values()),
                at100={k: v for (k, n), v in counts.items() if n == 100},
            )
        out[key] = info
    return out


if __name__ == "__main__":
    D = documents(*sys.argv[1:3])
    out = dict(
        explore=analyze({k: d for k, d in D.items() if d.part == "explore"}),
        full=analyze({k: d for k, d in D.items() if k == family(k) and not d.marked}),
    )
    save("prayer-coverage.json", out)
    save(sys.argv[3], {k: flags(d) for k, d in D.items()})
    for part, info in out.items():
        for name, r in info.items():
            print(
                part,
                name,
                r["n"],
                r["languages"],
                r["any_name"],
                r["at3000"],
                r["letters"]["largest"],
                r["full"],
            )
