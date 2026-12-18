"""Apply the earlier book tests to disjoint INBA references and local controls."""

from volumes import (
    load,
    save,
    documents,
    profile,
    check_neighbors,
    official,
)
from volume_test import trial
from materials import catalog, family, HELD, stable, holm
from mirrors import SKIP
from collections import Counter, defaultdict
from refrain_factor import keys
from volumes import BAGS, collision_groups
from pathlib import Path
from language import packet, nearby
from recite import conditions
import numpy as np
import re
import sys


def archive(D, folder, panels):
    refs = defaultdict(lambda: defaultdict(list))
    cited = Counter()
    errors = []
    cat = catalog(Path(folder))
    for k, item in cat.items():
        if not k.startswith("BH"):
            continue
        for z in re.sub("<[^>]+>", "", item["Manuscripts"]).split(","):
            x = z.strip()
            m = re.fullmatch(
                r"INBA(\d+)[:.](\d+)([a-w]?)(?:\.(\d+))?(?:-\d+)?([?x]*)", x
            )
            if not m:
                if x.startswith("INBA"):
                    errors.append(x)
                continue
            v, page, side, num, part = m.groups()
            v = int(v)
            cited[v] += 1
            refs[v][int(page), side, int(num or 0)].append((k, bool(part)))
    if errors:
        raise ValueError(errors[:10])
    seen = (
        set(HELD)
        | SKIP
        | set(load("ratios.json")["reserve/main"]["hybrid"]["cases"][0]["works"])
    )
    for panel in panels.values():
        for links in panel.values():
            for slot, r in links:
                if r:
                    seen.update(
                        r["families"] if "families" in r else [family(r["pin"])]
                    )
    blocked = set(seen)
    # Catch unmatched addresses with exactly the same words too.
    oldtext = {
        stable(" ".join(x[0] for row in D[r["pin"]].paragraphs.values() for x in row))
        for panel in panels.values()
        for rows in panel.values()
        for _, r in rows
        if r
    }
    stats = defaultdict(Counter)
    panel = {}
    for v, nn in sorted(cited.items()):
        if nn < 100 or v == 34:
            continue
        book = f"INBA{v:02}"
        trace = []
        for (p, s, t), items in sorted(refs[v].items()):
            d = None
            label = f"{p:03}{s}" + (f".{t}" if t else "")
            reason = "ambiguous"
            if len(items) == 1:
                k, part = items[0]
                if part or k not in D or D[k].marked:
                    reason = "missing_or_partial"
                elif family(k) in seen:
                    reason = "overlap" if family(k) in blocked else "reuse"
                else:
                    seen.add(family(k))
                    sig = stable(
                        " ".join(x[0] for row in D[k].paragraphs.values() for x in row)
                    )
                    if sig in oldtext:
                        reason = "duplicate"
                    else:
                        oldtext.add(sig)
                        d = profile(D[k])
                        reason = "used" if d else "no_name"
            trace.append((label, d))
            stats[book][reason] += 1
        panel[book] = trace
    return panel, stats


def pages(panel, size):
    out = {}
    for book, rows in panel.items():
        trace = []
        for j, (pos, d) in enumerate(rows):
            if j and int(pos[:3]) - int(rows[j - 1][0][:3]) > size:
                trace.append(("-", None))
            trace.append((pos, d))
        out[book] = trace
    return out


def groups_by_book(panel):
    return {k: v for k, v in panel.items() if sum(r is not None for _, r in v) >= 1}


def run_books(panel):
    alph = keys(9999, 302111, True) @ BAGS.T
    classes = defaultdict(list)
    for i, row in enumerate(alph.tolist()):
        for cl in collision_groups(row):
            classes[cl].append(i)
    summary = {}
    trials = {}
    from volume_test import metric

    for tag, size, exact in [("four", 4, False), ("one", 1, False), ("exact", 4, True)]:
        rng = np.random.default_rng(302111)
        cols = np.zeros((2, len(alph)))
        data = {}
        for b, entries in groups_by_book(pages(panel, size)).items():
            pos, rows = zip(*[(i, r) for i, (k, r) in enumerate(entries) if r])
            res, s, n = trial(rows, pos, alph, classes, rng, exact, False)
            data[b] = res
            cols[0] += s
            cols[1] += n
        out = {
            k: sum(d[k] for d in data.values())
            for k in [
                "eligible",
                "n",
                "movable",
                "spelling",
                "expected_spelling",
                "extra",
                "expected_extra",
                "extra_pairs",
                "extra_names",
            ]
        }
        out["books"] = data
        out["tests"] = {k: metric(v) for k, v in zip(["spelling", "numeric"], cols)}
        summary[tag] = out
        trials[tag] = np.round(cols, 10).tolist()
        print(tag, out["n"], out["eligible"], out["tests"], flush=True)
    summary["holm"] = holm({k: z["p"] for k, z in summary["four"]["tests"].items()})
    return summary, trials


def read(D, panel, search, work):
    terms = {r["pin"]: r for trace in panel.values() for k, r in trace if r}
    out = {}
    rows = []
    examples = []
    for side in [-1, 1]:
        have = []
        for path in search["walks"]:
            w = []
            near = []
            for k in path:
                p, i = terms[k]["first"]
                token = D[k].word(p, i + side)
                if not token:
                    break
                w.append(token)
                near.append(D[k].word(p, i + 2 * side) or D[k].word(p, i - side))
            if len(w) < 6:
                continue
            size = stable("/".join(path))
            condition = conditions(tuple(x[-1] for x in w[:6]))
            have.append((-len(w), size, w, near))
            rows.append(
                dict(
                    direction=side,
                    route=path,
                    prefix=len(w),
                    address=[v[:-1] for v in w],
                    pattern=condition,
                )
            )
        chosen = []
        for _, key, w, near in sorted(have)[:3]:
            n = 12 if len(w) >= 12 else 6
            x = w[:n]
            sidewords = near[:n]
            name = "neighbor"
            if not all(sidewords):
                name = "reversed"
                sidewords = x[::-1]
            shuffled = [
                x[j + i - 1] for j in range(0, n, 6) for i in (3, 1, 5, 2, 6, 4)
            ]
            for role, z in [
                ("ordered", x),
                (name, sidewords),
                ("shuffled", shuffled),
                ("prose", nearby(D, x, n)),
            ]:
                examples.append((str(side) + "/" + key, role, z))
            chosen.append(key)
        out[str(side)] = chosen
    print("eligible", len(rows), len(examples), flush=True)
    return dict(all=rows, cases=out, blind=packet(work, "archive", examples, 131181))


def main(src, folder, xhtml, work):
    D = documents(src, folder)
    D.update(official(xhtml))
    panel, counts = archive(D, folder, load("volumes-records.json.gz"))
    save("archive-records.json.gz", panel)
    print("volumes", len(panel), sum(q["used"] for q in counts.values()), flush=True)
    search, links = check_neighbors(groups_by_book(pages(panel, 4)))
    results = read(D, panel, search, work)
    save("archive-links.json.gz", links)
    scores, trials = run_books(panel)
    save(
        "archive.json",
        dict(availability=counts, read=results, neighbors=search, scores=scores),
    )
    save("archive-trials.json.gz", trials)


if __name__ == "__main__":
    main(*sys.argv[1:])
