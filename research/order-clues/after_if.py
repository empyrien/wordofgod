"""Can the same local rule link two half-readings without a gap?"""

from collections import Counter
from bisect import bisect_right
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys
import numpy as np
from distance_cases import cases, digest
from distance_model import training, SCALE
from shared_frames import extract
from intact_spans import load as unpack, library, payload
from intact_scores import ORDERS, score
from intact_middle import PERMS, order, windows
from stride_controls import key
from number_lookup import write
from read_screen import load

HERE = Path(__file__).resolve().parent
BOOK = "BH00004"
TAG = ("چه", "از")
SELECT = [1, 13, 33, 46, 58, 70]


def stats(values):
    v = np.asarray(values).ravel()
    return dict(
        n=len(v),
        value=int(v[0]),
        mean=float(v.mean()),
        better=int((v > v[0]).sum()),
        ties=int((v == v[0]).sum()),
        at_least=int((v >= v[0]).sum()),
    )


def grid(model, bits):
    a = [b[-1] for b in bits]
    b = [x[0] for x in bits]
    n = len(a)
    codes = model.codes.matrix(a + b)
    ij = np.arange(n * n)
    d = model.values(codes, ij // n, n + ij % n).reshape(n, n).astype(np.int64)
    h = (np.asarray(a)[:, None] == TAG[0]) | (np.asarray(b)[None, :] == TAG[1])
    return d, h


def eval_orders(d, p):
    return d[p[:, :-1], p[:, 1:]].sum(axis=1)


def half(model, bits):
    d, h = grid(model, bits)
    _, old = score(model, bits)
    assert np.array_equal(old, eval_orders(d, ORDERS))
    z, ok, _ = windows(d, h)
    a, eligible = order(bits, z[1], ok)
    return dict(
        better=int((z[1] > z[1, 0]).sum()),
        ties=int((z[1] == z[1, 0]).sum()),
        score=int(z[1, 0]),
        eligible=bool(ok[0]),
        inherited=h[np.arange(5), np.arange(1, 6)].tolist(),
        alternative=PERMS[a].tolist() if a is not None else None,
        other_eligible=eligible,
    )


def ranks(model, bits):
    assert len(bits) == 12
    d, h = grid(model, bits)
    ret = {}
    for name, g in [("raw", d), ("inherited_neutral", np.where(h, 0, d))]:
        cross = g[:6, 6:]
        q = dict(cross=stats(np.roll(cross, 1, axis=0)), cross_scores=cross.tolist())
        assert q["cross"]["value"] == cross[5, 0]
        for label, p in [("all", ORDERS), ("ends_fixed", PERMS)]:
            a, b = eval_orders(g[:6, :6], p), eval_orders(g[6:, 6:], p)
            both = a[:, None] + b[None, :]
            middle = cross[p[:, -1][:, None], p[:, 0][None, :]]
            q[label] = dict(
                first=stats(a), next=stats(b), two_halves=stats(both), whole=stats(both + middle)
            )
            assert middle[0, 0] == cross[5, 0]
            if label == "ends_fixed":
                assert np.all(middle == cross[5, 0])
        ret[name] = q
    return ret


def material(paths):
    w, starts, nums = next((w, s, n) for k, w, s, n in library(paths, {BOOK}))
    spans = extract(w, starts, 1)[TAG]
    assert len(spans) == 90
    rec = next(
        q for q in unpack("shared-spans.json.gz")["panels"]["1BH"]["records"] if q["pin"] == BOOK
    )
    old = next(q for q in rec["groups"] if tuple(q["tag"]) == TAG)
    bits = [w[a:b] for a, b in spans]
    assert sha256(payload(bits)).hexdigest() == old["digest"]
    assert [list(x) for x in spans] == old["spans"]
    loc = []
    for a, b in spans:
        p = bisect_right(starts, a) - 1
        assert w[a - 1] == TAG[0] and w[b] == TAG[1]
        loc.append([a + 1, b, nums[p], a - starts[p] + 1])
    return bits, loc


def perms(model, seq, start):
    halves = []
    for j in (0, 6):
        sel = half(model, seq[j : j + 6])
        alt = sel["alternative"]
        random = (
            [0]
            + sorted(range(1, 5), key=lambda i: key("after-if", str(start), str(j), str(i)))
            + [5]
        )
        halves.append((alt, random))
    p = list(range(12))
    yield "delivered", p
    yield "exchange", p[:5] + [6, 5] + p[7:]
    yield "reverse", p[:6][::-1] + p[6:][::-1]
    for i, t in enumerate(("other", "shuffle")):
        if all(h[i] is not None for h in halves):
            yield t, halves[0][i] + [x + 6 for x in halves[1][i]]


def prepare(paths, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    model, meta = training(paths[:2])
    old = load(HERE / "distance-model.json")
    assert all(old[k] == v for k, v in meta.items())
    bits, loc = material(paths)
    groups = []
    aliases = {}
    texts = {}
    lookup = {}

    def add(name, n, ids, seq, split=6):
        uid = key("after-if-view", str(name), str(n))[:10].upper()
        flat = [v for b in seq for v in b]
        h = digest(flat)
        code = aliases.setdefault(h, uid)
        texts[code] = " ".join(flat)
        joints = list(accumulate(map(len, seq)))[:-1]
        # Last two full pieces before the dividing line and first two after it.
        bridge = [joints[split - 3] + 1, joints[split + 1]]
        assert sum(map(len, seq[split - 2 : split + 2])) == bridge[1] - bridge[0] + 1
        groups.append(
            dict(
                case=n,
                kind=name,
                uid=uid,
                scored_as=code,
                indices=ids,
                words=len(flat),
                joins=joints,
                sha256=h,
                need=bridge,
                boundary=joints[split - 1],
            )
        )

    for start in SELECT:
        ids = list(range(start, start + 12 + (start == 33)))
        if start == 33:
            add("full", start, ids.copy(), bits[32:45], 7)
            ids.remove(37)
        seq = [bits[i - 1] for i in ids]
        lookup[str(start)] = ranks(model, seq)
        for typ, perm in perms(model, seq, start):
            add(typ, start, [ids[i] for i in perm], [seq[i] for i in perm])
    pos = 0
    for m, _, words in cases(paths[0], HERE / "distance-prose.tsv"):
        if (m["length"], m["change"], m["language"], m["kind"]) != (45, "intact", "fa", "source"):
            continue
        pos += 1
        if pos <= 6:
            continue
        seq = [words[i : i + 3] for i in range(0, 36, 3)]
        ids = list(range(12))
        add("positive", m["id"], [j + 1 for j in ids], seq)
        ids[5], ids[6] = ids[6], ids[5]
        add("moved", m["id"], [j + 1 for j in ids], [seq[j] for j in ids])
    assert pos == 12
    all_starts = [dict(start=j + 1, **half(model, bits[j : j + 6])) for j in range(85)]
    target = bits[32:36] + bits[37:39]
    winner = load(HERE / "intrusion.json")["panels"]["1BH"]["winners"][0]
    assert winner["pin"] == BOOK and winner["first"] == 33 and winner["omit"] == 5
    assert half(model, target)["score"] == winner["scores"][3]["score"]
    assert len({q["uid"] for q in groups}) == len(groups)
    checks = {}
    for u in "ab":
        ids = sorted(texts, key=lambda v: key("after-if-sheets", u, v))
        stream = "".join(v + "\t" + texts[v] + "\n" for v in ids).encode()
        (folder / (u + ".tsv")).write_bytes(stream)
        checks[u] = sha256(stream).hexdigest()
    return dict(
        positions=loc,
        anchor=TAG,
        scale=SCALE,
        window_scale=24 * SCALE,
        ranks=lookup,
        windows=all_starts,
        full_target=half(model, target),
        sheet=checks,
        n=len(groups),
        unique=len(texts),
        rows=groups,
    )


def analyze(folder, manifest, old=None):
    folder = Path(folder)
    m = load(manifest)
    judgments = {}
    for t in "ab":
        data = (folder / (t + ".tsv")).read_bytes()
        assert sha256(data).hexdigest() == m["sheet"][t]
        ids = dict(s.split("\t") for s in data.decode().splitlines())
        if old is None:
            votes = {}
            for line in (folder / (t + "-votes.tsv")).read_text(encoding="utf8").splitlines():
                u, grade, l, r, gloss, problem = line.split("\t")
                assert u not in votes
                votes[u] = dict(
                    q=int(grade), start=int(l), end=int(r), gloss=gloss, issue=problem
                )
        else:
            votes = old["votes"][t]
        assert set(votes) == set(ids) == {row["scored_as"] for row in m["rows"]}
        for row in m["rows"]:
            u = row["scored_as"]
            assert digest(ids[u].split()) == row["sha256"]
            r = votes[u]
            assert r["q"] in range(4)
            if r["q"] < 2:
                assert r["start"] == r["end"] == 0
            else:
                assert 1 <= r["start"] < r["end"] <= row["words"], (u, r)
        judgments[t] = votes
    reports = []
    summary = {}
    for row in m["rows"]:
        u = row["scored_as"]
        a, b = [judgments[t][u] for t in "ab"]
        start = max(a["start"], b["start"])
        end = min(a["end"], b["end"])
        shared = [x for x in row["joins"] if start <= x < end]
        enough = bool(start and start <= row["need"][0] and end >= row["need"][1])
        reports.append(
            dict(
                uid=row["uid"],
                kind=row["kind"],
                case=row["case"],
                overlap=[start, end] if end > start else None,
                shared=shared,
                middle=enough,
            )
        )
        name = ("selected_" if row["case"] == 33 else "") + row["kind"]
        summary.setdefault(name, Counter()).update(
            n=1,
            middle=int(enough),
            any3=int(len(shared) >= 3),
            crosses=int(row["boundary"] in shared),
            one=int(bool(shared)),
        )
    out = dict(votes=judgments, overlap=reports, summary=summary)
    if old is not None:
        assert old == out
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        analyze(*sys.argv[2:4], load(sys.argv[4]))
    elif sys.argv[1] == "--rate":
        write(analyze(*sys.argv[2:4]), sys.argv[4])
    else:
        write(prepare(sys.argv[1:4], sys.argv[4]), sys.argv[5])
