"""One change of author after failure. Keep partial chains, and never repair one."""

import sys
from collections import Counter, defaultdict
from pathlib import Path

from across import source_map, tag, vocab, write
from exchange import read
from links import ARMS, readpart, units


def complete(first, pool, d, offset):
    seq = first.copy()
    while len(seq) < 8:
        slot = len(seq) % 2
        amount = (
            None
            if len(seq) == len(first) and offset is None
            else d + (offset if len(seq) == len(first) else 0)
        )
        t = seq[-1]
        z = next(
            (
                u[slot]
                for _, u in pool
                if u[slot][0] > t[0] and (amount is None or (u[slot][3] - t[-1] - amount) % 19 == 0)
            ),
            None,
        )
        if z is None:
            break
        seq.append(z)
    return seq


def run(raw, out, priv):
    pool, _ = units(raw, *vocab(raw))
    seqs = defaultdict(list)
    for row in read(out, "next-positions"):
        g = row["group"]
        k = row["kind"]
        if not g.startswith("consequence-BB") or k == "order":
            continue
        seqs[g, k].append((row["work"], *[int(row[t]) for t in ("start", "end", "entry", "exit")]))
    assert len(seqs) == 9
    src = source_map(raw, {u[0][0] for q in pool.values() for j, u in q})
    stats = []
    detail = []
    local = []
    memo = {}

    def show(idxs):
        return " ".join(src[q][2][t - 1] for q, t in idxs)

    def signature(seq):
        return tag(show(seq))

    for (g, k), first in sorted(seqs.items()):
        for d in list(range(19)) + [None]:
            path = complete(first, pool["consequence", "BH"], ARMS[k], d)
            label = "order" if d is None else str(d)
            full = len(path) == 8
            t = len(first)
            end = len(path) // 2 * 2
            frag = []
            if end > t:
                start = 2 if t == 4 else 4
                frag = sum((readpart(e) for e in path[start:end]), [])
            code = ""
            if d in (0, 1, None):
                for h, part in enumerate(path[t:], t + 1):
                    detail.append([g, k, label, h, *part])
                if frag:
                    code = signature(frag)
                    memo.setdefault(code, frag)
                local.append([g, k, label, " | ".join(show(readpart(e)) for e in path[t:])])
            stats.append([g, k, label, len(first), len(path), int(full), int(end > t), code])
    write(out, "handoff-counts", "group arm offset old new complete readable_length hash", stats)
    write(out, "handoff-additions", "group arm offset step work start end entry exit", detail)
    write(priv, "hand-additions", "group arm offset text", local)
    cards = {}
    for h, frag in sorted(memo.items()):
        mix = [pair for i, pair in sorted(enumerate(frag), key=lambda e: tag(f"mix/{h}/{e[0]}"))]
        p, i = frag[0]
        a = min(i, len(src[p][1]) - len(frag) + 1)
        assert a > 0
        original = [(p, z) for z in range(a, a + len(frag))]
        cards[h[:10]] = {"read": frag, "random": mix, "prose": original}
    # Assign each distinct reading and control once even when two unbroken
    # comparisons are identical. Keep alternatives of a given row apart.
    already = {}
    table = []
    payload = []
    for j, (code, modes) in enumerate(sorted(cards.items())):
        for i, kind in enumerate(sorted(modes, key=lambda label: tag(code + "/" + label))):
            seq = modes[kind]
            h = signature(seq)
            if h not in already:
                packet = (i + j) % 3 + 1
                ident = tag("handoff/" + h)[:8]
                already[h] = ident
                payload.append(
                    [
                        ident,
                        packet,
                        code,
                        kind,
                        seq[0][0],
                        " ".join(f"{p}.{n}" for p, n in seq),
                        h,
                        show(seq),
                    ]
                )
            table.append([signature(modes["read"]), kind, already[h]])
    assert len({x[0] for x in payload}) == len(payload)
    write(
        out, "handoff-key", "id packet group kind work refs sha256", sorted(r[:-1] for r in payload)
    )
    write(out, "handoff-map", "hash kind id", table)
    write(priv, "handoff-all", "id text", sorted([r[0], r[-1]] for r in payload))
    for k in range(1, 4):
        for panel in (1, 2):
            z = sorted(
                (row for row in payload if row[1] == k),
                key=lambda row: tag(f"{k}/{panel}/{row[0]}"),
            )
            (priv / f"handoff-{k}-{panel}.txt").write_text("".join(f"{r[0]} {r[-1]}\n" for r in z))
    print(Counter((r[2], r[3], r[4]) for r in stats if r[2] in ("0", "1", "order")))
    print(
        len(cards), "distinct assemblies", len(payload), "items", Counter(row[1] for row in payload)
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
