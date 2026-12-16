"""Construct four-way comparisons without marking the natural reading."""

from pathlib import Path
from hashlib import sha256
import sys
from stride_controls import key
from stage import read
from circle_text import conjunctions
from number_lookup import write

PIN = "BH00181"
START = 1399
N = 23
SLOPES = (0, 1, -1, 2)
LETTERS = "ABCD"


def grid(cache):
    paras = {i: conjunctions(t).split() for k, i, t in read(cache) if k == PIN}
    assert sum(len(t) for i, t in paras.items() if i < 22) == START - 1
    words = paras[22]
    g = [words[i : i + 6] for i in range(0, N * 6, 6)]
    assert len(g) == N and all(
        [v[0], v[1], v[4]] == ["الا", "ان", "قد"] and v[5].startswith("است") for v in g
    )
    assert words[N * 6 : N * 6 + 8] == "الا ان حمامة الثاء بايات الحزن قد استنقر".split()
    return g, paras


def diagonal(g, r, s):
    return [g[(r + s * (j - 2)) % N][j] for j in range(6)]


def offsets(r, s):
    return [START + 6 * ((r + s * (j - 2)) % N) + j for j in range(6)]


def items(g, reader):
    letters = range(N)
    for r in sorted(letters, key=lambda j: key("slope-order", reader, j)):
        uid = key("slope-id", reader, r)[:8].upper()
        order = sorted(SLOPES, key=lambda s: key("slope-shuffle", reader, r, s))
        options = [diagonal(g, r, s) for s in order]
        assert all(x[2] == g[r][2] for x in options)
        assert len({tuple(x) for x in options}) == 4
        yield uid, r + 1, order, options


def prepare(cache, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    g, p = grid(cache)
    packets = {}
    for reader in "ab":
        lines = []
        records = []
        for uid, subject, order, options in items(g, reader):
            lines.append(
                uid
                + "\t"
                + "\t".join(k + " " + " ".join(t) for k, t in zip(LETTERS, options))
                + "\n"
            )
            records.append(dict(uid=uid, row=subject, slopes=order))
        data = "".join(lines).encode("utf-8")
        (folder / (reader + "-questions.tsv")).write_bytes(data)
        packets[reader] = dict(sha256=sha256(data).hexdigest(), rows=records)
    return dict(
        pin=PIN,
        first_word=START,
        rows=N,
        note="Within a 23-row matrix the first variable comes from row r and the other two from r+s and r+3s, modulo 23. Offset zero is the source pairing. Positions count from one.",
        packets=packets,
    )


if __name__ == "__main__":
    write(prepare(*sys.argv[1:3]), sys.argv[3])
