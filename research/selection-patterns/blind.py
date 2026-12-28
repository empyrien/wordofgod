"""Deterministic local packets, label-free except for random identifiers."""

from collections import Counter, defaultdict
from pathlib import Path

from sample_texts import source_map, table, tag, write

RUBRIC = (
    (Path(__file__).resolve().parents[1] / "open-passages" / "continuation.txt").read_text().strip()
)


def string(seq):
    return " ".join(map(str, seq))


def nums(s):
    return tuple(map(int, s.split()))


def shuffled(indices, label):
    return tuple(sorted(indices, key=lambda i: tag(f"shuffle/{label}/{i}")))


def pack(raw, out, private, study, trials, maxrows=10, texts=None):
    """Each trial is (group, item, arm, pin, one-based positions)."""
    groups = defaultdict(list)
    assert trials
    works = {t[3] for t in trials}
    if texts is None:
        texts = source_map(raw, works)
    for t in trials:
        groups[t[0]].append(t)
    size = max(max(map(len, groups.values())), (len(trials) + maxrows - 1) // maxrows)
    piles = [[] for _ in range(size)]
    for g, items in sorted(groups.items(), key=lambda x: (-len(x[1]), tag(f"{study}/{x[0]}"))):
        places = sorted(range(size), key=lambda k: (len(piles[k]), tag(f"{study}/{g}/{k}")))
        for k, trial in zip(places, sorted(items, key=lambda t: tag(f"{study}/{t[1]}/{t[2]}"))):
            piles[k].append(trial)
    rows, index, tasks = [], [], []
    for j, pile in enumerate(piles, 1):
        assert len({t[0] for t in pile}) == len(pile) <= maxrows
        cards = []
        for group, item, arm, pin, pos in pile:
            assert len(pos) == len(set(pos)) and min(pos) > 0
            words = texts[pin][2]
            shown = " ".join(words[i - 1] for i in pos)
            code = tag(f"paired/{study}/{item}/{arm}")[:9]
            assert "\n" not in shown and "\t" not in shown
            rows.append([code, j, group, item, arm, pin, string(pos), tag(shown)])
            cards.append((code, shown))
            index.append((code, shown))
        for panel in (1, 2):
            mixed = sorted(cards, key=lambda v: tag(f"masked/{study}/{panel}/{v[0]}"))
            packet = f"{study}-{j:02}-{panel}"
            body = RUBRIC + "\n" + "".join(f"{key} {s}\n" for key, s in mixed)
            (private / (packet + ".txt")).write_text(body, encoding="utf-8")
            tasks.append([packet, j, panel, len(cards), tag(body)])
    assert len({r[0] for r in rows}) == len(rows)
    write(out, study + "-key", "id pile group item arm pin positions sha256", sorted(rows))
    write(out, study + "-tasks", "name pile panel rows sha256", tasks)
    write(private, study + "-local", "id text", sorted(index))
    print(
        study, len(trials), len(set(q[-1] for q in rows)), len(tasks), Counter(q[4] for q in rows)
    )


def results(out, study):
    graded = defaultdict(dict)
    for row in table(out, study + "-grades"):
        k = row["id"]
        pan = int(row["panel"])
        assert pan in (1, 2) and pan not in graded[k]
        graded[k][pan] = int(row["score"])
    by = {}
    for row in table(out, study + "-key"):
        v = graded[row["id"]]
        assert set(v) == {1, 2}
        row["left"] = v[1]
        row["right"] = v[2]
        row["low"] = min(v.values())
        row["pass"] = int(row["low"] == 3)
        k = row["item"], row["arm"]
        assert k not in by
        by[k] = row
    assert len(graded) == len(by)
    return by
