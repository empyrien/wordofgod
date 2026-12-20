"""Post-score check for previously printed context in the research tree.

Use the two PI directories, a complete Git history of this branch, and the archived
guesses. Output text to stdout only. No network access, no alteration to forecasts.
"""

from collections import Counter, defaultdict
from pathlib import Path
from subprocess import check_output, Popen, PIPE
from argparse import ArgumentParser
import gzip
import re
import unicodedata

from ask import j, HOME
from corpus import inv

START = "c3e600a731fbb64af94e7f39467ecd36dc0903d7"
AFTER = "d335bae55f5655822adbc983c56733232885cf19"
REPO = HOME.parents[2]
PREFIX = "research/when-four-hundred/requests/"


def entries():
    changed = (
        check_output(
            ["git", "diff", "--name-only", START, AFTER, "--", "research"], cwd=REPO
        )
        .decode()
        .splitlines()
    )
    assert all(name.startswith(PREFIX) for name in changed)
    raw = check_output(["git", "ls-tree", "-rz", AFTER, "--", "research"], cwd=REPO)
    with Popen(
        ["git", "cat-file", "--batch"], cwd=REPO, stdin=PIPE, stdout=PIPE
    ) as proc:
        for line in raw.split(b"\0"):
            if not line:
                continue
            header, path = line.split(b"\t", 1)
            path = path.decode()
            if path.endswith(".png"):
                continue
            oid = header.split()[-1]
            proc.stdin.write(oid + b"\n")
            proc.stdin.flush()
            got, kind, n = proc.stdout.readline().split()
            assert got == oid and kind == b"blob"
            data = proc.stdout.read(int(n))
            assert proc.stdout.read(1) == b"\n"
            if path.endswith(".gz"):
                data = gzip.decompress(data)
            yield path, data.decode("utf8")
        proc.stdin.close()
        assert proc.wait() == 0


class Letters(dict):
    def __missing__(self, i):
        c = chr(i)
        if unicodedata.category(c).startswith("M") or c in "ـ\u200c\u200d":
            v = None
        elif c in "\r\n":
            v = " | "
        else:
            v = inv.normalize(c) or " "
        self[i] = v
        return v


FOLD = Letters()
U = re.compile(r"\\u([A-Fa-f0-9]{4})")


def text(s):
    if "\\u" in s:
        s = U.sub(lambda m: chr(int(m[1], 16)), s)
    # Line boundaries are never adjacent. Column boundaries can generate
    # false positives, so check hits by eye. A compressed answer is still prose.
    s = re.sub(r"[ -~]+", " ", s)
    if s.isascii():
        return ""
    return (
        " " + " ".join(unicodedata.normalize("NFKC", s).translate(FOLD).split()) + " "
    )


def select(opt):
    by = defaultdict(list)
    for run in ("asking", "pair"):
        p = j.saved_zip(HOME / (run + "-guesses.csv.gz"))
        a = j.saved_zip(HOME / (run + "-answers.csv.gz"))
        for r, t in zip(p, a, strict=True):
            if (
                r["strict"] != "1"
                or r["source"] != "BB"
                or r["test"] not in {"initial", "same", "any"}
            ):
                continue
            by[r["id"]].append(r | t)
    q = []
    for g, k, ps, _ in j.records(opt):
        if k not in by:
            continue
        for r in by.pop(k):
            n, x = map(int, r["at"].split("."))
            w = ps[n]
            assert w[x - 1].startswith(r["actual"])
            pieces = []
            for length in (5, 7, 11):
                size = min(length, len(w))
                start = max(0, min(x - 1 - size // 2, len(w) - size))
                v = " " + " ".join(w[start : start + size]) + " "
                assert text(v) == v
                pieces.append(v)
            q.append(
                (
                    k,
                    r["at"],
                    r["test"],
                    r["actual"] == r["guess"],
                    r["actual"] == r["ordinary"],
                    pieces,
                )
            )
    assert not by and len(q) == 126
    return q


def run(opt):
    questions = select(opt)
    need = {s for _, _, _, _, _, items in questions for s in items}
    found = defaultdict(list)
    sizes = Counter()
    # Search unique phrases by word boundary. Group matching suffixes under
    # the same first several words, including overlapping occurrences.
    variants = defaultdict(set)
    for s in need:
        variants[" ".join(s.split()[:3])].add(s)
    pattern = re.compile(r"(?= (" + "|".join(map(re.escape, sorted(variants))) + r") )")
    for path, s in entries():
        sizes["requests" if path.startswith(PREFIX) else "before"] += 1
        h = text(s)
        if not h:
            continue
        seen = set()
        for m in pattern.finditer(h):
            for v in variants[m[1]]:
                if v not in seen and h.startswith(v, m.start()):
                    seen.add(v)
        for v in seen:
            found[v].append(path)
    print("Sources", dict(sizes))
    counts = Counter()
    kept = defaultdict(Counter)
    for k, at, group, ok, ordinary, phrases in questions:
        matches = []
        for p in phrases:
            files = sorted(
                t for t in found[p] if group != "initial" or not t.startswith(PREFIX)
            )
            if files:
                matches.append((len(p.split()), files))
        counts[(group, ok, matches[-1][0] if matches else 0)] += 1
        if not matches:
            kept[group].update(n=1, hits=int(ok), ordinary=int(ordinary))
        if matches:
            length, files = matches[-1]
            print(k, at, group, int(ok), length, ",".join(files))
    for label, z in sorted(kept.items()):
        print("No match", label, dict(z))
    print("Longest copy or 0")
    for label, n in sorted(counts.items()):
        print(*label, n)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    p = ArgumentParser()
    p.add_argument("base", type=Path)
    p.add_argument("update", type=Path)
    run(p.parse_args())
