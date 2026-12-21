"""Reader materials without labels or omissions. Keep packet contents private until review."""

from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
import sys
from number_lookup import write
from read_screen import load
from stride_controls import plans, key
from stride_model import study, pos, Model, HERE, CUE, source_language, LANG


def arrange(u, seed, keep):
    # Fixed alternative retains cues, conjunctions and article roles.
    by = defaultdict(list)
    for i, t in enumerate(u):
        if keep and t in CUE:
            continue
        v = t[1:] if t.startswith("و") else t
        by[(t.startswith("و"), v.startswith("ال")) if keep else ()].append(i)
    order = list(range(len(u)))
    for a in by.values():
        b = sorted(a, key=lambda j: key("stride-alt", seed, j))
        # If a group could have changed but did not, rotate one place.
        if len(set(u[i] for i in a)) > 1 and [u[i] for i in a] == [u[i] for i in b]:
            b = b[1:] + b[:1]
        for j, k in zip(a, b):
            order[j] = k
    return order


def prepare(paths, report, out):
    chosen = load(report)["chosen"]
    need = {r["pin"] for r in chosen}
    docs = {b.k: b for b in study(paths[0]) if b.k in need}
    model = Model(paths)
    items = []

    def add(page, label, name, uid, k, idx, u, extra=None):
        assert len(u) == 15
        tags = key("route-blind", name, label, uid)[:7].upper()
        items.append(
            dict(
                uid=tags,
                page=page,
                kind=label,
                screen=name,
                key=uid,
                pin=k,
                positions=[j + 1 for j in idx],
                text=" ".join(u),
                **model.explain(u),
                details=extra,
            )
        )

    for j, rec in enumerate(chosen):
        k = rec["pin"]
        b = docs[k]
        name = rec["kind"]
        idx = pos(rec["route"], rec["start"] - 1)
        u = b.take(idx)
        assert rec["sum_micro"] == model.evaluate(u)
        assert LANG[source_language(b.w[idx[0] : idx[-1] + 1])] == rec["language"]
        add(1, name, name, j, k, idx, u)
        if rec["route"] != 0:
            continue
        for page, keep in ((2, True), (3, False)):
            order = arrange(u, j, keep)
            ii = [idx[t] for t in order]
            add(
                page,
                "function_fixed" if keep else "permuted",
                name,
                j,
                k,
                ii,
                b.take(ii),
                dict(changed=sum(x != y for x, y in zip(u, b.take(ii)))),
            )
        if idx[-1] + 105 < len(b.w):
            q = [v + 105 for v in idx]
            add(2, "next", name, j, k, q, b.take(q))
        shift = 1 if idx[-1] + 1 < len(b.w) else -1
        if idx[0] + shift >= 0:
            q = [v + shift for v in idx]
            add(3, "neighbor", name, j, k, q, b.take(q))
    used = Counter()
    for src, w, t in plans(paths[0], HERE / "stride-authored.tsv"):
        code = src["language"]
        label = "uninterrupted" if src["kind"] == "source" else "authored"
        if src["change"] != "intact":
            continue
        ix = (code, label)
        n = used[ix]
        used[ix] += 1
        if n >= 6:
            continue
        page = n % 3 + 1
        k = src["source"][0] if src["source"] else src["id"]
        first = src["source"][1] - 1 if src["source"] else 0
        add(page, label, code, src["id"], k, list(range(first, first + 15)), t)
    assert len(set(r["uid"] for r in items)) == len(items)
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    write(items, folder / "key.json")
    summary = []
    for i in (1, 2, 3):
        page = sorted(
            (r for r in items if r["page"] == i), key=lambda t: key("stride-order", t["uid"])
        )
        plain = "".join(r["uid"] + "\t" + r["text"] + "\n" for r in page)
        (folder / f"page{i}.tsv").write_text(plain, encoding="utf8")
        summary.append(
            dict(
                n=len(page),
                sha256=sha256(plain.encode()).hexdigest(),
                types=Counter(r["kind"] for r in page),
            )
        )
    return dict(
        note="No labels, document names, positions, anticipated translations or scores supplied. The real examples and new controls are selected without regard to rank. IDs are stable for repeat attempts.",
        pages=summary,
    )


if __name__ == "__main__":
    write(prepare(sys.argv[1:3], sys.argv[3], sys.argv[4]), sys.argv[5])
