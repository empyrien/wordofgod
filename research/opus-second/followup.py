"""Secondary, descriptive reading only. See followup.md for the selection criteria."""
import argparse
from collections import Counter
from pathlib import Path
import sys

import packet
import study
from corpus import digest, read_json, write_json, write
from rule import Shapes, options, rng
from two_paths import two

TAG = "all-nine-and-one"


def sample(run, checked):
    lexical = read_json(checked / "lexical.json")
    ordinary = [read_json(run.out / "real/passages.json")] + [
        read_json(study.control_folder(run.out, i) / "passages.json") for i in range(99)]
    limited = [m["first_passages"] for m in [lexical["real"]] + lexical["controls"]]

    def record(h):
        return h["paragraph"], h["run"]["start"], tuple(h["run"]["words"])

    def group(h):
        return h["author"], h["language"]

    def measure(a, b, map_number, number):
        r, s = a["run"], b["run"]
        return (abs(len(r["words"]) - len(s["words"])), abs(sum(r["changed"]) - sum(s["changed"])),
                digest(TAG, "match", number, map_number, b["paragraph"], s["start"]))

    used = set()
    out = []
    number = 0
    for restricted, source in enumerate([ordinary, limited]):
        goals = [h for h in source[0] if not h["doubt"] and (restricted or h["author"] == "BH")]
        assert len(goals) == (1 if restricted else 9)
        used.update(record(h) for h in goals)
        for goal in goals:
            number += 1
            out.append((number, restricted, 0, goal))
            candidates = [(n, other) for n, matches in enumerate(source[1:], 1) for other in matches
                          if not other["doubt"] and group(goal) == group(other)]
            count = 0
            for n, other in sorted(candidates, key=lambda z: measure(goal, z[1], z[0], number)):
                if record(other) in used:
                    continue
                used.add(record(other))
                out.append((number, restricted, n, other))
                count += 1
                if count == (3 if restricted else 1):
                    break
    return out


def ordinary(panel, blocked, number, item):
    """All eligible starts are equally likely within the selected family."""
    size = len(item["run"]["words"])
    for f, label in sorted(enumerate(panel.labels), key=lambda x: digest(TAG, "family", number, x[1])):
        if label in blocked:
            continue
        rooms = []
        for p in panel.paragraphs(f):
            row = panel.records[panel.record[p]]
            n = panel.end[p] - panel.start[p] - size - 8 + 1
            if row[2:4] == [item["author"], item["language"]] and n > 0:
                rooms.append((p, n))
        if not rooms:
            continue
        blocked.add(label)
        draw = rng(TAG, "window", number, label).randrange(sum(n for p, n in rooms))
        for p, n in rooms:
            if draw < n:
                word = panel.start[p] + draw
                right = word + size
                return dict(target=number, restricted=0, pairing=0, kind="genuine", paragraph=p, first=word,
                            words=list(panel.words[word:right]), changed=[0] * size, score=None,
                            next=dict(words=list(panel.words[right:right + 8]), changed=[0] * 8))
            draw -= n


def build(run, checked, out):
    if out.exists():
        raise SystemExit(f"Use an unused destination, not {out}")
    run.freeze()
    lab = study.Lab(run)
    panel = lab.panels["searched"]
    shown = packet.Shown(lab, panel)
    shapes = [Shapes()] + study.pairings(run)
    selected = sample(run, checked)
    blocked = {r["family"] for _, _, _, r in selected}
    cards = []
    for number, limited, pairing, entry in selected:
        p, r = entry["paragraph"], entry["run"]
        card = dict(target=number, restricted=limited, pairing=pairing,
                    kind="invented" if pairing else "real", paragraph=p, first=panel.start[p] + r["start"],
                    words=r["words"], changed=r["changed"], score=r["score"])
        cards.append((card, entry))
    for number, _, pairing, entry in selected:
        if not pairing:
            extra = ordinary(panel, blocked, number, entry)
            if extra:
                cards.append((extra, None))
    named = {}
    for n, (s, _) in enumerate(cards, 1):
        s["name"], s["whole_run"] = f"F{n:02d}", False
        named[s["name"]] = s
    for s, entry in cards:
        p, i = s["paragraph"], s["first"]
        family = panel.family[panel.record[p]]
        s["family"] = panel.labels[family]
        s["from"] = panel.place(i)
        s["to"] = panel.place(i + len(s["words"]) - 1)
        s["author"], s["language"] = panel.records[panel.record[p]][2:4]
        pairing = study.Pairing(lab, shapes[s["pairing"]])
        if s["restricted"]:
            pairing.twins = [(v[0], ()) if v and v[0] else None for v in pairing.twins]
            pairing.edge = {k for k in pairing.edge if pairing.twins[k]}
        words = s["words"]
        typed = list(panel.words[i:i + len(words)])
        tokens = shown.tokens(i, words)
        with pairing.reading(panel, family):
            s["orders"], s["other_orders"] = packet.orders(lab, words, tokens, s["name"])
            if entry is not None:
                s["next"] = study.onward(lab, pairing, panel, p, entry["run"])
                if not s["restricted"]:
                    assert s["next"] == entry["next"]
                winners = two(options(typed, pairing.twins, lab.small), lab.ref.s, lab.names)
                assert winners[0]["words"] == words and winners[0]["score"] == s["score"]
                if len(winners) > 1:
                    other = winners[1]
                    s["next_best"] = dict(normalized=" ".join(lab.names[w] for w in other["words"]),
                                          text=" ".join(shown.tokens(i, other["words"])),
                                          score=other["score"], gap=(s["score"] - other["score"]) / 1e6)
        s["readable"] = len(s["orders"]) == 3
        s["typed"] = " ".join(lab.names[w] for w in typed)
        s["normalized"] = " ".join(lab.names[w] for w in words)
        s["elsewhere"] = packet.known_runs(lab, panel, family, words)
        s["raw"] = lab.raw(panel, i, len(words))
        if "words" in s["next"]:
            continuation = s["next"]["words"]
            s["next"]["text"] = " ".join(shown.tokens(i + len(words), continuation, joined=True))
            s["next"]["normalized"] = " ".join(lab.names[w] for w in continuation)
    folder = out / "packet"
    keys = {}
    for reader in ("1", "2"):
        rows = sorted((digest(TAG, "order", reader, name, k), digest(TAG, "id", reader, name, k)[:8],
                       order["text"], name, k) for name, q in named.items() for k, order in enumerate(q["orders"]))
        keys[reader] = {token: [name, k] for _, token, _, name, k in rows}
        assert len(keys[reader]) == len(rows)
        text = packet.sheet(packet.FIRST, [[token, words, "", "", "", ""] for _, token, words, _, _ in rows])
        write(folder / f"reader-{reader}.tsv", text)
    write(folder / "instructions.md", packet.INSTRUCTIONS)
    write_json(folder / "key/items.json", keys)
    write_json(folder / "key/sets.json", list(named.values()))
    write_json(out / "frozen.json", dict(followup=TAG, plan=dict(genuine_least=8), source=read_json(run.out / "frozen.json")))
    print(dict(Counter(q["kind"] for q in named.values())))


def go_on(base, sets, result):
    """Separate genuine, ordinary-rule and restricted-rule continuations."""
    folder = base / "packet/next"
    keys, missing = {"1": {}, "2": {}}, {}
    lines = {"1": [], "2": []}

    def pool(name):
        q = sets[name]
        return q["kind"] == "genuine", q["restricted"]

    for name in sorted(sets):
        if not result[name]["reads"]:
            continue
        q = sets[name]
        if "text" not in q["next"]:
            missing[name] = q["next"]["missing"]
            continue
        seen = {q["next"]["text"]}
        alternatives = []
        for other in sorted(sets, key=lambda x: digest(TAG, "other", name, x)):
            following = sets[other]["next"].get("text")
            if pool(other) == pool(name) and following and following not in seen:
                seen.add(following)
                alternatives.append(other)
            if len(alternatives) == 2:
                break
        if len(alternatives) < 2:
            missing[name] = "fewer than two distinct alternative continuations in this pool"
            continue
        for r in keys:
            options_ = sorted([name] + alternatives, key=lambda x: digest(TAG, "choice", r, name, x))
            uid = digest(TAG, "next", r, name)[:8]
            assert uid not in keys[r]
            keys[r][uid] = dict(set=name, right="ABC"[options_.index(name)], options=options_)
            row = [uid, q["orders"][0]["text"]] + [sets[x]["next"]["text"] for x in options_] + ["", "", ""]
            lines[r].append((digest(TAG, "placement", r, name), row))
    for r in keys:
        write(folder / f"reader-{r}.tsv", packet.sheet(packet.NEXT, [line for _, line in sorted(lines[r])]))
    write(folder / "instructions.md", packet.GO_ON)
    write_json(folder / "key.json", dict(items=keys, missing=missing))


def main():
    if sys.argv[1:2] in (["judge"], ["verdict"]):
        packet.go_on = go_on
        packet.main()
        return
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("checks", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    build(study.Run(a.run), a.checks, a.destination)


if __name__ == "__main__":
    main()
