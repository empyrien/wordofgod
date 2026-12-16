"""Build temporary distance controls and emit metadata and digests only."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
import sys

from circle_text import conjunctions
from read_streams import family, lang
from stage import normalize
from stride_controls import key, number, selected
from stride_model import study

HERE = Path(__file__).resolve().parent
AUTHORED = "3710568e5bd6431a20a6b169a3ce77f97a0b736ec29455eb6c9b6e1652810ca7"
LANGUAGES = ("ar", "fa")
ORDERS = ("intact", "shuffled", "rotated", "reversed")
CHANGES = ORDERS + ("added", "omitted")


def digest(words):
    return sha256(" ".join(words).encode()).hexdigest()


def excerpts(path):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == AUTHORED
    rows = [line.split("\t") for line in data.decode().splitlines()]
    assert [label for label, _ in rows] == [
        f"{prefix}{i:02d}" for prefix in ("A", "P") for i in range(1, 13)
    ]
    result = defaultdict(list)
    for label, text in rows:
        c = {"A": "ar", "P": "fa"}[label[0]]
        kind = "story" if int(label[1:]) <= 6 else "formal"
        words = conjunctions(normalize(text)).split()
        assert len(words) >= 45
        start = (len(words) - 45) // 2
        result[c].append((f"distance-{label}", kind, tuple(words[start : start + 45]), None))
    return result


def paragraphs(book, language):
    return [
        (a, z)
        for a, z in zip(book.p, book.p[1:])
        if z - a >= 60 and lang(book.w[a:z]) == language
    ]


def reservations(cache):
    taken = {family(book.k) for group in selected(cache).values() for book in group}
    diagnostics = Counter(previous_families=len(taken))
    pools = defaultdict(list)
    for book in study(cache):
        if 700 <= len(book.w) <= 2400:
            c = lang(book.w)
            diagnostics[f"size_eligible_{c}"] += 1
            if c in LANGUAGES:
                pools[c].append(book)

    ordered = {
        c: sorted(pools[c], key=lambda book: key("distance-carrier", book.k)) for c in LANGUAGES
    }
    hosts = defaultdict(list)
    sources = defaultdict(list)
    for target, quota in ((hosts, 24), (sources, 12)):
        for c in LANGUAGES:
            for book in ordered[c]:
                group = family(book.k)
                if group in taken:
                    continue
                eligible = paragraphs(book, c) if target is sources else None
                if eligible == []:
                    diagnostics[f"source_without_eligible_paragraph_{c}"] += 1
                    continue
                target[c].append((book, eligible))
                taken.add(group)
                if len(target[c]) == quota:
                    break
            assert len(target[c]) == quota
    assert len(taken) == diagnostics["previous_families"] + 72
    return hosts, sources, dict(diagnostics)


def reordered(target, uid, change):
    if change == "shuffled":
        order = sorted(
            range(len(target)), key=lambda j: key("distance-shuffle", uid, len(target), j)
        )
        return tuple(target[j] for j in order)
    block = len(target) // 3
    if change == "rotated":
        return target[block:] + target[:block]
    if change == "reversed":
        return tuple(
            word
            for start in range(0, len(target), block)
            for word in reversed(target[start : start + block])
        )
    return target


def build(hosts, sources, authored):
    for c in LANGUAGES:
        items = authored[c].copy()
        for book, eligible in sources[c]:
            a, z = eligible[number("distance-paragraph", book.k) % len(eligible)]
            start = a + 1 + number("distance-excerpt", book.k) % (z - a - 46)
            assert a < start and start + 45 < z
            target = book.take(range(start, start + 45))
            items.append(
                (f"distance-{book.k}", "source", target, [book.k, start + 1, *book.at(start)])
            )
        assert len(items) == len(hosts[c]) == 24
        for (host, _), (uid, kind, full, source) in zip(hosts[c], items):
            # Reserve 50 words at each edge for the intact route and either edit.
            start = 50 + number("distance-offset", host.k) % (len(host.w) - 100 - 44 * 7)
            for length, offset, changes in ((15, 15, ORDERS), (45, 0, CHANGES)):
                base = full[offset : offset + length]
                first = start + 7 * offset
                placement = range(first, first + 7 * length, 7)
                for change in changes:
                    target = reordered(base, uid, change)
                    assert Counter(target) == Counter(base)
                    words = host.w.copy()
                    for p, v in zip(placement, target):
                        words[p] = v
                    steps = [7] * (length - 1)
                    edit = first + 21 * 7 + 4
                    if change == "added":
                        words.insert(edit, host.w[edit - 1])
                        steps[21] = 8
                    elif change == "omitted":
                        words.pop(edit)
                        steps[21] = 6
                    route = tuple(accumulate([first] + steps))
                    assert len(target) == len(route) == length
                    assert tuple(words[i] for i in route) == target
                    assert route[0] >= 50 and len(words) - 1 - route[-1] >= 50
                    meta = dict(
                        id=uid,
                        language=c,
                        kind=kind,
                        source=source,
                        host=host.k,
                        length=length,
                        start=first + 1,
                        change=change,
                        true_steps=steps,
                    )
                    yield meta, words, target


def cases(cache, authored_path):
    """Yield (JSON-serializable metadata, modified host word list, target tuple)."""
    hosts, sources, _ = reservations(cache)
    yield from build(hosts, sources, excerpts(authored_path))


def manifest(cache, authored_path):
    hosts, sources, diagnostics = reservations(cache)
    rows = []
    exceptions = []
    for meta, words, target in build(hosts, sources, excerpts(authored_path)):
        rows.append(dict(meta, host_sha256=digest(words), target_sha256=digest(target)))
        if meta["change"] == "intact" and lang(target) != meta["language"]:
            exceptions.append(
                dict(id=meta["id"], length=meta["length"], language_screen=lang(target))
            )

    assert len(rows) == len({(r["id"], r["length"], r["change"]) for r in rows}) == 480
    assert len({r["id"] for r in rows}) == len({r["host"] for r in rows}) == 48
    assert len({r["source"][0] for r in rows if r["source"]}) == 24
    assert Counter(
        (r["language"], r["kind"]) for r in rows if r["length"] == 45 and r["change"] == "intact"
    ) == {
        (c, kind): count
        for c in LANGUAGES
        for kind, count in (("story", 6), ("formal", 6), ("source", 12))
    }
    return dict(
        plans={
            name: sha256((HERE / name).read_bytes()).hexdigest()
            for name in ("distance-plan.md", "distance-score-plan.md")
        },
        authored_sha256=AUTHORED,
        diagnostics=dict(diagnostics, language_screen_exceptions=exceptions),
        rows=rows,
    )


if __name__ == "__main__":
    cache, authored_path, output = sys.argv[1:]
    payload = manifest(cache, authored_path)
    Path(output).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
