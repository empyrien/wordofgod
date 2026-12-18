"""Sources, eligibility and counterfactual changes for the two occurrences of 176."""

from collections import defaultdict, Counter
from pathlib import Path
import re
import sys
import numpy as np

from volumes import (
    mark,
    profile,
    load,
    save,
    family,
    HELD,
    stable,
    documents,
    official,
    catalog,
    editions,
    incidence,
    dice,
    W,
    TO,
    V,
    check_neighbors,
)
from archive import pages, groups_by_book
from prayers import whole, endpoint
from prayer_pool import flags
from language import packet
from mirrors import names

M, A = "المهيمن", "الاقدم"
assert {w for w, v in zip(W, V) if v == 176} == {M, A}
PAIRS = [("BH09961", "BH09398"), ("BH05847", "BH04044")]


def describe(d):
    hits = [
        [p, i + 1, z]
        for p, row in d.paragraphs.items()
        for i, (z, *_) in enumerate(row)
        if mark(z) in (M, A)
    ]
    return dict(
        length=d.letters,
        bin30=d.letters // 30,
        words=sum(map(len, d.paragraphs.values())),
        meeting=hits,
        headings=names(d),
        prayer=flags(d),
        ends=endpoint({d.k: d}, d.k) if d.runs else [],
    )


def new_panel(D, folder, panels):
    cat = catalog(Path(folder))
    raw = {f"LHKM{j}": defaultdict(list) for j in range(1, 4)}
    for k, rec in cat.items():
        if not k.startswith("BH"):
            continue
        for s in re.sub("<[^>]+>", "", rec["Publications"]).split(","):
            if not s.strip().startswith("LHKM"):
                continue
            m = re.fullmatch(r"(LHKM[123])\.(\d{3}[a-w]?)(x?)", s.strip())
            if not m:
                raise ValueError(s)
            book, page, x = m.groups()
            raw[book][page].append((k, bool(x)))
    seen = set(HELD) | {family(k) for pair in PAIRS for k in pair}
    seen.update(
        map(family, load("ratios.json")["reserve/main"]["hybrid"]["cases"][0]["works"])
    )

    def digest(d):
        return stable(" ".join(t[0] for row in d.paragraphs.values() for t in row))

    previous = set()
    for panel in panels.values():
        for trace in panel.values():
            for _, r in trace:
                if r:
                    seen.update(
                        r["families"] if "families" in r else [family(r["pin"])]
                    )
                    previous.add(digest(D[r["pin"]]))
    panel = {}
    stats = defaultdict(Counter)
    for book, r in raw.items():
        trace = []
        for page, items in sorted(r.items()):
            d = None
            reason = "ambiguous"
            if len(items) == 1:
                k, part = items[0]
                if part or k not in D or D[k].marked:
                    reason = "partial_missing"
                elif family(k) in seen:
                    reason = "overlap"
                else:
                    seen.add(family(k))
                    h = digest(D[k])
                    if h in previous:
                        reason = "duplicate"
                    else:
                        previous.add(h)
                        d = profile(D[k])
                        reason = "used" if d else "no_title"
            trace.append((page, d))
            stats[book][reason] += 1
        panel[book] = trace
    return panel, stats


def rerank(trace, pair):
    rows = [r for _, r in trace if r]
    index = {r["pin"]: i for i, r in enumerate(rows)}
    out = {}
    for x, y in [pair, pair[::-1]]:
        i, j = index[x], index[y]
        opts = {}
        for kind, values in [
            ("literal", None),
            ("all", V),
            ("without176", np.where(np.arange(len(V)) == TO[M], -1, V)),
        ]:
            present = incidence(rows)
            match, den = dice(present, values)
            s = match[i] / den[i]
            s[i] = -1
            opts[kind] = dict(
                target=[2 * int(match[i, j]), int(den[i, j])],
                best=[
                    [rows[q]["pin"], 2 * int(match[i, q]), int(den[i, q])]
                    for q in np.flatnonzero(s == s.max())
                ],
                ahead=int(sum(s > s[j])),
                tied=int(sum(s == s[j])),
            )
        out[x] = opts
    return out


def main(src, folder, xhtml, work):
    D = documents(src, folder)
    D.update(official(xhtml))
    panels = load("volumes-records.json.gz")
    panels["archive"] = load("archive-records.json.gz")
    fresh, stats = new_panel(D, folder, panels)
    save("lhkm-records.json.gz", fresh)
    search, edges = check_neighbors(groups_by_book(pages(fresh, 4)))
    save("lhkm-links.json.gz", edges)
    nfr = []
    for page, items in editions(folder)["NFR"].items():
        k = items[0][0] if len(items) == 1 and not items[0][1] else None
        nfr.append((page, profile(D[k]) if k in D and not D[k].marked else None))
    trace = panels["archive"]["INBA49"]
    x, y = PAIRS[1]
    # Other end from the same book and language. A different outcome is required
    # for neither a favorable match nor the random order.
    others = [r["pin"] for _, r in trace if r and r["code"] == "ar"]
    candidates = whole(D, "reverse", x, y, others) + whole(D, "forward", y, x, others)
    sheets = packet(work, "return176", candidates, 176330)
    answers = {}
    for label, t, pair in [("NFR", nfr, PAIRS[0]), ("INBA49", trace, PAIRS[1])]:
        answers[label] = dict(
            n=sum(r is not None for _, r in t),
            works={k: describe(D[k]) for k in pair},
            rank=rerank(t, pair),
        )
    print(answers, flush=True)
    print(stats, search["extra"])
    save(
        "return176.json",
        dict(cases=answers, read=sheets, eligibility=stats, lhkm=search),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
