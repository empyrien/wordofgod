"""Take one letter link out of three invented pairings, and put others in its place. Plan: mechanics-plan.md

    python3 -B research/opus-second/mechanics.py .work/run .work/mechanics

Pairings 11, 16 and 28 give 139, 100 and 105 passages. They are the only ones that join ك and ه at the end
of a word. This program edits that one place and counts again with the frozen rule. It reads the searched
panel and the saved results of a finished run, and changes nothing there. summary.json goes to a folder of
its own. It holds numbers only: no word of the texts, no phrase, no place and no time.

The whole comparison runs on invented text first. The run is opened only if every known answer comes out.
A folder that already has a summary is refused, so the first outcome stays. If four minutes are not enough,
the counts so far go to stopped.json and no summary is written.

FROZEN, where the plan leaves room:

- The cut gives ه a shape of its own at the end of a word. ك keeps its other partners there, all of them rare.
- The two short routes start from every saved crossing, those that a later check removed included. Taking a
  link away can only take texts away, so no other paragraph can reach T.
- The cut that is also searched in full is pairing 11, the one with the most passages.
- "Words with more twins" are running words of the searched panel. Twins of both kinds count. A twin must
  occur in six families, as for the two figures of the study, so that it holds whichever family is read.
  The single link has no cut version. It is compared with a map in which every letter stands alone.
- Whether the root letters are a fair rival is judged for each pairing. The structural explanation is
  rejected only if at least two pairings are fair and stay at nine or below.
- Phrases come from the counted passages only. A phrase is known by its four words of the second text. Its
  share must be at least half, or less than a quarter, in each pairing, like the row above it in the plan.
- A result that is neither expected nor against me is undecided. More than 100 passages for the single link
  is such a result.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace

import corpus
from corpus import read_json
from rule import ALPHABET, ENDS, KNOWN, UNIT, Shapes, rng
from study import PLAN, Lab, Pairing, control_folder, counted, memory, pairings, passages, scan, settle

HERE = Path(__file__).resolve().parent
KAF, HE, YE = "ك", "ه", "ي"                  # at the end of a word: your, his, my
SAVED = {11: 139, 16: 100, 28: 105}          # the passages of these pairings in test C
ROOTS = {11: "بدرسلو", 16: "بدرسلو", 28: "برسعقلو"}      # as named in the plan
T = 22
LEVEL = T * UNIT
LINE = 9                                     # the most passages in any of the other 96 pairings
PHRASE, PICKS = 4, 9
UNEDITED, WHOLE_CUT = 28, 11                 # searched in full as checks
SECONDS = 240
CLOSING = {end[-1] for end in ENDS} | set("اتكنهي")      # the last letters of all endings in rule.stem
MORE = "words_with_more_twins"
EXPECTED, AGAINST, UNDECIDED = "as expected", "against me", "undecided"

SAID = dict(                                 # the plan's table: what I expect, what counts against me
    cut=("at most 9 in each, and 95% of the 344 gone", "more than 9 in any"),
    only_this_link=("10 to 100", "9 or fewer"),
    root_letters=("at most 9 in at least two", "half the original count or more in at least two"),
    his_and_my=("more than 9 in at least two", "9 or fewer in at least two"),
    phrases_left=("more than 9 in each", "at most 9 in each"),
    phrases_share=("at least half in each", "less than a quarter in each"),
)


def need(true, what):
    if not true:
        raise SystemExit(f"Stopped without a summary. This check failed: {what}")


# ---------------------------------------------------------------- letters

class Groups:
    """Which letters have one shape, before the last letter and as the last letter."""

    def __init__(self, inner, last):
        self.inner, self.last = dict(inner), dict(last)


def separate():
    """Every letter stands alone everywhere."""
    each = {x: x for x in ALPHABET}
    return Groups(each, each)


def one_link():
    """ك and ه have one shape at the end of a word. Every other letter stands alone everywhere."""
    groups = separate()
    groups.last[HE] = KAF
    return groups


def root_letters(groups):
    """The Arabic letters that stand alone at the end of a word and end none of the rule's endings."""
    size = Counter(groups.last.values())
    return [x for x in ALPHABET[:28] if size[groups.last[x]] == 1 and x not in CLOSING]


def edits(base):
    """The three edited versions of a pairing. Only the last letter of a word is affected."""
    used = set(base.last.values())
    cut = Groups(base.inner, base.last)
    cut.last[HE] = next(x for x in ALPHABET if x not in used)
    roots = root_letters(base)
    joined = Groups(cut.inner, cut.last)
    for x in roots:
        joined.last[x] = cut.last[roots[0]]
    mine = Groups(base.inner, base.last)
    mine.last[HE] = base.last[YE]
    return dict(cut=cut, root_letters=joined, his_and_my=mine)


# ---------------------------------------------------------------- counting

def crossings(lab, groups, among=None):
    """Every paragraph in which a second text reaches T, with the reason if it is not counted.

    Without `among` the whole panel is searched. With it only those paragraphs are solved again.
    """
    pairing, panel = Pairing(lab, groups), lab.panels["searched"]
    if among is None:
        among = [p for p, limit in enumerate(scan(lab, pairing, panel)) if limit >= LEVEL]
    return passages(pairing, panel, settle(lab, pairing, panel, among, LEVEL), LEVEL)


def places(found):
    return [f["paragraph"] for f in found]


def essence(found):
    return [(f["paragraph"], f["run"], f["doubt"], f["signature"]) for f in found]


def tally(found):
    reasons = Counter(f["doubt"] or "counted" for f in found)
    need(reasons["counted"] == counted(found), "each different passage is counted once")
    return dict(passages=reasons["counted"], crossings=len(found), set_phrases=reasons["set phrase"],
                copies=reasons["copying variant"], repeats=reasons["repeated"])


def twins(lab, groups):
    """How many twins, of either kind, each word of the panel has."""
    keys = lab.coder.keys(groups)
    sure = {w for w in lab.known if lab.ref.families[w] > KNOWN}
    size = Counter(keys[w] for w in sure)
    return {w: size[keys[w]] - (w in sure) for w in lab.present}


def reach(lab, groups, reference):
    """Running words that have more twins than under the reference."""
    now, before, offsets = twins(lab, groups), twins(lab, reference), lab.panels["searched"].offsets
    return sum(offsets[w + 1] - offsets[w] for w in now if now[w] > before[w])


def cover(runs, picks=PICKS):
    """How many passages the chosen phrases hold.

    A phrase is four words in a row of the second text, at least one of them changed. Each choice is the
    phrase found in most of the passages not yet held. `max` keeps the first of equals, and phrases are
    listed in the order in which they are met.
    """
    holders = {}
    for i, run in enumerate(runs):
        for j in range(len(run["words"]) - PHRASE + 1):
            if any(run["changed"][j:j + PHRASE]):
                holders.setdefault(tuple(run["words"][j:j + PHRASE]), set()).add(i)
    left, gains = set(range(len(runs))), []
    while holders and len(gains) < picks:
        best = max(holders.values(), key=lambda some: len(some & left))
        gain = len(best & left)
        if not gain:
            break
        gains.append(gain)
        left = left - best
    return dict(passages=len(runs), held=len(runs) - len(left), left=len(left), gained_by_each_phrase=gains)


def solve(lab, bases, saved, step, found, whole_cut):
    """Fill `found` with all crossings of every version. The saved ones include those not counted."""
    for n, base in bases.items():
        step(f"pairing {n}, cut")
        found["pairings"][n] = dict(as_run=saved[n], cut=crossings(lab, edits(base)["cut"], places(saved[n])))
    step(f"pairing {whole_cut}, cut, whole panel")
    again = crossings(lab, edits(bases[whole_cut])["cut"])
    need(essence(again) == essence(found["pairings"][whole_cut]["cut"]),
         "the cut gives the same from the saved paragraphs as from the whole panel")
    step("the single link")
    shared = set.intersection(*(set(places(saved[n])) for n in bases))
    found["only_this_link"] = crossings(lab, one_link(), sorted(shared))
    for n, base in bases.items():
        for name in ("root_letters", "his_and_my"):
            step(f"pairing {n}, {name.replace('_', ' ')}, whole panel")
            found["pairings"][n][name] = crossings(lab, edits(base)[name])


def summarize(lab, bases, found):
    """The numbers of every version, and those of the single link."""
    table = {}
    for n, base in bases.items():
        groups = dict(edits(base), as_run=base)
        table[n] = {}
        for name, some in found["pairings"][n].items():
            table[n][name] = tally(some)
            table[n][name][MORE] = reach(lab, groups[name], groups["cut"])
        table[n]["phrases"] = cover([f["run"] for f in found["pairings"][n]["as_run"] if not f["doubt"]])
    single = tally(found["only_this_link"])
    single[MORE] = reach(lab, one_link(), separate())
    return table, single


# ---------------------------------------------------------------- the plan's table

def verdict(expected, against):
    return EXPECTED if expected else AGAINST if against else UNDECIDED


def judge(table, single):
    """Every row of the plan's table, and what follows from them. Whole numbers only."""
    def column(name, what="passages"):
        return [row[name][what] for row in table.values()]

    before, cut, root, mine = column("as_run"), column("cut"), column("root_letters"), column("his_and_my")
    held, left = column("phrases", "held"), column("phrases", "left")
    low = [n <= LINE for n in root]
    fair = [a >= b for a, b in zip(column("root_letters", MORE), column("as_run", MORE))]
    gone = sum(before) - sum(cut)
    rows = dict(
        cut=(cut, verdict(max(cut) <= LINE and 100 * gone >= 95 * sum(before), max(cut) > LINE)),
        only_this_link=(single, verdict(10 <= single <= 100, single <= LINE)),
        root_letters=(root, verdict(sum(low) >= 2, sum(2 * a >= b for a, b in zip(root, before)) >= 2)),
        his_and_my=(mine, verdict(sum(n > LINE for n in mine) >= 2, sum(n <= LINE for n in mine) >= 2)),
        phrases_left=(left, verdict(min(left) > LINE, max(left) <= LINE)),
        phrases_share=(held, verdict(all(2 * a >= b for a, b in zip(held, before)),
                                     all(4 * a < b for a, b in zip(held, before)))),
    )
    got = {name: result for name, (_, result) in rows.items()}
    structural = ("supported" if got["root_letters"] == AGAINST
                  else "rejected" if sum(a and b for a, b in zip(low, fair)) >= 2 else "open")
    link = got["cut"] == EXPECTED and got["root_letters"] == EXPECTED and structural == "rejected"
    reading = dict(
        inflection_stands=link and got["his_and_my"] == EXPECTED and got["phrases_left"] == EXPECTED,
        only_your_and_his=link and got["his_and_my"] == AGAINST,
        structural_explanation=structural,
        recurring_phrases_are_enough=got["phrases_left"] == AGAINST,
    )
    predictions = {name: dict(found=numbers, result=result, expected=SAID[name][0], against_me=SAID[name][1])
                   for name, (numbers, result) in rows.items()}
    return predictions, reading


# ---------------------------------------------------------------- invented text, where the answers are known

FAMILIES, HOSTS, STEPS = 9, 10, (1, 3, 4)    # families for each form, words in each set, ways to go on


class Invented:
    """A small collection in the form that corpus.prepare reads. All its words are made up."""

    def __init__(self, texts):
        self.texts = texts
        self.label = {pin: pin for pin in texts}
        self.size = {pin: len(text.split()) for pin, text in texts.items()}
        self.language = {pin: "Ara" for pin in texts}

    def part(self, label):
        return "searched"

    def records(self, wanted):
        for pin, text in self.texts.items():
            if self.part(pin) == wanted:
                yield pin, self.label[pin], [text]


def tour(r):
    """A walk that takes every allowed step from one word to another exactly once, in a random order."""
    ways = [[(i + s) % HOSTS for s in STEPS] for i in range(HOSTS)]
    for some in ways:
        r.shuffle(some)
    stack, walk = [r.randrange(HOSTS)], []
    while stack:
        if ways[stack[-1]]:
            stack.append(ways[stack[-1]].pop())
        else:
            walk.append(stack.pop())
    walk.reverse()
    need(len(walk) == HOSTS * len(STEPS) + 1 == len(set(zip(walk, walk[1:]))) + 1, "an invented sentence")
    return walk


def invented_text():
    """Four sets of sentences. In each, nine families write every word in one form and nine in another.

    The two forms differ in one letter: ك or ه at the end, ل or ق at the end, ه or ي at the end, ج or ح at
    the beginning. A second text is the same sentence in the other form. Every step of it stands in nine
    families, so each join scores close to 3 and nine words reach T.
    """
    letters = "جدرسعبفلم"                    # no two of them have one shape in the invented pairing
    hosts = [a + b for a in letters for b in letters]
    inside = [a + b for a in "درسعب" for b in "من"]
    sets = dict(
        person=([h + KAF for h in hosts[:10]], [h + HE for h in hosts[:10]]),
        roots=([h + "ل" for h in hosts[10:20]], [h + "ق" for h in hosts[10:20]]),
        first=([h + HE for h in hosts[20:30]], [h + YE for h in hosts[20:30]]),
        inside=(["ج" + h for h in inside], ["ح" + h for h in inside]),
    )
    texts, kind = {}, {}
    for name, both in sets.items():
        for form, words in enumerate(both):
            for k in range(FAMILIES):
                pin = f"XX{len(texts):05d}"
                texts[pin] = " ".join(words[i] for i in tour(rng("mechanics", name, form, k)))
                kind[pin] = name
    return texts, kind


def rehearse(folder):
    """The same comparison on invented text. Each version must find its own sentences and no others."""
    texts, kind = invented_text()
    corpus.prepare(Invented(texts), folder, lambda message: None, PLAN["prayer"])
    lab = Lab(SimpleNamespace(out=folder, plan=dict(PLAN)))
    image = {}
    for a, b in ((KAF, "ص"), (HE, "ض"), (YE, "ط")):
        image[a], image[b] = b, a
    base = Shapes(image)                     # ك with ه, and ي with ظ, in every position
    need(set(root_letters(base)) == set("صضطفقلو"), "the root letters of the invented pairing")

    saved, found = {1: crossings(lab, base)}, dict(pairings={}, only_this_link=None)
    solve(lab, {1: base}, saved, lambda name: None, found, 1)

    def pins(*kinds):
        return {pin for pin, k in kind.items() if k in kinds}

    known = dict(as_run=pins("person", "inside"), cut=pins("inside"), root_letters=pins("roots", "inside"),
                 his_and_my=pins("first", "inside"))
    for name, expected in known.items():
        some = found["pairings"][1][name]
        need({f["pin"] for f in some} == expected and len(some) == len(expected), f"invented text, {name}")
    single = found["only_this_link"]
    need({f["pin"] for f in single} == pins("person"), "invented text, the single link")
    need(essence(single) == essence(crossings(lab, one_link())), "invented text, the single link by both routes")

    table, alone = summarize(lab, {1: base}, found)
    words = 2 * FAMILIES * (HOSTS * len(STEPS) + 1)
    need([table[1][name][MORE] for name in known] + [alone[MORE]] == [words, 0, words, words, words],
         "invented text, words with more twins")
    check_phrases()
    check_table()


def check_phrases():
    """Two small cases worked out by hand."""
    def run(first, last, changed=1):
        return dict(words=list(range(first, last + 1)), changed=[changed] * (last - first + 1))

    # Three phrases hold two passages each. Only the one met first leads to all four passages in two choices.
    chain = cover([run(1, 4), run(1, 8), run(5, 12), run(9, 12)], picks=2)
    need(chain == dict(passages=4, held=4, left=0, gained_by_each_phrase=[2, 2]), "phrases, equal choices")
    # Only the last four words of the first passage have a changed word among them. The second has none.
    late = dict(words=[1, 2, 3, 4, 5], changed=[0, 0, 0, 0, 1])
    plain = cover([late, run(1, 4, changed=0)])
    need(plain == dict(passages=2, held=1, left=1, gained_by_each_phrase=[1]), "phrases, unchanged words")


def check_table():
    """Made-up counts for every outcome of the plan's table."""
    def made_up(cut, root, mine, left, fair):
        table = {}
        for n, c, r, m, rest, f in zip(SAVED, cut, root, mine, left, fair):
            table[n] = dict(
                as_run={"passages": SAVED[n], MORE: 5}, cut={"passages": c, MORE: 0},
                root_letters={"passages": r, MORE: 4 + f}, his_and_my={"passages": m, MORE: 5},
                phrases=dict(left=rest, held=SAVED[n] - rest))
        return table

    good, bad, between = EXPECTED, AGAINST, UNDECIDED
    cases = [
        # cut, root letters, his and my, passages left, fair rival, single link
        ((0, 1, 2), (3, 4, 60), (40, 30, 2), (40, 30, 20), (1, 1, 1), 55,
         (good, good, good, good, good, good), (True, False, "rejected", False)),
        ((10, 0, 0), (70, 50, 0), (9, 9, 100), (9, 9, 9), (1, 1, 1), 9,
         (bad, bad, bad, bad, bad, good), (False, False, "supported", True)),
        ((9, 9, 0), (10, 10, 5), (0, 0, 0), (9, 10, 30), (1, 1, 1), 101,
         (between, between, between, bad, between, good), (False, False, "open", False)),
        ((0, 0, 0), (0, 0, 0), (50, 50, 50), (105, 76, 79), (1, 0, 0), 10,
         (good, good, good, good, good, bad), (False, False, "open", False)),
        ((0, 1, 2), (3, 4, 5), (0, 0, 50), (100, 40, 40), (1, 1, 1), 100,
         (good, good, good, bad, good, between), (False, True, "rejected", False)),
    ]
    for k, (cut, root, mine, left, fair, single, results, reading) in enumerate(cases, 1):
        predictions, read = judge(made_up(cut, root, mine, left, fair), single)
        need(tuple(predictions[name]["result"] for name in SAID) == results, f"the plan's table, case {k}")
        need((read["inflection_stands"], read["only_your_and_his"], read["structural_explanation"],
              read["recurring_phrases_are_enough"]) == reading, f"the reading of the table, case {k}")


# ---------------------------------------------------------------- the finished run

class Late(Exception):
    pass


class Clock:
    """Four minutes for everything. Stops before a step that might not fit. No time is ever saved."""

    def __init__(self):
        self.begun, self.since, self.longest = time.monotonic(), None, 0.0

    def __call__(self, name):
        now = time.monotonic()
        if self.since is not None:
            self.longest = max(self.longest, now - self.since)
        if now - self.begun + self.longest > SECONDS:
            raise Late(name)
        self.since = now
        print(name, flush=True)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def open_run(folder):
    """The three pairings with their saved crossings. Files are only read, and nothing is logged."""
    frozen = read_json(folder / "frozen.json")
    need(not frozen["synthetic"], "the run holds the pinned collection")
    for name in ("rule.py", "corpus.py", "study.py"):
        need(digest(HERE / name) == frozen["sha256"][name], f"{name} is the version that made the run")
    need(read_json(folder / "threshold.json")["T"] == T, "T is 22")

    run = SimpleNamespace(out=folder, plan=dict(PLAN))
    every = dict(enumerate(pairings(run), 1))
    saved = {n: read_json(control_folder(folder, n - 1) / "passages.json") for n in every}
    counts = {n: counted(some) for n, some in saved.items()}
    need(len(every) == 99 and {n: counts[n] for n in SAVED} == SAVED,
         "pairings 11, 16 and 28 of the 99 have 139, 100 and 105 passages")
    need(max(count for n, count in counts.items() if n not in SAVED) == LINE,
         "the other 96 pairings have nine passages at most")
    need([n for n, shapes in every.items() if shapes.last[KAF] == shapes.last[HE]] == list(SAVED),
         "only these three pairings join the two letters at the end of a word")
    for n in SAVED:
        need(set(root_letters(every[n])) == set(ROOTS[n]), f"pairing {n} has the root letters named in the plan")
        need(places(saved[n]) == sorted(set(places(saved[n]))), f"pairing {n} is saved in catalogue order")
    return run, {n: every[n] for n in SAVED}, {n: saved[n] for n in SAVED}


def save(path, value):
    corpus.write(path, json.dumps(value, ensure_ascii=False, indent=1, sort_keys=True) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run", type=Path, help="the folder of the finished run, which is only read")
    parser.add_argument("out", type=Path, help="another folder, for summary.json")
    args = parser.parse_args(argv)
    source, out = args.run.resolve(), args.out.resolve()
    if not (source / "tests.json").exists():
        raise SystemExit(f"{source} is not a finished run")
    if out == source or source in out.parents:
        raise SystemExit("The results need a folder outside the run")
    if (out / "summary.json").exists():
        raise SystemExit(f"{out} already has a summary. It stays. Give another attempt its own folder.")
    need(all(x in ALPHABET for x in (KAF, HE, YE)), "the three letters are those of the rule")
    out.mkdir(parents=True, exist_ok=True)
    clock = Clock()

    with tempfile.TemporaryDirectory(prefix="invented-", dir=out) as folder:
        rehearse(Path(folder))
    print("invented text: every known answer came out", flush=True)

    found = dict(pairings={}, only_this_link=None)
    try:
        clock("opening the run")
        run, bases, saved = open_run(source)
        lab = Lab(run)
        clock(f"pairing {UNEDITED}, unedited, whole panel")
        need(essence(crossings(lab, bases[UNEDITED])) == essence(saved[UNEDITED]),
             f"unedited, pairing {UNEDITED} returns its saved passages")
        solve(lab, bases, saved, clock, found, WHOLE_CUT)
    except Late as late:
        so_far = {str(n): {name: tally(some) for name, some in rows.items()}
                  for n, rows in found["pairings"].items()}
        if found["only_this_link"] is not None:
            so_far["only_this_link"] = tally(found["only_this_link"])
        save(out / "stopped.json", dict(stopped_before=str(late), counts_so_far=so_far))
        raise SystemExit("Four minutes are not enough. The counts so far are in stopped.json. There is no summary.")

    table, single = summarize(lab, bases, found)
    predictions, reading = judge(table, single["passages"])
    save(out / "summary.json", dict(
        level=T, line=LINE,
        pairings={str(n): rows for n, rows in table.items()}, only_this_link=single,
        predictions=predictions, reading=reading,
        checks=dict(
            invented_text="every known answer came out",
            unedited=f"pairing {UNEDITED} returned its saved passages from the whole panel",
            short_route=f"the cut of pairing {WHOLE_CUT} is the same from the saved paragraphs and the whole panel",
            other_pairings=f"none of the other 96 joins the two letters at the end of a word or passes {LINE}"),
        program={name: digest(HERE / name) for name in
                 ("mechanics.py", "mechanics-plan.md", "rule.py", "corpus.py", "study.py")}))
    for name, row in predictions.items():
        print(f"{name:16}{row['result']:13}{row['found']}")
    for name, value in reading.items():
        print(f"{name:30}{value}")
    print(f"summary.json is written. {time.monotonic() - clock.begun:.0f} seconds and {memory():.0f} MB at most, "
          "neither of them saved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
