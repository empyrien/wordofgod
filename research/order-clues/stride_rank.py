"""Peak language comparisons and the fixed blind-review set for stride seven."""

import sys
import numpy as np
from number_lookup import write
from stride_model import DRIFT, LABELS, LANG, MIN, SCALE
from stride_engine import open_files


def distribution(a):
    a = np.sort(np.asarray(a))
    if not len(a):
        return None
    return dict(n=len(a), min=int(a[0]), median=float(np.median(a)), max=int(a[-1]))


def score_rows(stats, c, f):
    sub = stats[:, :, :, f, :]
    if c < 3:
        return sub[:, :, c, :]
    # collapse strata within work. Retain first position to break ties
    q = sub[:, :, :, 1].max(axis=2)
    hit = sub[:, :, :, 1] == q[:, :, None]
    return np.stack(
        [
            sub[:, :, :, 0].sum(axis=2),
            q,
            np.where(hit, sub[:, :, :, 2], np.iinfo(np.int32).max).min(axis=2),
            np.where(hit, sub[:, :, :, 3], 0).sum(axis=2),
        ],
        axis=2,
    )


def broad(sizes, stat, c, f):
    tab = score_rows(stat, c, f)
    best = tab[:, :, 1]
    top = best.max(axis=0)
    counts = tab[:, :, 0].sum(axis=0)
    maxworks = (best > MIN).sum(axis=0)
    bands, fid = np.unique([t[1] for t in sizes], return_inverse=True)
    by = np.full((len(bands), len(top)), MIN, dtype=np.int32)
    np.maximum.at(by, fid, best)
    groups = (by > MIN).sum(axis=0)
    both = (by[:, 0, None] > MIN) & (by[:, 1:129] > MIN)
    count = both.sum(axis=1)
    ge = ((by[:, 1:129] >= by[:, 0, None]) & both).sum(axis=1)
    complete = ge[count == 128]
    geq = int((top[1:129] >= top[0]).sum())
    band = dict(
        families_eligible=int((count > 0).sum()),
        paired_comparisons=int(count.sum()),
        ge=int(ge.sum()),
        comparable_all=int(len(complete)),
        no_alternative_as_high=int((complete == 0).sum()),
        at_least_half_as_high=int((complete >= 64).sum()),
        ge_distribution=distribution(complete),
    )
    raw = []
    for r, label in enumerate(LABELS):
        if top[r] == MIN:
            continue
        hits = np.flatnonzero(best[:, r] == top[r])
        i = min(hits, key=lambda t: sizes[t][0])
        count0 = (by[:, 0] > MIN) & (by[:, r] > MIN)
        raw.append(
            [
                r,
                int(counts[r]),
                int(maxworks[r]),
                int(groups[r]),
                int(top[r]),
                sizes[i][0],
                int(tab[i, r, 2]),
                int(tab[hits, r, 3].sum()),
                int(count0.sum()),
                int((by[count0, r] >= by[count0, 0]).sum()),
            ]
        )
    return dict(
        original=raw[0],
        alternative_max_ge=geq,
        alternative_peaks=distribution(top[1:129]),
        all_families=band,
        route_maxima=raw,
    )


def choose(sizes, stats):
    selection = []
    for c, language in enumerate(LANG):
        used = set()

        def take(which, f, indices, n, distinct=False):
            options = []
            for r in indices:
                sub = stats[:, r, c, f]
                for j in np.flatnonzero(sub[:, 0]):
                    row = sub[j]
                    k, g, _ = sizes[j]
                    options.append((-int(row[1]), k, int(row[2]), r, g, int(row[3])))
            accepted = 0
            for neg, k, i, r, g, tie in sorted(options):
                if distinct and g in used:
                    continue
                used.add(g)
                selection.append(
                    dict(
                        kind=which,
                        language=language,
                        filter=f,
                        rank=accepted + 1,
                        pin=k,
                        group=g,
                        start=i,
                        route=r,
                        sum_micro=-neg,
                        ties_in_work=tie,
                        ties_at_score=sum(a[0] == neg for a in options),
                    )
                )
                accepted += 1
                if accepted == n:
                    break
            assert accepted == n

        take("primary", 1, [0], 4, True)
        take("other_raw", 0, [0], 2, True)
        take("paired", 1, list(range(1, 129)), 1)
        take("drift", 1, list(range(DRIFT, len(LABELS))), 1)
        take("six", 1, [129], 1)
        take("eight", 1, [130], 1)
    return selection


def report(path):
    sizes, audit, stats, dist, starts = open_files(path)
    group = {}
    for f, name in enumerate(("unrestricted", "speech")):
        for c, region in enumerate((*LANG, "all")):
            group[f"{name}/{region}"] = broad(sizes, stats, c, f)
        entry = group[f"{name}/all"]["original"]
        assert int((dist[:, f] > MIN).sum()) == entry[1]
        assert int(dist[:, f].max()) == entry[4]
    return dict(
        note="All windows and peak scores in the BH collection. Rows are [route number, eligible starts, records, related groups, peak sum in millionths of a bit, first PIN, word position from one, tied starts, groups eligible on both this and route zero, groups matching or exceeding route zero]. Divide by 14 million for bits per join. Same-ending pair routes numbered 1 to 128. Subsequent two routes are steps six and eight. Remainder have one change. Comparisons are descriptive. Family maxima collapse related records within each stratum. The same group can appear in several strata.",
        audit=audit,
        scale=SCALE,
        paths=LABELS,
        screens=group,
        chosen=choose(sizes, stats),
    )


if __name__ == "__main__":
    write(report(sys.argv[1]), sys.argv[2])
