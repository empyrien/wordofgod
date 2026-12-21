"""All literal local hits. Consult the accompanying reading before inferring a person."""

import json, sys, re
from pathlib import Path
from stage import read
from inventory import catalog

LABELS = {
    "علي محمد": ("علي", "محمد"),
    "محمد علي": ("محمد", "علي"),
    "علي نبيل": ("علي", "نبيل"),
    "نبيل علي": ("نبيل", "علي"),
    "حسين علي": ("حسين", "علي"),
}


def pattern(a, b, case):
    def part(s):
        return r"(?:ال)?" + s + ("ا?" if case else "")

    l = part(a)
    r = part(b)
    op = r" (?:قبل (?:از )?|و ?)?"
    return re.compile(
        r"(?<!\w)[وفبل]?(?:"
        + l
        + op
        + r
        + "|"
        + r
        + r" بعد (?:از )?"
        + l
        + "|"
        + a
        + b
        + r")(?!\w)"
    )


RULES = {a: [pattern(l, r, case) for case in (False, True)] for a, (l, r) in LABELS.items()}


def score(cache, source, info, debug):
    rows = {}
    needed = set()
    for row in source["pairs"]:
        needed.update((row["pin"], row["paragraph"] + i) for i in range(-3, 4))
    for k, i, t in read(cache):
        if (k, i) in needed:
            rows[k, i] = t
    details = []
    for h in source["pairs"]:
        k = h["pin"]
        n = h["paragraph"]
        row = {j: rows[k, j] for j in range(max(1, n - 3), n + 4) if (k, j) in rows}
        matches = []
        for j, t in row.items():
            for y, (pat, expanded) in RULES.items():
                for m in expanded.finditer(t):
                    matches.append([j, y, m.group(), bool(pat.fullmatch(m.group()))])
                    if debug:
                        print(
                            "close",
                            k,
                            n,
                            h["kind"],
                            j,
                            y,
                            t[max(0, m.start() - 40) : m.end() + 39],
                            file=debug,
                        )
        z = {
            field: h[field]
            for field in ["pin", "paragraph", "slot1", "slot2", "kind", "prediction"]
        }
        details.append({**z, "matches": matches, "recipient": info[k]["Recipient"]})
    return details


if __name__ == "__main__":
    debug = open(sys.argv[5], "w", encoding="utf8") if len(sys.argv) > 5 else None
    source = json.loads(Path(sys.argv[2]).read_text(encoding="utf8"))
    if source["pairs"] and all(row["pin"].startswith("AB") for row in source["pairs"]):
        from commentary import ab_catalog

        info = ab_catalog(Path(sys.argv[1]))
    else:
        info = catalog(Path(sys.argv[1]))
    result = score(sys.argv[3], source, info, debug)
    Path(sys.argv[4]).write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
