"""Sensitivity to 48 passages under controlled error. Temporary word streams stay local."""

from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import sys
import numpy as np
from stage import normalize
from circle_text import conjunctions
from number_lookup import write
from read_streams import family, lang
from stride_model import DRIFT, LABELS, ROUTES, MIN, Model, study, passes, pos
from stride_engine import calculate, open_files

AUTHORED = "1de7983fdfbf4273767df166e92ddf8bca73bad08d0971edd341c36f14a75a62"
KIND = ("intact", "omitted", "added", "shuffled")


def key(*parts):
    return sha256("/".join(map(str, parts)).encode()).hexdigest()


def number(*parts):
    return int(key(*parts), 16)


def excerpts(path):
    file = Path(path)
    assert sha256(file.read_bytes()).hexdigest() == AUTHORED
    out = defaultdict(list)
    for row in file.read_text().splitlines():
        k, typ, s = row.split("\t")
        u = tuple(conjunctions(normalize(s)).split())
        assert len(u) == 15 and typ in ("fragment", "clause")
        c = {"P": "fa", "A": "ar"}[k[0]]
        out[c].append((k, typ, u, None))
    assert all(len(v) == 12 for v in out.values()) and len(out) == 2
    return out


def selected(cache):
    pool = defaultdict(list)
    for b in study(cache):
        if not 450 <= len(b.w) <= 2400:
            continue
        c = lang(b.w)
        if c in ("ar", "fa"):
            pool[c].append(b)
    taken = set()
    out = defaultdict(list)
    for c in ("ar", "fa"):
        for b in sorted(pool[c], key=lambda t: key("stride-carrier", t.k)):
            if family(b.k) in taken:
                continue
            if len(out[c]) >= 24:
                ok = [(a, z) for a, z in zip(b.p, b.p[1:]) if z - a >= 30 and lang(b.w[a:z]) == c]
                if not ok:
                    continue
            taken.add(family(b.k))
            out[c].append(b)
            if len(out[c]) == 36:
                break
        assert len(out[c]) == 36
    return out


def plans(cache, path):
    sel = selected(cache)
    authored = excerpts(path)
    for c in ("ar", "fa"):
        items = authored[c].copy()
        for n, b in enumerate(sel[c][24:], 1):
            ok = [(a, z) for a, z in zip(b.p, b.p[1:]) if z - a >= 30 and lang(b.w[a:z]) == c]
            a, z = ok[number("paragraph", b.k) % len(ok)]
            j = a + 4 + number("excerpt", b.k) % (z - a - 22)
            items.append(
                (c + str(n).zfill(2), "source", b.take(range(j, j + 15)), [b.k, j + 1, *b.at(j)])
            )
        for b, (uid, typ, u, src) in zip(sel[c][:24], items):
            i = 33 + number("offset", b.k) % (len(b.w) - 164)
            place = pos(0, i)
            for label in KIND:
                w = b.w.copy()
                t = u
                if label == "shuffled":
                    t = tuple(
                        u[index]
                        for index in sorted(range(15), key=lambda j: key("shuffle", uid, j))
                    )
                for p, v in zip(place, t):
                    w[p] = v
                route = 0
                if label == "added":
                    w.insert(i + 53, b.w[i + 52])
                    route = LABELS.index("join-08-8")
                elif label == "omitted":
                    w.pop(i + 53)
                    route = LABELS.index("join-08-6")
                assert tuple(w[k] for k in pos(route, i)) == t
                info = dict(
                    id=uid,
                    kind=typ,
                    language=c,
                    source=src,
                    host=b.k,
                    start=i + 1,
                    change=label,
                    correct_route=route,
                )
                yield info, w, t


def standard(sizes, stat, dist):
    group = {}
    for test, indices in enumerate(([0], list(range(DRIFT, len(LABELS))))):
        for speech in (0, 1):
            col = test * 2 + speech
            a = np.sort(dist[:, col])
            a = a[np.searchsorted(a, MIN, side="right") :]
            win = stat[:, :, :, speech, 1][:, indices, :].max(axis=(1, 2))
            assert len(win) == len(sizes) and (win > MIN).sum() > 1000
            assert a[-1] == win.max()
            group[col] = (a, win[win > MIN])
    return group


def baseline(v, group):
    a, win = group
    ge = int(len(a) - np.searchsorted(a, v, side="left"))
    return dict(starts_ge=ge, starts=len(a), records_ge=int(np.sum(win >= v)), records=len(win))


def locate(row, meta, w, variants, speech, reference, model):
    # Rank all eligible positions in the whole carrier, including its other language regions.
    j = meta["start"] - 1
    true = set(pos(meta["correct_route"], j))
    high = max(int(row[i, :, speech, 1].max()) for i in variants)
    if high == MIN:
        return dict(tried=0)
    peaks = [
        (int(row[r, c, speech, 2]) - 1, r, int(row[r, c, speech, 3]))
        for r in variants
        for c in range(3)
        if row[r, c, speech, 1] == high
    ]
    a, r, _ = min(peaks)
    u = [w[i] for i in pos(r, a)]
    assert model.evaluate(u) == high and (not speech or passes(u))
    nmatch = len(true & set(pos(r, a)))
    expected = meta["correct_route"] if meta["correct_route"] in variants else variants[0]
    planted = [w[idx] for idx in pos(expected, j)]
    eligible = not speech or passes(planted)
    gold = model.evaluate(planted)
    assert not eligible or high >= gold
    return dict(
        tried=int(row[variants, :, speech, 0].sum()),
        peak=high,
        start=a + 1,
        route=r,
        ties=sum(n for _, _, n in peaks),
        overlap=nmatch,
        exact=nmatch == 15,
        truth_top=bool(eligible and gold == high and expected == meta["correct_route"]),
        gold_eligible=eligible,
        gold_score=gold,
        background=baseline(gold, reference) if eligible else None,
    )


def summarize(rows):
    out = {}
    for c in ("ar", "fa", "all"):
        for kind in ("new", "source", "all"):
            for scenario in KIND:
                group = [
                    o
                    for o in rows
                    if (c == "all" or o["language"] == c)
                    and (kind == "all" or (o["kind"] == "source") == (kind == "source"))
                    and o["change"] == scenario
                ]
                label = "/".join([c, kind, scenario])
                assert len(group) > 0
                by = {}
                for key in ("straight", "free", "specified"):
                    by[key] = {}
                    for typ in ("raw", "speech"):
                        seq = [j["picks"][key][typ] for j in group]
                        by[key][typ] = dict(
                            trials=len(seq),
                            candidate_eligible=sum(a.get("gold_eligible", False) for a in seq),
                            exact=sum(a.get("exact", False) for a in seq),
                            exact_unique=sum(
                                a.get("exact", False) and a.get("ties") == 1 for a in seq
                            ),
                            truth_top=sum(a.get("truth_top", False) for a in seq),
                            at_least_8=sum(a.get("overlap", 0) >= 8 for a in seq),
                            beats_all_originals=sum(
                                a.get("gold_eligible", False)
                                and a["background"]["records_ge"] == 0
                                for a in seq
                            ),
                        )
                out[label] = by
    return out


def run(paths, base, path, folder):
    models = Model(paths)
    cases = list(plans(paths[0], path))
    assert len(cases) == 192
    tmp = Path(folder)
    calculate(tmp, models, ((str(i), w) for i, (_, w, _) in enumerate(cases)))
    _, _, stat, _, _ = open_files(tmp)
    sz, _, full, dist, _ = open_files(base)
    backgrounds = standard(sz, full, dist)
    rows = []
    for j, (meta, w, target) in enumerate(cases):
        picks = {}
        for name, vs in (
            ("straight", [0]),
            ("free", list(range(DRIFT, len(ROUTES)))),
            ("specified", [meta["correct_route"]]),
        ):
            picks[name] = {}
            for speech in (0, 1):
                updated = int(name != "straight" and meta["correct_route"] > 0)
                ref = int(name == "free" or updated)
                picks[name]["speech" if speech else "raw"] = locate(
                    stat[j], meta, w, vs, speech, backgrounds[ref * 2 + speech], models
                )
        rows.append(dict(**meta, signal=models.explain(target), picks=picks))
    return dict(
        note="Every row concerns a temporary artificial insertion. Supplied text remains in the specified order except in shuffled controls. Exact means the 15 planted positions were recovered, also for shuffled items. Ties favor earlier positions, then route. Background compares the planted-location score with best scores in unmodified text. For drift, the background uses a maximum over all 28 changes, including for the supplied route if it is a changed route. The specified rule is an oracle when damage has occurred.",
        sha256=AUTHORED,
        summary=summarize(rows),
        rows=rows,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:3], *sys.argv[3:6]), sys.argv[6])
