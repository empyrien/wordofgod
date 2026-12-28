"""Verify source forms, disjoint assignments, masked prompts and saved grades."""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from blind import nums, results, rubric
from sample_texts import source_map, table, tag, write
from overlaps import measure


def audit_packet(out, private, name):
    instructions = rubric(name)
    keys = table(out, name + "-key")
    cards = {r["id"]: r["text"] for r in table(private, name + "-local")}
    assert len(keys) == len(cards) == len({r["id"] for r in keys})
    piles = defaultdict(set)
    by_id = {}
    for k in keys:
        code = k["id"]
        assert tag(cards[code]) == k["sha256"]
        by_id[code] = k
        piles[k["pile"]].add(code)
    for ids in piles.values():
        assert len(ids) == len({by_id[i]["group"] for i in ids})
    tasks = {r["name"]: r for r in table(out, name + "-tasks")}
    sessions = {r["packet"]: r for r in table(out, name + "-sessions")}
    assert len(tasks) == len(piles) * 2 and tasks.keys() <= sessions.keys()
    expected = {}
    for packet, t in tasks.items():
        text = (private / (packet + ".txt")).read_text()
        assert text.startswith(instructions + "\n")
        assert tag(text) == t["sha256"] == sessions[packet]["prompt"]
        ids = []
        for line in text.removeprefix(instructions + "\n").splitlines():
            code, shown = line.split(" ", 1)
            ids.append(code)
            assert cards[code] == shown
            expected[code, t["panel"]] = packet
        assert len(ids) == int(t["rows"]) and set(ids) == piles[t["pile"]]
    assert len(expected) == len(keys) * 2
    batches = defaultdict(set)
    for g in table(out, name + "-grades"):
        packet = g["packet"]
        source = expected.pop((g["id"], g["panel"]))
        assert packet in (source, source + "-extra")
        receipt = sessions[packet]
        assert receipt["stop"] == "end_turn" and receipt["error"] == "0"
        assert receipt["model"] == "claude-opus-5-6"
        assert re.fullmatch("[0-9a-f]{64}", g["digest"])
        assert re.fullmatch("[0-9a-f]{64}", receipt["answer"])
        assert 0 <= int(g["score"]) <= 3
        batches[packet].add(g["id"])
    assert not expected
    for extra in sessions.keys() - tasks.keys():
        assert extra.endswith("-extra")
        base = extra.removesuffix("-extra")
        original = (private / (base + ".txt")).read_text().removeprefix(instructions + "\n")
        lines = [x for x in original.splitlines() if x.split(" ", 1)[0] in batches[extra]]
        assert tag(instructions + "\n" + "\n".join(lines) + "\n") == sessions[extra]["prompt"]
    return list(results(out, name).values())


def paired(rows, base, comparison):
    by = {(r["item"], r["arm"]): r for r in rows}
    for (item, arm), row in by.items():
        if arm != comparison:
            continue
        assert sorted(nums(row["positions"])) == sorted(nums(by[item, base]["positions"]))


def gradebase(study):
    return "edit" if study.startswith("opening") or study == "five" else "main"


def run(raw, out, private):
    stages = sorted(p.name.removesuffix("-key.csv") for p in out.glob("*-key.csv"))
    tallies = []
    duplicates = defaultdict(list)
    seen = set()
    targets = []
    all_rows = {}
    sources = source_map(raw, {r["pin"] for stage in stages for r in table(out, stage + "-key")})
    for stage in stages:
        rows = audit_packet(out, private, stage)
        arms = defaultdict(list)
        for r in rows:
            pin = r["pin"]
            pos = nums(r["positions"])
            assert min(pos) >= 1 and len(set(pos)) == len(pos)
            assert tag(" ".join(sources[pin][2][i - 1] for i in pos)) == r["sha256"]
            arm = r["arm"]
            if arm not in ("random", "scramble", "scrambled", "reverse"):
                assert pos == tuple(sorted(pos))
            if arm == "prose":
                assert pos == tuple(range(pos[0], pos[0] + len(pos)))
            ident = stage, r["id"], arm, pin
            duplicate_key = r["sha256"]
            duplicates[duplicate_key].append((stage, r["id"], r["item"], arm, r["low"]))
            assert r["id"] not in seen
            seen.add(r["id"])
            arms[arm].append(r)
            all_rows[stage, r["item"], arm] = r
            words = tuple(sources[pin][1][i - 1] for i in pos)
            edges = [i for i in range(1, len(pos)) if pos[i] != pos[i - 1] + 1]
            targets.append((ident, words, edges))
        for name in ("random", "scramble", "scrambled", "reverse"):
            paired(rows, gradebase(stage), name)
        for arm, card in sorted(arms.items()):
            tally = Counter(q["low"] for q in card)
            tallies.append(
                [
                    stage,
                    arm,
                    len(card),
                    len({q["sha256"] for q in card}),
                    *[tally[k] for k in range(4)],
                    sum(q["left"] != q["right"] for q in card),
                ]
            )
    measure(raw, out, targets)
    spans = {r["id"]: r for r in table(out, "overlap")}
    detail = []
    continuations = []
    for (stage, item, arm), r in sorted(all_rows.items()):
        cover = spans[r["id"]]
        detail.append(
            [
                stage,
                item,
                arm,
                r["id"],
                r["pin"],
                r["left"],
                r["right"],
                r["low"],
                r["pass"],
                *[
                    cover[k]
                    for k in ("words", "joins", "longest", "longest_across", "unseen_pairs")
                ],
            ]
        )
        if not stage.endswith("long"):
            continue
        short = stage.removesuffix("long") + "short"
        old = all_rows[short, item.split("-")[0] if stage == "foldlong" else item, arm]
        pos = nums(r["positions"])
        start = nums(old["positions"])
        assert pos[: len(start)] == start
        verdict = old["pass"] * r["pass"]
        second = ""
        if stage == "foldlong":
            # The longer deck also contains the following six words with the same method.
            next_row = all_rows[short, item.split("-")[1], arm]
            if arm != "prose":
                assert pos[6:] == nums(next_row["positions"])
            second = next_row["pass"]
        continuations.append(
            [stage, item, arm, old["id"], r["id"], old["low"], r["low"], verdict, second]
        )
    write(out, "paired", "longer item arm first next low_open low_full both second", continuations)
    write(
        out,
        "outcomes",
        "stage item arm id pin panel1 panel2 low joint length joins longest across unseen",
        detail,
    )
    write(out, "counts", "stage arm rows unique zero one two three disagreements", tallies)
    write(
        out,
        "repeat",
        "sha256 n stage id item arm low",
        [
            [s, len(occ), *row]
            for s, occ in sorted(duplicates.items())
            if len(occ) > 1
            for row in occ
        ],
    )
    print(len(seen), "displays,", 2 * len(seen), "saved ratings,", len(duplicates), "texts")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
