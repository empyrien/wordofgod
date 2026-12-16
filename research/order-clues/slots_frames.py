"""Count fixed-slot frames in the normalized streams loaded by nine_frame."""

from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory

from nine_frame import books
from read_streams import family


COLLECTIONS = ("BB", "BH", "AB", "IT")
HERE = Path(__file__).resolve().parent


def encode(stream, words):
    ids = {}
    stream.write(f"{len(words)}\n")
    stream.write(" ".join(str(ids.setdefault(word, len(ids))) for word in words))
    stream.write("\n")


def brute_force(words):
    """Enumerate every start and end directly using sets of the sliced columns."""
    for width in range(4, 13):
        for first in range(len(words) - 6 * width + 1):
            for length in range(6, (len(words) - first) // width + 1):
                stop = first + width * length
                sizes = [len(set(words[first + slot : stop : width])) for slot in range(width)]
                if 2 in sizes or sizes.count(1) < (width + 1) // 2:
                    continue
                if sum(size >= 3 for size in sizes) >= 2:
                    yield (
                        width,
                        first,
                        sum(1 << j for j, size in enumerate(sizes) if size == 1),
                        length,
                    )


def verify(engine):
    rng = random.Random(181)
    samples = [[], [0] * 81]
    for width in range(4, 13):
        for _ in range(9):
            fixed = sorted(rng.sample(range(width), (width + 1) // 2))
            rows = rng.randrange(6, 13)
            prefix = [rng.randrange(5) for _ in range(rng.randrange(width))]
            suffix = [rng.randrange(5) for _ in range(rng.randrange(1, width))]
            words = (
                prefix
                + [
                    slot if slot in fixed else (row % 2 if row < 6 else row % 5)
                    for row in range(rows)
                    for slot in range(width)
                ]
                + suffix
            )
            samples.append(words)
    # Exact boundary: the first six rows have an exactly-two-valued column.
    samples.append(
        [x for i in range(7) for x in (99, 98, i % 3, 97, i % 5, i if i == 6 else i % 2)]
    )
    expected = {
        (book, *window) for book, words in enumerate(samples) for window in brute_force(words)
    }
    from io import StringIO

    stream = StringIO()
    for words in samples:
        encode(stream, words)
    lines = subprocess.run(
        [engine], input=stream.getvalue(), text=True, check=True, stdout=subprocess.PIPE
    ).stdout.splitlines()
    actual = set()
    for line in lines:
        book, width, first, mask, low, high = map(int, line.split())
        for length in range(low, high + 1):
            key = book, width, first, mask, length
            assert key not in actual, key
            actual.add(key)
    assert expected == actual, (sorted(expected - actual)[:5], sorted(actual - expected)[:5])
    assert (len(samples) - 1, 6, 0, 11, 7) in actual
    assert (len(samples) - 1, 6, 0, 11, 6) not in actual
    return dict(books=len(samples), eligible_windows=len(actual))


def overlap_passages(rows):
    passages = 0
    last = {}
    for row in sorted(rows, key=lambda e: (e["pin"], e["first"])):
        pin = row["pin"]
        previous = last.get(pin, 0)
        if row["first"] > previous:
            passages += 1
        last[pin] = max(previous, row["last"])
    return passages


def summarize(windows, maximal):
    return dict(
        windows=sum(e["windows"] for e in windows),
        starts=len({(e["pin"], e["width"], e["first"]) for e in windows}),
        frames=len(maximal),
        overlap_passages=overlap_passages(maximal),
        records=len({e["pin"] for e in windows}),
        families=len({e["family"] for e in windows}),
        max_length=max((e["length"] for e in maximal), default=0),
        max_single_column=max((max(e["distinct"]) for e in maximal), default=0),
    )


def maximal_rows(rows, key):
    # A later start is contained if some earlier eligible start reached its end.
    furthest = {}
    for entry in sorted(rows, key=lambda e: (e["first"], -e["last"])):
        group = key(entry)
        if entry["last"] > furthest.get(group, 0):
            yield entry
            furthest[group] = entry["last"]


def scan(paths, engine, directory):
    # Only eligible interval summaries cross back from the scanner. The input
    # spool preserves bounded RAM without coupling the loader to a subprocess.
    index = []
    volume = {label: dict(records=0, words=0) for label in COLLECTIONS}
    with (directory / "input").open("w+") as source, (directory / "output").open("w+") as sink:
        for pin, words, _ in books(paths):
            index.append(pin)
            stats = volume[pin[:2]]
            stats["records"] += 1
            stats["words"] += len(words)
            encode(source, words)
        source.seek(0)
        subprocess.run([engine], stdin=source, stdout=sink, check=True)
        sink.seek(0)
        hits = defaultdict(list)
        for line in sink:
            book, width, first, mask, low, high = map(int, line.split())
            hits[index[book]].append((width, first, mask, low, high))

    rows = []
    for pin, words, at in books(paths):
        group = family(pin)
        for width, first, mask, low, high in hits.get(pin, ()):
            stop = first + width * high
            slots = [slot + 1 for slot in range(width) if mask & (1 << slot)]
            distinct = [len(set(words[first + j : stop : width])) for j in range(width)]
            rows.append(
                dict(
                    pin=pin,
                    family=group,
                    width=width,
                    first=first + 1,
                    last=stop,
                    start=at(first),
                    end=at(stop - 1),
                    phase=first % width + 1,
                    fixed=slots,
                    variable=[j for j in range(1, width + 1) if j not in slots],
                    length=high,
                    distinct=distinct,
                    windows=high - low + 1,
                    motivating_fixed_words=(
                        width == 6
                        and slots == [1, 2, 5]
                        and [words[first + j - 1] for j in slots] == ["الا", "ان", "قد"]
                    ),
                )
            )
    return volume, rows


def template_key(entry):
    return entry["width"], tuple(entry["fixed"]), entry["phase"]


def aggregate(volume, rows, checks):
    groups = defaultdict(list)
    for row in rows:
        groups[template_key(row)].append(row)
    templates = []
    maximal = []
    for (width, fixed, phase), entries in sorted(groups.items()):
        frames = list(maximal_rows(entries, lambda e: e["pin"]))
        maximal.extend(frames)
        templates.append(
            dict(width=width, fixed=fixed, phase=phase, summary=by_collection(entries, frames))
        )
    six = []
    for fixed in combinations(range(1, 7), 3):
        phases = {}
        for phase in range(1, 7):
            entries = groups.get((6, fixed, phase), [])
            frames = list(maximal_rows(entries, lambda e: e["pin"]))
            phases[str(phase)] = by_collection(entries, frames)
        six.append(
            dict(
                fixed=fixed,
                phases=phases,
                summary=by_collection(
                    [e for e in rows if e["width"] == 6 and tuple(e["fixed"]) == fixed],
                    [e for e in maximal if e["width"] == 6 and tuple(e["fixed"]) == fixed],
                ),
            )
        )
    widths = {}
    for w in range(4, 13):
        widths[str(w)] = {}
        for threshold in (2, 3):
            eligible = [e for e in rows if e["width"] == w and len(e["variable"]) >= threshold]
            phase_maximal = list(maximal_rows(eligible, lambda e: (e["pin"], e["phase"])))
            widths[str(w)][f"at_least_{threshold}_variable"] = by_collection(
                eligible, phase_maximal
            )
    special = [e for e in maximal if e["motivating_fixed_words"]]
    assert [(e["pin"], e["length"]) for e in special] == [("BH00181", 23)], special
    special_starts = [e for e in rows if e["motivating_fixed_words"]]
    assert (special[0]["first"], special[0]["last"]) == (1399, 1536)
    assert (len(special_starts), sum(e["windows"] for e in special_starts)) == (18, 171)
    totals = {}
    for threshold in (2, 3):
        eligible = [e for e in rows if len(e["variable"]) >= threshold]
        alignments = list(maximal_rows(eligible, lambda e: (e["pin"], e["width"], e["phase"])))
        totals[f"at_least_{threshold}_variable"] = by_collection(eligible, alignments)
    return dict(
        checks=checks,
        volume=volume,
        six_word_templates=six,
        widths=widths,
        totals=totals,
        templates_with_hits=templates,
        maximal_frames=sorted(
            maximal,
            key=lambda e: (e["width"], -e["length"], -max(e["distinct"]), e["pin"], e["first"]),
        ),
        motivating_frame=special[0],
    )


def by_collection(entries, frames):
    out = {"all": summarize(entries, frames)}
    for label in COLLECTIONS:
        out[label] = summarize(
            [e for e in entries if e["pin"].startswith(label)],
            [e for e in frames if e["pin"].startswith(label)],
        )
    return out


def main(local, ab, prayers, output):
    with TemporaryDirectory(prefix="slots-frames-") as temp:
        directory = Path(temp)
        engine = directory / "slots-frames"
        subprocess.run(
            ["c++", "-O3", "-std=c++17", str(HERE / "slots_frames.cpp"), "-o", engine], check=True
        )
        checks = verify(engine)
        volume, rows = scan((local, ab, prayers), engine, directory)
    data = aggregate(volume, rows, checks)
    # Compact JSON keeps the many zero-count template/phase cells inexpensive.
    Path(output).write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
