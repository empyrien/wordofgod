"""The blind reading of plan.md: sheets for two readers, their judging, and the continuation.

    python3 -B research/opus-second/packet.py judge   --out RUN --one SHEET --two SHEET
    python3 -B research/opus-second/packet.py judge   --out RUN --one SHEET --two SHEET --third SHEET [--next-best SHEET]
    python3 -B research/opus-second/packet.py verdict --out RUN --one SHEET --two SHEET

`study.py packet` writes packet/reader-1.tsv, packet/reader-2.tsv and packet/instructions.md for the
readers, and packet/key/ for the coordinator. The key holds the sources, the kinds, the other texts and
the continuations. It stays closed until both sheets are back.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
from pathlib import Path
import sys

from rule import Shapes, UNIT, options, rng, spans
from corpus import digest, read_json, read_lines, write, write_json

FIRST = ("id", "text", "translation", "words that do not attach", "familiar phrase (yes or no)", "connected thought (0-4)")
NEXT = ("id", "text", "A", "B", "C", "choice (A, B, C or none)", "does it go on (yes or no)", "translation across the join")
THIRD = ("id", "translation 1", "translation 2", "same assertion (yes or no)")
OTHER = ("id", "text", "translation 1", "translation 2", "different assertion (yes or no)")

INSTRUCTIONS = """# Reading short pieces of Arabic and Persian

Work alone. Do not discuss the pieces, look anything up or search for their source. You have a sheet
with one piece on each line. The pieces come in a random order. Some resemble each other. Judge each
one by itself, as it stands.

A piece may begin or end in the middle of a sentence. Spelling has been made uniform, so vowel signs or
hamzas may be missing. Read the words in the given order. Do not add, change or move a word.

Fill in every line.

1. **translation**: as literal as you can make it. Give the reading you find most natural.
2. **words that do not attach**: any word you cannot connect grammatically to the rest. Leave it empty
   if there is none.
3. **familiar phrase**: yes if you recognize the piece, or most of it, as a set phrase or a quotation.
4. **connected thought**: 0 to 4.
   - 0: words without a connection
   - 1: a pair or two of words belong together
   - 2: some parts connect, but the piece says nothing definite
   - 3: a definite thought, with a word or a join that remains doubtful
   - 4: a definite thought, and every join inside the piece is clear

Return the sheet with the same IDs in the same file format.
"""

GO_ON = """# Does the text go on?

Each line has a piece and three possible continuations, A, B and C. Choose the one that carries the
thought and the grammar of the piece across the join, or none. Say whether the text goes on. Then
translate the end of the piece together with the beginning of the continuation you chose.
"""


def sheet(columns, rows):
    out = io.StringIO()
    writer = csv.writer(out, delimiter="\t", lineterminator="\n")
    writer.writerow(columns)
    writer.writerows(rows)
    return out.getvalue()


def read_sheet(path, columns):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        rows = list(reader)
    missing = set(columns) - set(reader.fieldnames or ())
    if missing:
        raise SystemExit(f"{path} lacks the columns {sorted(missing)}")
    ids = [r["id"] for r in rows]
    if len(set(ids)) != len(ids):
        raise SystemExit(f"{path} has an ID twice")
    return {r["id"]: r for r in rows}


# ---------------------------------------------------------------- how a word is shown

class Shown:
    """Every word in its commonest typed form in the searched part, with the conjunctions of its place."""

    def __init__(self, lab, panel):
        self.lab, self.panel = lab, panel
        forms = read_lines(lab.text.folder / "display.txt")
        self.forms = forms + lab.names[len(forms):]

    def tokens(self, first, words, joined=False):
        """`first` is the place of the first word. `joined`: show separate conjunctions before it too.

        FROZEN: a separate و before the first word of a passage lies outside it. It is given in the key.
        """
        out = []
        for k, w in enumerate(words):
            flag = self.panel.flag[first + k]
            separate = "و " * (flag >> 1) if k or joined else ""
            out.append(separate + ("و" if flag & 1 else "") + self.forms[w])
        return out


def orders(lab, words, tokens, name):
    """The own order and the two best-scoring other orders of the inner two-word blocks.

    FROZEN: the score of an order is the sum over all its joins. Orders that read the same are one.
    Among equal scores the alphabetical order of the shown text decides.
    """
    last = len(words) - 1
    inner = list(range(1, last))
    blocks = [inner[i:i + 2] for i in range(0, len(inner), 2)]
    own, seen, r = " ".join(tokens), {}, rng("orders", name)
    for _ in range(lab.plan["orders"]):
        new = list(blocks)
        r.shuffle(new)
        places = [0] + [i for b in new for i in b] + [last]
        text = " ".join(tokens[i] for i in places)
        if text != own and text not in seen:
            seen[text] = sum(lab.ref.s(words[a], words[b]) for a, b in zip(places, places[1:])), places
    best = sorted(seen.items(), key=lambda t: (-t[1][0], t[0]))[:2]
    return [dict(text=own, score=int(sum(lab.ref.s(a, b) for a, b in zip(words, words[1:]))))] + [
        dict(text=text, score=int(score), places=places) for text, (score, places) in best], len(seen)


# ---------------------------------------------------------------- the packet

def choose(run, base, many):
    """The complete list that the sets are drawn from, in the order in which they are drawn."""
    from study import control_folder
    frame = dict(real=[f for f in read_json(base / "real/passages.json") if not f["doubt"]], invented=[])
    seen = set()
    for i in range(many):
        for f in read_json(control_folder(base, i) / "passages.json"):
            same = (f["paragraph"], f["run"]["start"], tuple(f["run"]["words"]))
            if not f["doubt"] and same not in seen:
                seen.add(same)
                frame["invented"].append(dict(f, pairing=i + 1))
    for name, some in frame.items():
        some.sort(key=lambda f: digest("packet", f.get("pairing", 0), f["pin"], f["text"]["first"]["record_word"]))
    return frame


def build(run, base=None, panel_name="searched", lab=None):
    from study import Lab, Pairing, control_folder, genuine_stretch, pairings
    base = base or run.out
    folder = base / "packet"
    if (folder / "key/sets.json").exists():
        return
    run.unit("the packet")
    lab = lab or Lab(run)
    panel, plan = lab.panels[panel_name], run.plan
    shown, all_shapes = Shown(lab, panel), pairings(run)
    frame = choose(run, base, len(all_shapes))
    sets = []

    def add(kind, item, pairing=0, whole=False):
        p, r = item["paragraph"], item["run"]
        sets.append(dict(kind=kind, pairing=pairing, whole_run=whole, paragraph=p, first=panel.start[p] + r["start"],
                         words=r["words"], changed=r["changed"], score=r["score"],
                         next={} if whole else item["next"]))
    for f in frame["real"][:plan["sets"]]:
        add("real", f)
    for f in frame["invented"][:plan["sets"]]:
        add("invented", f, f["pairing"])
    path = base / "real/prayer.json"
    a = read_json(path).get("passage") if path.exists() else None
    if a:
        add("prayer", a)
        sets[-1]["doubt"] = a["doubt"]
    crowns = [read_json(control_folder(base, i) / "best.json") for i in range(len(all_shapes))]
    top = read_json(base / "real/best.json")
    if top:
        add("best real", top, whole=True)
    strongest = max((i for i, c in enumerate(crowns) if c), key=lambda i: (crowns[i]["run"]["score"], -i), default=None)
    if strongest is not None:
        add("best invented", crowns[strongest], strongest + 1, whole=True)

    # Genuine prose of the lengths of the passages, from families that supply no passage.
    lengths = [len(s["words"]) for s in sets if s["kind"] == "real"]
    lengths += [len(s["words"]) for s in sets if s["kind"] == "invented"]
    lengths = (lengths or plan["lengths"][:3]) * plan["sets"]
    used = {panel.family[panel.record[s["paragraph"]]] for s in sets}
    for k in range(plan["sets"]):
        for f in sorted(range(len(panel.labels)), key=lambda f: digest("packet genuine", k, panel.labels[f])):
            at = None if f in used else genuine_stretch(
                lab, panel, f, lengths[k], rng("packet genuine", k, panel.labels[f]), plan["next"])
            if at:
                used.add(f)
                words = panel.text(at[0])
                a, b = at[1], at[1] + lengths[k]
                sets.append(dict(kind="genuine", pairing=0, whole_run=False, paragraph=at[0],
                                 first=panel.start[at[0]] + a, words=words[a:b], changed=[0] * lengths[k], score=None,
                                 next=dict(words=words[b:b + plan["next"]], changed=[0] * plan["next"])))
                break

    for n, s in enumerate(sets):
        s["name"] = f"{n + 1:02d}"
    pairing, loaded = None, None
    for s in sorted(sets, key=lambda s: (s["pairing"], s["name"])):       # one large table at a time
        p, i = s["paragraph"], s["first"]
        family = panel.family[panel.record[p]]
        if s["pairing"] != loaded:
            pairing = None
            pairing = Pairing(lab, all_shapes[s["pairing"] - 1] if s["pairing"] else Shapes())
            loaded = s["pairing"]
        tokens = shown.tokens(i, s["words"])
        with pairing.reading(panel, family):
            s["orders"], s["other_orders"] = orders(lab, s["words"], tokens, s["name"])
            if s["kind"] != "genuine":
                typed = panel.words[i:i + len(s["words"])].tolist()
                two = spans(options(typed, pairing.twins, lab.small), lab.ref.s, lab.names)
                if len(two) > 1:
                    s["next_best"] = dict(score=two[1]["score"], gap=(two[0]["score"] - two[1]["score"]) / UNIT,
                                          text=" ".join(shown.tokens(i, two[1]["words"])),
                                          normalized=" ".join(lab.names[w] for w in two[1]["words"]))
        s["readable"] = len(s["orders"]) == 3
        s["normalized"] = " ".join(lab.names[w] for w in s["words"])
        s["typed"] = " ".join(lab.names[w] for w in panel.words[i:i + len(s["words"])])
        s["raw"] = lab.raw(panel, i, len(s["words"]))
        s["separate_waw_before"] = panel.flag[i] >> 1
        s["from"], s["to"] = panel.place(i), panel.place(i + len(s["words"]) - 1)
        s["elsewhere"] = known_runs(lab, panel, family, s["words"])
        if "words" in s["next"]:
            s["next"]["text"] = " ".join(shown.tokens(i + len(s["words"]), s["next"]["words"], joined=True))
            s["next"]["normalized"] = " ".join(lab.names[w] for w in s["next"]["words"])

    # Two readers, two sets of opaque IDs, two random orders.
    items, sheets = {}, {}
    for reader in ("1", "2"):
        rows = []
        for s in sets:
            for k, o in enumerate(s["orders"]):
                rows.append((digest("place", reader, s["name"], k), digest("id", reader, s["name"], k)[:8],
                             o["text"], s["name"], k))
        rows.sort()
        items[reader] = {name: [s, k] for _, name, _, s, k in rows}
        if len(items[reader]) != len(rows):
            raise ValueError("Two items share an ID")
        sheets[reader] = sheet(FIRST, [[name, text, "", "", "", ""] for _, name, text, _, _ in rows])
    write_json(folder / "key/frame.json", {k: [dict(pin=f["pin"], pairing=f.get("pairing", 0), run=f["run"],
                                                    text=f["text"], next=f["next"]) for f in v]
                                           for k, v in frame.items()})
    write_json(folder / "key/items.json", items)
    for reader, text in sheets.items():
        write(folder / f"reader-{reader}.tsv", text)
    write(folder / "instructions.md", INSTRUCTIONS)
    write_json(folder / "key/sets.json", sets)
    kinds = Counter(s["kind"] for s in sets)
    run.log("packet: " + ", ".join(f"{n} {k}" for k, n in sorted(kinds.items()))
            + f"; {sum(not s['readable'] for s in sets)} sets are too short for two other orders")


def known_runs(lab, panel, family, words):
    """Runs of four or more words that a searched family already has, the set's own family left out."""
    searched, own = lab.panels["searched"], family if panel.name == "searched" else None

    def exists(a, b):
        return any(searched.family[searched.record[p]] != own
                   for _, p in searched.find(tuple(words[a:b]), lambda w: w, lambda w: (w,)))
    out, a = [], 0
    while a + 4 <= len(words):
        b = a + 3
        while b < len(words) and exists(a, b + 1):
            b += 1
        if b >= a + 4:
            if not out or b > out[-1][1]:
                out.append([a, b])
        a += 1
    return [dict(first=a + 1, last=b, text=" ".join(lab.names[w] for w in words[a:b])) for a, b in out]


# ---------------------------------------------------------------- the readers' judgments

def keep(folder, name, path):
    """Freeze a returned sheet. A different sheet cannot take its place later."""
    data = Path(path).read_bytes()
    kept = folder / name
    if kept.exists() and kept.read_bytes() != data:
        raise SystemExit(f"{kept} already holds another version of this sheet")
    write(kept, data)
    return sha256(data).hexdigest()


def yes(value, where):
    value = (value or "").strip().lower()
    if value not in ("yes", "no"):
        raise SystemExit(f"{where} needs yes or no, not {value!r}")
    return value == "yes"


def judge(base, one, two, third=None, next_best=None):
    """Decode the first sheets, then ask a third reader, then prepare the continuation.

    FROZEN: a set with fewer than two other orders cannot read. It is not replaced.
    """
    key, folder = base / "packet/key", base / "packet/judged"
    sets, items = {s["name"]: s for s in read_json(key / "sets.json")}, read_json(key / "items.json")
    hashes = {}
    ratings, translations = {}, {}
    for reader, path in (("1", one), ("2", two)):
        rows = read_sheet(path, FIRST)
        if set(rows) != set(items[reader]):
            raise SystemExit(f"{path} does not have the IDs of reader {reader}")
        for name, (s, k) in items[reader].items():
            value = rows[name][FIRST[5]].strip()
            if value not in ("0", "1", "2", "3", "4"):
                raise SystemExit(f"{path}: {name} needs a rating from 0 to 4")
            ratings.setdefault(s, {}).setdefault(reader, {})[k] = int(value)
            if k == 0:
                translations.setdefault(s, {})[reader] = rows[name][FIRST[2]].strip()
        hashes[f"reader-{reader}"] = keep(folder, f"reader-{reader}.tsv", path)
    rated = {}
    for s, by in ratings.items():
        own = [by[r][0] for r in ("1", "2")]
        others = [max([v for k, v in by[r].items() if k], default=4) for r in ("1", "2")]
        rated[s] = sets[s]["readable"] and min(own) >= 3 and all(a > b for a, b in zip(own, others))
    names = sorted(sets, key=lambda s: digest("third", s))
    close = [s for s in names if rated[s] and "next_best" in sets[s] and sets[s]["next_best"]["gap"] <= 1]
    ids = {digest("third id", s)[:8]: s for s in names}
    back = {s: i for i, s in ids.items()}
    if third is None:
        # The third reader sees every set, so that the sheet does not show which ones were rated well.
        write(folder / "third.tsv", sheet(THIRD, [[back[s], translations[s]["1"], translations[s]["2"], ""] for s in names]))
        write(folder / "next-best.tsv", sheet(OTHER, [
            [back[s], sets[s]["next_best"]["text"], translations[s]["1"], translations[s]["2"], ""] for s in close]))
        write_json(folder / "sheets.json", hashes)
        return dict(third=len(names), next_best=len(close))
    rows = read_sheet(third, THIRD)
    if set(rows) != set(ids):
        raise SystemExit(f"{third} does not have the IDs of the third sheet")
    agrees = {ids[i]: yes(r[THIRD[3]], f"{third}: {i}") for i, r in rows.items()}
    hashes["third"] = keep(folder, "third-returned.tsv", third)
    unclear = {}
    if close:
        if next_best is None:
            raise SystemExit("The sheet next-best.tsv is needed too")
        rows = read_sheet(next_best, OTHER)
        if set(rows) != {back[s] for s in close}:
            raise SystemExit(f"{next_best} does not have the IDs of next-best.tsv")
        unclear = {ids[i]: yes(r[OTHER[4]], f"{next_best}: {i}") for i, r in rows.items()}
        hashes["next-best"] = keep(folder, "next-best-returned.tsv", next_best)
    result = {}
    for s in sorted(sets):
        result[s] = dict(kind=sets[s]["kind"], readable=sets[s]["readable"], ratings=ratings[s], rated=rated[s],
                         same_assertion=agrees[s], ambiguous=unclear.get(s, False),
                         reads=rated[s] and agrees[s] and not unclear.get(s, False))
    write_json(folder / "sheets.json", hashes)
    write_json(folder / "reads.json", result)
    go_on(base, sets, result)
    return result


def go_on(base, sets, result):
    """The second packet: only for texts that read, and only with continuations the rule really gives.

    FROZEN: the other two continuations come from sets of the same sort (rule or genuine prose) in
    SHA-256 order. A set without a continuation, or without two others to set beside it, fails.
    """
    folder = base / "packet/next"
    have = [s for s in sorted(sets) if sets[s]["next"].get("text")]
    keys, rows, missing = {"1": {}, "2": {}}, {"1": [], "2": []}, {}
    for s in sorted(sets):
        if not result[s]["reads"] or sets[s]["whole_run"]:
            continue
        if s not in have:
            missing[s] = sets[s]["next"].get("missing", "none")
            continue
        same = [t for t in have if t != s and (sets[t]["kind"] == "genuine") == (sets[s]["kind"] == "genuine")
                and sets[t]["next"]["text"] != sets[s]["next"]["text"]]
        others = sorted(same, key=lambda t: digest("other", s, t))[:2]
        if len(others) < 2:
            missing[s] = "fewer than two other continuations to compare"
            continue
        for reader in ("1", "2"):
            three = sorted([s] + others, key=lambda t: digest("choice", reader, s, t))
            name = digest("next id", reader, s)[:8]
            keys[reader][name] = dict(set=s, right="ABC"[three.index(s)], options=three)
            rows[reader].append((digest("next place", reader, s), [name, sets[s]["orders"][0]["text"]]
                                 + [sets[t]["next"]["text"] for t in three] + ["", "", ""]))
    for reader in ("1", "2"):
        write(folder / f"reader-{reader}.tsv", sheet(NEXT, [r for _, r in sorted(rows[reader])]))
    write(folder / "instructions.md", GO_ON)
    write_json(folder / "key.json", dict(items=keys, missing=missing))


def verdict(base, one, two, least):
    """Which texts read and go on, and whether the readers recognized genuine prose."""
    folder = base / "packet/next"
    key, result = read_json(folder / "key.json"), read_json(base / "packet/judged/reads.json")
    right = {}
    for reader, path in (("1", one), ("2", two)):
        rows = read_sheet(path, NEXT)
        if set(rows) != set(key["items"][reader]):
            raise SystemExit(f"{path} does not have the IDs of reader {reader}")
        for name, k in key["items"][reader].items():
            choice = rows[name][NEXT[5]].strip().upper()
            if choice not in ("A", "B", "C", "NONE"):
                raise SystemExit(f"{path}: {name} needs A, B, C or none")
            goes = yes(rows[name][NEXT[6]], f"{path}: {name}")
            right.setdefault(k["set"], []).append(choice == k["right"] and goes and bool(rows[name][NEXT[7]].strip()))
        keep(folder, f"reader-{reader}-returned.tsv", path)
    for s, r in result.items():
        r["goes_on"] = len(right.get(s, ())) == 2 and all(right[s])
        if s in key["missing"]:
            r["no_continuation"] = key["missing"][s]
    kinds = {}
    for r in result.values():
        row = kinds.setdefault(r["kind"], Counter())
        row.update(sets=1, readable=r["readable"], reads=r["reads"], goes_on=r["goes_on"])
    genuine = kinds.get("genuine", {}).get("reads", 0)
    real = kinds.get("real", {}).get("reads", 0) + kinds.get("prayer", {}).get("reads", 0)
    out = dict(sets=result, kinds=kinds, readers_recognize_genuine_prose=genuine >= least,
               more_read_than_invented=real > kinds.get("invented", {}).get("reads", 0),
               candidates=[s for s, r in sorted(result.items()) if r["kind"] in ("real", "prayer") and r["goes_on"]])
    write_json(base / "packet/verdict.json", out)
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("judge", "verdict"))
    parser.add_argument("--out", type=Path, required=True, help="the run folder, or its reserve folder")
    parser.add_argument("--one", type=Path, required=True)
    parser.add_argument("--two", type=Path, required=True)
    parser.add_argument("--third", type=Path)
    parser.add_argument("--next-best", type=Path)
    args = parser.parse_args(argv)
    if args.command == "judge":
        got = judge(args.out, args.one, args.two, args.third, args.next_best)
        if args.third is None:
            print(f"Give packet/judged/third.tsv ({got['third']} lines) and next-best.tsv ({got['next_best']} lines) "
                  "to the third reader, then run judge again with --third and --next-best.")
        else:
            print(f"{sum(r['reads'] for r in got.values())} sets read. Give packet/next/ to both readers, without key.json.")
    else:
        root = args.out if (args.out / "frozen.json").exists() else args.out.parent
        got = verdict(args.out, args.one, args.two, read_json(root / "frozen.json")["plan"]["genuine_least"])
        for kind, row in sorted(got["kinds"].items()):
            print(f"{kind:14} " + ", ".join(f"{k} {v}" for k, v in row.items()))
        print(f"readers recognize genuine prose: {got['readers_recognize_genuine_prose']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
