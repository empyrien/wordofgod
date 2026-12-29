#!/usr/bin/env python3
"""Read one of two alternating voices within a single work. The rule is in plan.md.

Usage: python3 -B study.py RAW OUT
"""
import csv
import hashlib
import json
import random
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from pathlib import Path
from statistics import median

ROUNDS = 8
BLOCK = 4
MIN_ROUND, MAX_ROUND = 7, 40
MAX_PIECE = 10
COMMONEST = 20
MAX_SOURCES, MIN_SOURCES = 36, 24
RESERVE = "4"
SEED = "two-voices-1"
PANELS = ("BH", "BB", "AB")
INPUTS = ("records.csv", "forms.tsv", "forms-index.tsv", "records.tsv")

# Records named in the notes supplied before the plan.
SEEN = set("""
BB00005 BB00019 BB00023 BB00029 BB00149 BB00207 BB00231 BB00381 BB00678
BH00145 BH00273 BH00338 BH00382 BH00435 BH00603 BH00843 BH01112 BH02831
BH03676 BH04088 BH06534 BH08342 BH08663 BH09751 BH10977
""".split())

LIGHT = ("و", "یا", "يا")
ARTICLE = ("ال", "وال")
NOT_TITLES = set("الی الى الا الذی الذي الذى التی التي التى الذین الذين".split())

# (voice, round) for each piece of a block. Voice 0 is read, voice 1 is skipped.
ORDERS = {
    "voice": ((0, 0), (0, 1), (0, 2), (0, 3)),
    "backward": ((0, 3), (0, 2), (0, 1), (0, 0)),
    "shuffled": ((0, 1), (0, 3), (0, 0), (0, 2)),
    "crossing": ((0, 0), (1, 1), (0, 2), (1, 3)),
}
SIDES = ("lead", "answer")

INSTRUCTIONS = """\
Each card has Arabic or Persian words in four pieces, separated by slashes.
Read the pieces in the order given. Do not move, add or change words.
Work alone and use only this deck. A card may begin or end in mid-sentence.

Write one tab-separated line per card:
card, join 1, join 2, join 3, literal reading, unclear words, source if recognized

A join is the point where a slash stands. Mark each one:
C  the two sides belong to one construction or one statement
S  the two sides are only items in a series or repeated pattern
N  the two sides do not connect
U  you cannot decide

For every C, the literal reading should show which words you connected and how.
If a join works only when you supply a word, do not mark C. Name the word instead.
An unusual thought is acceptable. Judge the words on the card, not whether you
expected them. Leave nothing out because it seems awkward.
"""


def stop(message):
    raise SystemExit("study.py: " + message)


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def rank(pin):
    return hashlib.sha256((SEED + pin).encode()).hexdigest()


# Input

def load(raw):
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as f:
        info = {row["pin"]: row for row in csv.DictReader(f)}
    words, first, same = {}, {}, {}
    with open(raw / "forms-index.tsv", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line:
                number, _, word = line.split("\t", 2)
                number = int(number)
                words[number] = word
                same[number] = first.setdefault(word, number)
    texts = {}
    with open(raw / "records.tsv", encoding="utf-8") as f:
        for line in f:
            part = line.split()
            if not part or part[0] != part[1]:
                continue
            pin, count = part[0], int(part[4])
            row = info.get(pin)
            if row is None or row["family"] != pin or row["panel"] not in PANELS:
                continue
            ends = [int(v) for v in part[5:5 + count]]
            total = ends[-1] if ends else 0
            rest = part[5 + count:]
            if len(rest) == total + 1 and int(rest[0]) == total:
                rest = rest[1:]
            if len(rest) != total:
                stop("token count does not match in " + pin)
            texts[pin] = {"ids": [same[int(v)] for v in rest], "ends": ends, "info": row}
    return info, words, first, texts


def forms(raw, wanted, keep):
    """Nonempty paragraphs of the wanted records: written words, or just their number."""
    found = {}
    with open(raw / "forms.tsv", encoding="utf-8") as f:
        for line in f:
            pin, _, rest = line.partition("\t")
            if pin in wanted:
                number, _, rest = rest.rstrip("\r\n").partition("\t")
                tokens = [w for w in rest.split("\t") if w.strip()]
                if tokens:
                    found.setdefault(pin, []).append(
                        (int(number), tokens if keep else len(tokens)))
    return found


def aligned(text, rows):
    at, ends = 0, []
    for _, size in rows:
        at += size
        ends.append(at)
    return ends == sorted({e for e in text["ends"] if e})


# Finding two alternating frames

def once(run):
    seen, again = set(), set()
    for w in run:
        (again if w in seen else seen).add(w)
    return seen - again


def chains(spots):
    chain = [spots[0]]
    for spot in spots[1:]:
        if MIN_ROUND <= spot - chain[-1] <= MAX_ROUND:
            chain.append(spot)
        else:
            yield chain
            chain = [spot]
    yield chain


def alternations(x, rounds):
    """Yield [(position, length), ...] where a word pair and one word take turns."""
    pairs = list(zip(x, x[1:]))
    often = {p for p, n in Counter(pairs).items() if n >= rounds}
    places = {}
    for i, p in enumerate(pairs):
        if p in often:
            places.setdefault(p, []).append(i)
    for pair in sorted(places):
        spots = places[pair]
        for chain in chains(spots):
            if len(chain) < rounds:
                continue
            insides = [once(x[a + 2:b]) - set(pair) for a, b in zip(chain, chain[1:])]
            running, runs = {}, []
            for i, inside in enumerate(insides + [set()]):
                for w in [w for w in running if w not in inside]:
                    start = running.pop(w)
                    if i - start >= rounds - 1:
                        runs.append((start, i, w))
                for w in inside:
                    running.setdefault(w, i)
            for start, end, w in sorted(runs):
                marks = []
                for k in range(start, end):
                    marks.append((chain[k], 2))
                    marks.append((x.index(w, chain[k] + 2, chain[k + 1]), 1))
                marks.append((chain[end], 2))
                # The second frame may already have spoken before the first pair.
                before = bisect_left(spots, chain[start])
                low = max(0, chain[start] - MAX_ROUND, spots[before - 1] + 2 if before else 0)
                for q in range(chain[start] - 1, low - 1, -1):
                    if x[q] == w:
                        marks.insert(0, (q, 1))
                        break
                after = bisect_right(spots, chain[end])
                high = min(len(x), chain[end] + MAX_ROUND,
                           spots[after] if after < len(spots) else len(x))
                for q in range(chain[end] + 2, high):
                    if x[q] == w:
                        marks.append((q, 1))
                        break
                yield marks


def windows(marks, size):
    """Consecutive stretches of markers with at least two words in every gap."""
    start = 0
    for k in range(len(marks) - 1):
        if marks[k + 1][0] - marks[k][0] - marks[k][1] < 2:
            start = k + 1
        elif k + 2 - start >= size:
            yield marks[k + 2 - size:k + 2]


def cut(x, marks, common, light, titles):
    """Grow the frames, then return the sixteen pieces if they meet the plan."""
    spans = [[p + n, q] for (p, n), (q, _) in zip(marks, marks[1:])]
    for side in (0, 1):
        mine = spans[side::2]
        while all(a < b for a, b in mine) and len({x[a] for a, _ in mine}) == 1:
            for s in mine:
                s[0] += 1
        while all(a < b for a, b in mine) and len({x[b - 1] for _, b in mine}) == 1:
            for s in mine:
                s[1] -= 1
    lead = spans[2][0] - spans[1][1]
    answer = spans[1][0] - spans[0][1]
    if lead == 1 and x[spans[1][1]] in common:
        return None
    if answer == 1 and x[spans[0][1]] in common:
        return None
    pieces = [tuple(x[a:b]) for a, b in spans]
    for p in pieces:
        if len(p) > MAX_PIECE or sum(w not in light for w in p) < 2:
            return None
    for side in (0, 1):
        voice = pieces[side::2]
        if len(set(voice)) < len(voice):
            return None
        for block in (voice[:BLOCK], voice[BLOCK:]):
            if len({w for p in block for w in p if w not in light}) < 2 * len(block):
                return None
            if sum(all(w in titles or w in light for w in p) for p in block) > 1:
                return None
    # Intact prose of the same length, just after the stretch or else just before it.
    need = sum(b - a for a, b in spans[0::2])
    prose = spans[-1][1] + lead
    if prose + need > len(x):
        prose = spans[0][0] - lead - need
        if prose < 0:
            return None
    return {"spans": tuple(map(tuple, spans)), "lead": lead, "answer": answer, "prose": prose}


def best(x, common, light, titles, rounds=ROUNDS):
    """The stretch with the longest frames, then the earliest; and how many there were."""
    found, options = None, set()
    if len(x) < rounds * MIN_ROUND:
        return None, 0
    for marks in alternations(x, rounds):
        for window in windows(marks, 2 * rounds + 1):
            passage = cut(x, window, common, light, titles)
            if passage:
                options.add(passage["spans"])
                key = (-passage["lead"] - passage["answer"], passage["spans"])
                if found is None or key < found[0]:
                    found = (key, passage)
                break
    return (found[1] if found else None), len(options)


# Cards

def selected(passage, kind, block):
    """Names and spans of the pieces for one block of one kind of card."""
    if kind == "prose":
        at, result = passage["prose"], []
        for r, (a, b) in enumerate(passage["spans"][0::2]):
            if r // BLOCK == block:
                result.append(("prose%d" % (r + 1), (at, at + b - a)))
            at += b - a
        return result
    return [("%s%d" % (SIDES[side], r + block * BLOCK + 1),
             passage["spans"][2 * (r + block * BLOCK) + side])
            for side, r in ORDERS[kind]]


def attest(texts, runs):
    """Count corpus occurrences of each join, and find runs already consecutive."""
    targets = {}
    for key, pieces in runs.items():
        whole, at = [w for p in pieces for w in p], 0
        for j, p in enumerate(pieces[:-1]):
            at += len(p)
            targets.setdefault((whole[at - 1], whole[at]), []).append((key, j, at - 1, whole))
    joins = {key: [0] * (len(pieces) - 1) for key, pieces in runs.items()}
    intact = set()
    for text in texts.values():
        x = text["ids"]
        for i, pair in enumerate(zip(x, x[1:])):
            if pair in targets:
                for key, j, back, whole in targets[pair]:
                    joins[key][j] += 1
                    if j == 0 and i >= back and x[i - back:i - back + len(whole)] == whole:
                        intact.add(key)
    return joins, intact


def write_table(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for row in [header] + rows:
            f.write("\t".join(str(v) for v in row) + "\n")


def read_table(path):
    with open(path, encoding="utf-8") as f:
        lines = [line.rstrip("\n").split("\t") for line in f]
    return [dict(zip(lines[0], line)) for line in lines[1:]]


class Written:
    """Original words of one record, addressed as paragraph:word from 1."""

    def __init__(self, rows):
        self.words, self.starts, self.numbers = [], [], []
        for number, tokens in rows:
            self.numbers.append(number)
            self.starts.append(len(self.words))
            self.words.extend(tokens)
        self.offset = dict(zip(self.numbers, self.starts))

    def address(self, at):
        k = bisect_right(self.starts, at) - 1
        return "%d:%d" % (self.numbers[k], at - self.starts[k] + 1)

    def position(self, address):
        paragraph, word = address.split(":")
        return self.offset[int(paragraph)] + int(word) - 1

    def text(self, a, b):
        return " ".join(self.words[a:b])


def verify(out, written):
    """Rebuild every card from the saved key and coordinates."""
    where = {(r["source"], r["part"]): r for r in read_table(out / "coordinates.tsv")}

    def rebuild(source, parts):
        result = []
        for part in parts.split():
            r = where[source, part]
            w = written[r["pin"]]
            result.append(w.text(w.position(r["from"]), w.position(r["to"]) + 1))
        return " / ".join(result)

    shown = {}
    for deck in range(1, 5):
        for r in read_table(out / "cards" / ("deck-%d.tsv" % deck)):
            shown[r["card"]] = (str(deck), r["text"])
    held = {r["card"]: r for r in read_table(out / "withheld" / "continuations.tsv")}
    key = read_table(out / "private" / "key.tsv")
    if not len(key) == len(shown) == len(held):
        stop("a card is missing from the key, the decks or the withheld file")
    pairs = set()
    for r in key:
        opening = rebuild(r["source"], r["opening"])
        continuation = rebuild(r["source"], r["continuation"])
        if shown[r["card"]] != (r["deck"], opening):
            stop("card %s differs from its key" % r["card"])
        if (held[r["card"]]["opening"], held[r["card"]]["continuation"]) != (opening, continuation):
            stop("continuation %s differs from its key" % r["card"])
        if r["kind"] != "prose":
            if (r["source"], r["deck"]) in pairs:
                stop("two orders of one source share a deck")
            pairs.add((r["source"], r["deck"]))
    return len(key)


def main():
    if len(sys.argv) != 3:
        stop("usage: python3 -B study.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    if out.exists() and any(out.iterdir()):
        stop("OUT must be new or empty")
    out.mkdir(parents=True, exist_ok=True)

    info, words, first, texts = load(raw)
    light = {first[w] for w in LIGHT if w in first}
    titles = {n for n, w in words.items() if w.startswith(ARTICLE) and w not in NOT_TITLES}
    seen = {info[p]["family"] if p in info else p for p in SEEN}

    tallies = {}
    for text in texts.values():
        if text["info"]["split"] != RESERVE:
            tallies.setdefault(text["info"]["lang"], Counter()).update(text["ids"])
    common = {lang: {w for w, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:COMMONEST]}
              for lang, c in tallies.items()}

    def search(pin, rounds=ROUNDS):
        text = texts[pin]
        return best(text["ids"], common.get(text["info"]["lang"], set()), light, titles, rounds)

    def by_panel(pins):
        counts = Counter(texts[p]["info"]["panel"] for p in pins)
        return {panel: counts[panel] for panel in PANELS}

    open_pins = [p for p in texts if texts[p]["info"]["split"] != RESERVE and p not in seen]
    reserved = [p for p in texts if texts[p]["info"]["split"] == RESERVE and p not in seen]
    passages, options = {}, 0
    for pin in open_pins:
        passage, count = search(pin)
        options += count
        if passage:
            passages[pin] = passage
    reserve_ready = [p for p in reserved if search(p)[0]]

    sizes = forms(raw, set(passages), keep=False)
    matched = [p for p in passages if aligned(texts[p], sizes.get(p, []))]
    if passages and not matched:
        stop("no written forms line up with records.tsv")

    runs = {}
    for pin in matched:
        x = texts[pin]["ids"]
        for kind in ORDERS:
            runs[pin, kind] = [tuple(x[a:b]) for _, (a, b) in selected(passages[pin], kind, 0)]
    joins, intact = attest(texts, runs)
    pool = [p for p in matched if (p, "voice") not in intact]

    queues = {panel: sorted((p for p in pool if texts[p]["info"]["panel"] == panel), key=rank)
              for panel in PANELS}
    chosen, used, repeats = [], [], 0
    while len(chosen) < MAX_SOURCES and any(queues.values()):
        for panel in PANELS:
            while queues[panel] and len(chosen) < MAX_SOURCES:
                pin = queues[panel].pop(0)
                x = texts[pin]["ids"]
                pieces = {tuple(x[a:b]) for a, b in passages[pin]["spans"]}
                if any(len(pieces & other) >= 2 for other in used):
                    repeats += 1
                    continue
                chosen.append(pin)
                used.append(pieces)
                break

    summary = {
        "settings": {
            "rounds": ROUNDS, "pieces_per_card": BLOCK, "round_words": [MIN_ROUND, MAX_ROUND],
            "largest_piece": MAX_PIECE, "commonest_words_barred": COMMONEST,
            "most_sources": MAX_SOURCES, "fewest_sources": MIN_SOURCES,
            "reserved_split": RESERVE, "seed": SEED},
        "sha256": dict({name: digest(raw / name) for name in INPUTS},
                       **{"study.py": digest(Path(__file__))}),
        "stages": {
            "main_records": by_panel(texts),
            "excluded_as_seen": by_panel(p for p in texts if p in seen),
            "searched": by_panel(open_pins),
            "qualifying_stretches": options,
            "families_with_a_stretch": by_panel(passages),
            "written_forms_line_up": by_panel(matched),
            "opening_not_already_consecutive": by_panel(pool),
            "set_aside_for_shared_pieces": repeats,
            "chosen": by_panel(chosen),
            "chosen_by_language": dict(Counter(texts[p]["info"]["lang"] for p in chosen))},
        "reserve": {"searched": by_panel(reserved), "families_with_a_stretch": by_panel(reserve_ready)},
        "insufficient_material": len(chosen) < MIN_SOURCES,
    }
    if summary["insufficient_material"]:
        summary["families_with_six_rounds"] = by_panel(p for p in open_pins if search(p, 6)[0])

    if chosen:
        make_cards(raw, out, texts, passages, chosen, joins, intact, summary)
    with open(out / "summary.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")


def make_cards(raw, out, texts, passages, chosen, joins, intact, summary):
    for name in ("cards", "withheld", "private"):
        (out / name).mkdir()
    written = {pin: Written(rows) for pin, rows in forms(raw, set(chosen), keep=True).items()}
    rng = random.Random(SEED)
    sources = {pin: "S%02d" % (i + 1) for i, pin in enumerate(chosen)}

    coordinates, frames = [], []
    for pin in chosen:
        w, passage = written[pin], passages[pin]
        spans = passage["spans"]
        parts = [("%s%d" % (SIDES[i % 2], i // 2 + 1), span) for i, span in enumerate(spans)]
        parts += [("%s-frame%d" % (SIDES[(i + 1) % 2], (i + 1) // 2 + 1), (left[1], right[0]))
                  for i, (left, right) in enumerate(zip(spans, spans[1:]))]
        parts += selected(passage, "prose", 0) + selected(passage, "prose", 1)
        for part, (a, b) in parts:
            coordinates.append((sources[pin], pin, part, w.address(a), w.address(b - 1), b - a))
        frames.append((sources[pin], pin, w.text(spans[1][1], spans[2][0]),
                       w.text(spans[0][1], spans[1][0])))

    kinds = list(ORDERS) + ["prose"]
    order = list(chosen)
    rng.shuffle(order)
    numbers = rng.sample(range(100, 1000), len(kinds) * len(order))
    cards, distances = [], {kind: [] for kind in ORDERS}
    for n, pin in enumerate(order):
        for k, kind in enumerate(kinds):
            deck = (n + k if kind != "prose" else n + n // 4) % 4 + 1
            opening = selected(passages[pin], kind, 0)
            if kind != "prose":
                for (_, left), (_, right) in zip(opening, opening[1:]):
                    forward = right[0] >= left[1]
                    distances[kind].append(right[0] - left[1] if forward else left[0] - right[1])
            cards.append({"card": numbers.pop(), "deck": deck, "kind": kind, "pin": pin,
                          "opening": opening,
                          "continuation": selected(passages[pin], kind, 1)})
    cards.sort(key=lambda c: c["card"])

    def show(card, part):
        return " / ".join(written[card["pin"]].text(a, b) for _, (a, b) in card[part])

    def names(card, part):
        return " ".join(name for name, _ in card[part])

    for deck in range(1, 5):
        write_table(out / "cards" / ("deck-%d.tsv" % deck), ("card", "text"),
                    [(c["card"], show(c, "opening")) for c in cards if c["deck"] == deck])
    (out / "cards" / "instructions.txt").write_text(INSTRUCTIONS, encoding="utf-8")
    write_table(out / "withheld" / "continuations.tsv", ("card", "opening", "continuation"),
                [(c["card"], show(c, "opening"), show(c, "continuation")) for c in cards])

    key = []
    for c in cards:
        row, pair = texts[c["pin"]]["info"], (c["pin"], c["kind"])
        prose = c["kind"] == "prose"
        key.append((c["card"], c["deck"], c["kind"], sources[c["pin"]], c["pin"], row["panel"],
                    row["lang"], row["split"], row["unknown"], names(c, "opening"),
                    names(c, "continuation"),
                    "-" if prose else ",".join(map(str, joins[pair])),
                    "-" if prose else ("yes" if pair in intact else "no")))
    write_table(out / "private" / "key.tsv",
                ("card", "deck", "kind", "source", "pin", "panel", "lang", "split", "unknown",
                 "opening", "continuation", "corpus_count_of_each_join", "already_consecutive"), key)
    write_table(out / "private" / "frames.tsv", ("source", "pin", "lead_frame", "answer_frame"), frames)
    write_table(out / "coordinates.tsv", ("source", "pin", "part", "from", "to", "words"), coordinates)

    summary["cards"] = {
        kind: {"deck-%d" % d: sum(c["kind"] == kind and c["deck"] == d for c in cards)
               for d in range(1, 5)} for kind in kinds}
    summary["opening_words"] = {
        kind: median(sum(b - a for _, (a, b) in c["opening"]) for c in cards if c["kind"] == kind)
        for kind in kinds}
    summary["words_between_joined_pieces"] = {
        kind: {"least": min(d), "median": median(d), "most": max(d)} for kind, d in distances.items()}
    summary["joins_also_adjacent_in_corpus"] = {
        kind: {"joins": 3 * len(chosen),
               "adjacent": sum(n > 0 for pin in chosen for n in joins[pin, kind])}
        for kind in ORDERS}
    summary["cards_rebuilt_from_key"] = verify(out, written)


if __name__ == "__main__":
    main()
