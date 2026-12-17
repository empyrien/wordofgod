"""Run the frozen machine and produce the masked first-cycle sheets."""

from pathlib import Path
from hashlib import sha256
import numpy as np
import json
import sys
import random
from states import (
    PRIOR,
    KEY,
    ROLES,
    HASHES,
    fold,
    key,
    digest,
    records,
    read,
    follow,
    panel,
    index,
    land,
    versions,
    words,
    write,
)
from distance_model import training
from intact_spans import save


def score(model, w, programs):
    a = model.codes.matrix(w)
    p = np.asarray(programs, dtype=np.int32) - 1
    assert p.min() >= 0 and p.max() < len(a)
    z = model.values(a, p[:, :-1].ravel(), p[:, 1:].ravel()).reshape(-1, 17)
    return np.column_stack([z[:, :8].sum(axis=1), z[:, 8:].sum(axis=1)])


def ranks(a):
    return {
        name: dict(
            original=int(a[0]),
            median=int(np.median(b)),
            rank=1 + int((b >= a[0]).sum()),
            ties=int((b == a[0]).sum()),
        )
        for name, b in zip(("orders", "partitions"), (a[1:200], a[200:399]))
    }


def panel_results(a):
    return dict(
        count=len(a),
        sum=ranks(a.sum(axis=0)),
        peak=ranks(a.max(axis=0)),
        pairs={
            name: [
                int((a[:, 0] > b).sum()),
                int((a[:, 0] == b).sum()),
                int((a[:, 0] < b).sum()),
            ]
            for name, b in zip(("any", "scramble"), (a[:, 399], a[:, 400]))
        },
    )


def sheets(loc, text, root, out, shift, tag):
    # Latin rotation puts versions of each case in different packets.
    rng = random.Random(69398 + shift)
    cases = sorted(loc)
    rng.shuffle(cases)
    slots = list(ROLES)
    rng.shuffle(slots)
    layout = []
    for j in range(4):
        lines = []
        mapping = {}
        for i, k in enumerate(cases):
            role = slots[(j + i) % 4]
            p = loc[k][role][shift : shift + 9]
            ident = f"{tag}{rng.randrange(10**6, 10**7)}"
            assert ident not in mapping and len(p) == 9
            mapping[ident] = [k, role]
            lines.append(ident + "\t" + words(text[k], p) + "\n")
        rng.shuffle(lines)
        data = "".join(lines)
        (root / f"{tag}{j}.tsv").write_text(data)
        layout.append(dict(sha256=digest(data), codes=mapping))
    write(out / f"{tag}-labels.json", layout)


def go(original, other, out, root):
    assert sha256(Path(other).read_bytes()).hexdigest() == HASHES[1]
    text = records(original)
    controls = panel()
    print(len(text), controls[1], flush=True)
    tests = {}
    rows = {}
    included = []
    pairs = []
    for k, w in text.items():
        p = follow(w)
        ix = index(w)
        assert p == land(ix, KEY)
        rows[k] = [len(w), p]
        if len(w) < 512 or len(p) < 18:
            continue
        programs = [land(ix, r) for r in controls]
        if min(map(len, programs)) < 18:
            continue
        for j in (1, 200):
            assert programs[j] == follow(w, controls[j])
        extra = follow(w, any_hit=True)
        v = versions(p, programs[1])
        assert len(extra) == 18 and v["intact"][-1] <= len(w)
        included.append(k)
        pairs.append(programs + [extra, v["scramble"]])
    save(dict(positions=rows, included=included), out / "locations.json.gz")
    print("eligible", len(included), flush=True)
    model, metadata = training([original, other])
    expected = json.loads((PRIOR / "distance-model.json").read_text())
    assert all(x == expected[n] for n, x in metadata.items())
    print("calibrated", flush=True)
    a = np.array([score(model, text[k], p) for k, p in zip(included, pairs)])
    result = {"programs_sha256": digest(str(controls)), "by_half": [], "choices": {}}
    chosen = {}
    for h in (0, 1):
        pins = [k for k in rows if fold(k) == h]
        ix = [i for i, k in enumerate(included) if fold(k) == h]
        x = a[ix]
        first = sorted(ix, key=lambda i: key(included[i]))[:2]
        top = sorted(
            set(ix) - set(first), key=lambda i: (-a[i, 0, 0], key(included[i]))
        )[:4]
        for i in first + top:
            k = included[i]
            chosen[k] = versions(*pairs[i][:2])
            result["choices"][k] = dict(
                half=h,
                reason="hash" if i in first else "score",
                score=int(a[i, 0, 0]),
                positions=chosen[k],
            )
        result["by_half"].append(
            dict(
                records=len(pins),
                words=sum(rows[k][0] for k in pins),
                cycle1=sum(len(rows[k][1]) >= 9 for k in pins),
                cycle2=sum(len(rows[k][1]) == 18 for k in pins),
                long=sum(rows[k][0] >= 512 for k in pins),
                long_full=sum(
                    rows[k][0] >= 512 and len(rows[k][1]) == 18 for k in pins
                ),
                first=panel_results(x[:, :, 0]),
                continuation=panel_results(x[:, :, 1]),
            )
        )
    w = {k: [] for k in chosen}
    for k, n, s in read(original):
        if k in w:
            w[k] += s.split()
    for k in w:
        p = follow(w[k])
        result["choices"][k]["unjoined"] = p
        result["choices"][k]["same_words_unjoined"] = sum(
            w[k][i - 1] == text[k][j - 1] for i, j in zip(p, chosen[k]["key"])
        )
    sheets(chosen, text, root, out, 0, "blind")
    print(result["by_half"], flush=True)
    write(out / "screen.json", result)


if __name__ == "__main__":
    go(sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
