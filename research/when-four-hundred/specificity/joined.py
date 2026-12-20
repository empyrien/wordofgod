"""Write joined-particle forecasts before collecting any target prices or answers."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "records"))

from bounty import (  # noqa: E402
    FOLDER,
    ASK,
    DONE,
    THAT,
    Donors,
    mode,
    mark,
    form,
    position,
    save_zip,
    signature,
    value,
    save,
    saved_zip,
    corpora,
)
from reckon import extra  # noqa: E402


def args():
    p = ArgumentParser()
    for key in ("base", "update", "volumes", "school", "history", "typed"):
        p.add_argument(key, type=Path)
    p.add_argument("--out", type=Path, default=HERE)
    return p.parse_args()


JOINED = {
    "والذي": THAT,
    "فالذي": THAT,
    "وقد": DONE,
    "فقد": DONE,
    "بان": ASK,
    "وان": ASK,
}
TRAIN = {"exposed", "recorded"}
EXCLUDE = set(
    json.loads((FOLDER / "reckon-sources.json").read_text())["excluded"]
) | set((HERE / "reports.txt").read_text().split())
assert "BH05693" in EXCLUDE


def eligible(g, k):
    return g == "unlisted" and k not in EXCLUDE


def records(opt):
    yield from corpora(opt.base, opt.update)


def train(opt):
    models = {"BB": Donors(), "BH": Donors()}
    sizes = Counter()
    for group, k, ps, _ in records(opt):
        sizes[group] += 1
        if eligible(group, k):
            sizes["testing"] += 1
        if group in TRAIN or group == "BB":
            d = models["BB" if group == "BB" else "BH"]
            for w in ps.values():
                d.learn(w)
    for d in models.values():
        d.finish()
    # These controls see only the pre-existing BH training panel.
    ends = set.union(*(d.ends for d in models.values()))
    first = {v[0] for v in ends}
    ordinary = defaultdict(Counter)
    for group, _, ps, _ in records(opt):
        if group not in TRAIN:
            continue
        for w in ps.values():
            for i in range(1, len(w)):
                if w[i] not in first:
                    continue
                for gap in (1, 2):
                    cont = tuple(w[i : i + gap])
                    if len(cont) != gap or cont not in ends:
                        continue
                    ordinary["*", cont][w[i - 1]] += 1
                    if i > 1 and (w[i - 2] in JOINED or w[i - 2] in JOINED.values()):
                        ordinary[w[i - 2], cont][w[i - 1]] += 1
    return models, {k: mode(v) for k, v in ordinary.items()}, sizes


def predictions(models, control, w):
    for j, c in enumerate(w[:-2], 1):
        if c not in JOINED:
            continue
        kind = JOINED[c]
        for gap in (2, 1):
            tail = tuple(w[j + 1 : j + 1 + gap])
            if len(tail) != gap:
                continue
            for source, d in models.items():
                if (kind, tail) not in d.bases:
                    continue
                possible = d.bases[kind, tail]
                base = mode(possible)
                donor = mode(d.codes[kind, tail, base])
                guess = form(kind, base)
                assert donor != guess and abs(value(guess) - value(donor)) in (0, 400)
                which, usual = next(
                    (
                        (label, control[a, tail])
                        for a, label in [(c, "joined"), (kind, "single"), ("*", "any")]
                        if (a, tail) in control
                    ),
                    ("absent", "—"),
                )
                yield (
                    j,
                    dict(
                        source=source,
                        gap=gap,
                        cue=c,
                        category=kind,
                        following=" ".join(tail),
                        bases=len(possible),
                        support=possible[base],
                        count=sum(possible.values()),
                        base=base,
                        donor=donor,
                        change=value(guess) - value(donor),
                        guess=guess,
                        expected=value(guess),
                        ordinary=usual,
                        backoff=which,
                        mask=signature(
                            " ".join(w[max(0, j - 5) : j] + ["_"] + w[j + 1 : j + 6])
                        ),
                    ),
                )


def exposure(table, selection, volumes):
    mark(table, selection, FOLDER, volumes)
    extra(table, FOLDER)
    points = defaultdict(set)
    start = defaultdict(set)
    paras = defaultdict(set)
    for a in saved_zip(FOLDER / "reckon-guesses.csv.gz"):
        if a["panel"] != "BH":
            continue
        k = a["id"]
        start[k].add(a["start"])
        for v in a["at"].split():
            points[k].add(v)
            paras[k].add(v.split(".")[0])
    for r in table:
        k = r["id"]
        assert not r.pop("known")
        pos = r["at"]
        if pos in points[k]:
            r["earlier"] = (r["earlier"] + " reckon").strip()
        if pos.split(".")[0] in paras[k]:
            r["para"] = 1
        r["prior_start"] = int(pos in start[k])
        if r["para"] or r["earlier"] or r["prior_start"]:
            r["strict"] = 0
        r["unmarked"] = int(not (r["earlier"] or r["prior_start"]))


def main(opt):
    models, control, sizes = train(opt)
    table = []
    selected = {}
    for group, k, ps, lang in records(opt):
        if not eligible(group, k):
            continue
        for n, w in ps.items():
            for j, row in predictions(models, control, w):
                table.append(
                    dict(
                        panel="BH",
                        group=group,
                        id=k,
                        lang=lang,
                        at=position(n, j),
                        **row,
                        earlier="",
                        para=0,
                        work=0,
                        library="",
                        lookback=0,
                        strict=0,
                        five="",
                    )
                )
                selected[k] = ps
    exposure(table, selected, opt.volumes)
    save_zip(opt.out / "joined-guesses.csv.gz", table)
    sizes["forecast_works"] = len(selected)
    save(
        opt.out / "joined-sources.json",
        dict(
            sizes=sizes,
            exclude=sorted(EXCLUDE),
            training_keys={k: len(d.bases) for k, d in models.items()},
        ),
    )
    print(sizes)
    print(Counter((r["source"], r["gap"], r["strict"], r["change"]) for r in table))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions")
    main(args())
