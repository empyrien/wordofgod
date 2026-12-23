"""The count, stage by stage. Run from the repository root in the order of commands.md.

    debug    pairs found in the families set aside, to check the cutting by eye
    census   one place for every combination and its four counts, with no order shown
    fold     accuracy on known sortings, the cut-off, distant partners
    plant    the shuffles, the planted habits, the sound count and every limit
    score    the searched part, once
    author   the same count for 'Abdu'l-Bahá
    reserve  the reserve, only if score has unlocked it
    report   the finished stages side by side, and whether reading step 2 is due

What plan.md leaves open is settled in decisions.md. --rules plan or short, before the name of
the stage, repeats the count for comparison. Every stage writes one new folder with a seal and
refuses changed inputs.
"""

import argparse
from array import array
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shuffle import Planter, Shuffles, Weighed, balanced, generator, least, trim, upper  # noqa: E402
from wording import (  # noqa: E402
    GUARDED, RULES, SOUNDS, Cutter, Index, Lazy, Names, Places, Text, four, held, lean, sounds, spell, tokens, votes,
)

sys.path.append(str(HERE.parent / "all-records"))
import inclusion  # noqa: E402

inv = inclusion.inv
PROGRAMS = "lists.py", "wording.py", "shuffle.py", "study.py", "packet.py"
QUOTED = "hidden-claims", "asked-sentences", "two-oceans", "letter-instructions", "bab-answers"
PASSAGE = "Arabic", "Persian"
FORMS = "bare", "article", "pronoun"
LEVELS = 10, 15, 20, 25, 33  # planted habits, in per cent
MARGIN = 0.03  # least lead of the accuracy over the shuffled mean for the planned habit to mean anything
ENOUGH = 100  # least size of any group on which a safeguard or a claim rests
PASSED = "passes in the searched part"
CHANGED = []  # reasons given with --changed


# Files


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf8")


def table(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["none"], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def rows_of(path):
    with path.open(encoding="utf8", newline="") as f:
        return [{k: int(v) if v.lstrip("-").isdigit() else v for k, v in r.items()} for r in csv.DictReader(f)]


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def fresh(path):
    """Make a new folder. An existing one is never touched."""
    path = Path(path)
    if path.exists():
        sys.exit(f"{path} exists. Choose a new destination.")
    path.mkdir(parents=True)
    return path


def load(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def seal(out, stage, *before):
    """Log what a stage wrote, with which programs and from which stages.

    No path or date goes in, so an exact repetition gives the same seal.
    """
    write(out / "seal.json", {
        "stage": stage, "files": {str(p.relative_to(out)): digest(p) for p in sorted(out.rglob("*")) if p.is_file()},
        "programs": {n: digest(HERE / n) for n in PROGRAMS}, "changed": CHANGED,
        "before": {load(b / "seal.json")["stage"]: digest(b / "seal.json") for b in before},
    })
    print(f"{stage}: {out}")


def opened(*given):
    """Take finished stages as (folder, stage).

    Refuse a changed file, a changed program and folders that rest on different runs.
    """
    paths, rests = [], defaultdict(set)
    for path, stage in given:
        path = Path(path)
        if not (path / "seal.json").exists():
            sys.exit(f"{path} is not a finished stage.")
        note = load(path / "seal.json")
        if note["stage"] != stage:
            sys.exit(f"{path} holds the stage {note['stage']}, not {stage}.")
        for name, value in note["files"].items():
            if not (path / name).exists() or digest(path / name) != value:
                sys.exit(f"{path / name} has changed since it was written.")
        changed = [n for n in PROGRAMS if digest(HERE / n) != note["programs"][n]]
        if changed and not CHANGED:
            sys.exit(f"Changed since {path}: {', '.join(changed)}. Repeat with --changed REASON to go on.")
        paths.append(path)
        for name, value in [(stage, digest(path / "seal.json")), *note["before"].items()]:
            rests[name].add(value)
    for name, values in rests.items():
        if len(values) > 1:
            sys.exit(f"These folders do not belong together. They rest on different {name} folders.")
    return paths if len(paths) > 1 else paths[0]


# The collection


def share(family):
    """0 and 1 are searched, 2 is the reserve."""
    return int(sha256(f"opus-fourth/{family}".encode()).hexdigest(), 16) % 3


def quoted_families():
    """Families whose prayers I had seen in five result files before writing the plan."""
    pins = {"BH00642"}
    for name in QUOTED:
        for row in inclusion.read(HERE.parent / name / "places.csv"):
            text = " ".join(v for v in row.values() if v)
            if {"اسيلك", "اسالك"} & {spell(t) for t in tokens(text)}:
                pins.add(row.get("text") or row.get("pin"))
    return {inclusion.GROUPS[p]["main"] for p in pins if p in inclusion.GROUPS}


class Source:
    """The pinned collection, or an invented one that brings its own tables."""

    def __init__(self, base):
        self.base = Path(base)
        own = self.base / "invented.json"
        if own.exists():
            tables = load(own)
            inv.SNAPSHOT = tables["snapshot"]
            inclusion.GROUPS = {pin: {"main": family} for pin, family in tables["families"].items()}
            self.aside = set(tables["aside"])
        else:
            self.aside = quoted_families()

    def part(self, family):
        return "aside" if family in self.aside else "reserve" if share(family) == 2 else "searched"

    def records(self, *parts):
        """Decode the records of these parts and no others."""
        for pin, row, raw in inv.records(self.base):
            family = inclusion.GROUPS[pin]["main"]
            if self.part(family) in parts:
                yield pin, family, pin[:2], row["Language"].strip(), inv.paragraphs(raw)

    def other_author(self):
        """The records of 'Abdu'l-Bahá, chosen by the project's own catalogue rule."""
        sys.path.append(str(HERE.parent / "order-clues"))
        from commentary import ab_catalog

        rows = ab_catalog(self.base)
        for archive in inv.SNAPSHOT["sha256"]:
            if archive.startswith("original-"):
                for name, raw in inv.contents(self.base, archive):
                    pin = name.removesuffix(".txt")
                    if pin in rows:
                        yield pin, pin, "AB", rows[pin]["Language"].strip(), inv.paragraphs(raw)


class Study:
    """The searched part laid out, with its word list, pairs, places and votes."""

    def __init__(self, records, rules=GUARDED, source=None):
        self.rules, self.source = rules, source
        self.toks, self.names, self.types = Names(), Names(""), Names()
        records = self.read(records)
        self.vocab = self._vocabulary(records)
        self.cutter = Cutter(self.vocab, rules)
        self.text = self.lay(records).finish()
        self.places = Places(self.text)
        self.free = self.places.free()
        self.votes, self.disputed, self.why = votes(self.text, self.places, self.free)

    @classmethod
    def of(cls, args):
        source = Source(args.collection)
        return cls(source.records("searched"), args.rules, source)

    def read(self, records):
        """Number the words of every paragraph, and check the first against normalize."""
        out, number = [], self.toks.__getitem__
        for pin, family, author, language, paragraphs in records:
            if paragraphs and tokens(paragraphs[0]) != inv.normalize(paragraphs[0]).split():
                sys.exit(f"{pin}: the word table differs from the project's normalize.")
            lines = [(n, list(map(number, tokens(p)))) for n, p in enumerate(paragraphs, 1)]
            out.append((pin, family, author, language, lines))
        return sorted(out)

    def _vocabulary(self, records):
        """In how many families of the searched part does each spelled word stand?"""
        spelled, seen = Names(), defaultdict(set)
        form = Lazy(lambda t: spelled[spell(self.toks.words[t])])
        for _, family, _, _, lines in records:
            for _, ids in lines:
                seen[family].update(map(form.__getitem__, ids))
        count = Counter()
        for words in seen.values():
            count.update(words)
        return {spelled.words[n]: c for n, c in count.items()}

    def lay(self, records):
        text = Text(self.cutter, self.toks, self.names, self.types)
        for record in records:
            text.add(*record)
        return text

    def title(self, kind):
        """A pair as text, the member first in the alphabet first."""
        return " / ".join(" ".join(self.names.words[k] for k in m) for m in self.types.words[kind])

    def index(self, *books):
        words = {k for book in books for v in book for m in v.words for k in m}
        return Index(self.text, words)

    def facts(self, text, places, vote, index, name):
        """Everything about a vote that can be told without its orders."""
        a, b = places.all[vote.a], places.all[vote.b]
        size = [len(self.types.words[p.type][0]) for p in (a, b)]
        n = index.links(vote.words, a.families | b.families if text is self.text else frozenset())
        ratio, clear = lean(n)
        pin, number, word_a = text.address(vote.pos_a)
        return {
            "id": name, "record": pin, "paragraph": number, "word_a": word_a, "word_b": text.address(vote.pos_b)[2],
            "author": a.author, "language": a.language,
            "passage": PASSAGE[max(a.tag, b.tag)], "pair_a": self.title(a.type), "pair_b": self.title(b.type),
            "size_a": size[0], "size_b": size[1], "form_a": FORMS[min(2, max(a.form))], "form_b": FORMS[min(2, max(b.form))],
            "gap": vote.gap, "first": int(vote.first), "quoted": int(max(len(a.families), len(b.families)) > 1),
            "free_a": int(a.type in self.free), "free_b": int(b.type in self.free),
            "xu": n[0], "xv": n[1], "yu": n[2], "yv": n[3], "ratio": ratio, "clear": clear,
            **self.sound(text, a.type, b.type, vote.pos_a, vote.pos_b),
            "held": int(held(index, vote.words, n)) if max(size) == 1 else -1, "mark": vote.mark,
        }

    def sound(self, text, a, b, pos_a, pos_b):
        """The sorting that sound would prefer for two kinds of pair at two places."""
        one, two = self.types.words[a], self.types.words[b]
        forms = text.form[pos_a + len(one[0]) - 1], text.form[pos_b + len(two[0]) - 1]
        return sounds(self.names, [m[-1] for m in one + two], forms)

    def neutral(self, sound):
        """Sound takes no side."""
        return not any(sound[m] for m in (SOUNDS if self.rules.rhyme else SOUNDS[:1]))

    def describe(self, text, places, book, letter, index=None):
        """Facts for every combination, in the order of their hashes."""
        chosen = sorted(book.values(), key=lambda v: v.mark)
        index = index or self.index(chosen)
        return chosen, [self.facts(text, places, v, index, f"{letter}{i:05}") for i, v in enumerate(chosen, 1)]


# Before the score: nothing here compares the order of one pair with another's


def debug(args):
    """Print the cutting of the families set aside. Uses the searched part's word list only."""
    out, study = fresh(args.out), Study.of(args)
    text = study.lay(study.read(study.source.records("aside"))).finish(study.text.recurrent)

    def words(lo, hi):
        return " ".join(study.names.words[k] for k in text.key[lo:hi] if k)

    lines = []
    for p in text.pairs:
        pin, number, word = text.address(p.pos)
        mid, end = p.pos + p.size, p.pos + 2 * p.size
        lines.append({
            "record": pin, "paragraph": number, "word": word, "passage": PASSAGE[text.tag[p.pos]],
            "before": words(max(p.pos - 5, text.paras[p.para][2]), p.pos), "first": words(p.pos, mid),
            "second": words(mid, end), "after": words(end, min(end + 5, text.paras[p.para][3])),
        })
    table(out / "pairs.csv", lines)
    write(out / "tally.json", {f"{why}, {tag}": n for (why, tag), n in sorted(text.tally.items())})
    seal(out, "debug")


def census(args):
    """Choose one place for each combination and count which word goes with which."""
    out, study = fresh(args.out), Study.of(args)
    text, places = study.text, study.places
    index = study.index(study.votes.values(), study.disputed.values())
    _, rows = study.describe(text, places, study.votes, "V", index)
    _, lost = study.describe(text, places, study.disputed, "D", index)
    table(out / "votes.csv", rows)
    table(out / "disputed.csv", lost)
    kinds = defaultdict(list)
    for p in places.all:
        kinds[p.type].append(p)
    table(out / "pairs.csv", [
        {"pair": study.title(t), "places": len(ps), "families": len({p.home for p in ps}), "free": int(t in study.free)}
        for t, ps in sorted(kinds.items(), key=lambda x: (-len(x[1]), study.title(x[0])))
    ])
    groups = Counter()
    for p in places.all:
        groups[p.author, p.language, PASSAGE[p.tag], "places"] += 1
        groups[p.author, p.language, PASSAGE[p.tag], "free places"] += p.type in study.free
        groups[p.author, p.language, PASSAGE[p.tag], "copies disagree"] += p.order is None
    for r in rows:
        at = r["author"], r["language"], r["passage"]
        groups[(*at, "combinations")] += 1
        for k in (0, 1, 2):
            groups[(*at, f"sound silent, clear at {k}")] += study.neutral(r) and r["clear"] >= k
    counts = defaultdict(dict)
    for (*at, what), n in sorted(groups.items()):
        counts[" ".join(at)][what] = n
    write(out / "census.json", {
        "rules": args.rules.name, "records": len(text.records), "words": sum(e - s for _, _, s, e in text.paras),
        "families": len({r[1] for r in text.records}), "set_aside": sorted(study.source.aside),
        "each_place_of_and": {f"{why}, {tag}": n for (why, tag), n in sorted(text.tally.items())},
        "combinations_left_out": dict(study.why), "groups": counts,
    })
    chars = Counter(c for t in study.toks.words for c in t)
    write(out / "letters.json", {f"{c} U+{ord(c):04X}": n for c, n in chars.most_common()})
    seal(out, "census")


def matched(study, before):
    """Pair the saved facts with the votes rebuilt from the collection. They must agree."""
    chosen, rows = sorted(study.votes.values(), key=lambda v: v.mark), rows_of(before / "votes.csv")
    if [v.mark for v in chosen] != [r["mark"] for r in rows]:
        sys.exit("The votes rebuilt from the collection differ from the census.")
    return chosen, rows


class Folds:
    """Neighbours made from two genuine texts by one author, so that the right sorting is known."""

    def __init__(self, study, rows):
        self.study, self.text = study, study.text
        text = self.text
        self.member = {k for p in text.pairs for m in study.types.words[p.type] for k in m}
        self.at, homes = defaultdict(lambda: array("I")), defaultdict(set)
        for r, _, start, end in text.paras:
            _, home, author, _ = text.records[r]
            for tag in (0, 1) if end - start >= 20 else ():
                some = [p for p in range(start, end) if text.tag[p] == tag]
                if some:
                    self.at[author, tag].extend(some)
                    homes[author, tag].add(home)
        cases = [(r["author"], int(r["passage"] == "Persian"), r["word_b"] - r["word_a"]) for r in rows]
        self.cases = [c for c in cases if len(homes[c[:2]]) >= 10]
        if not self.cases:
            sys.exit("Too little text for folded prose.")

    def stretch(self, rng, author, tag, other=None, size=40):
        """Up to this many words of one paragraph by this author, from a place drawn at random."""
        text, at = self.text, self.at[author, tag]
        while True:
            p = at[int(rng.random() * len(at))]
            r, _, start, end = text.paras[text.where[p]]
            if text.records[r][1] != other:
                lo = max(start, min(p, end - size))
                return lo, min(lo + size, end), text.records[r][1]

    def words(self, lo, hi):
        part, key = self.text.part, self.text.key
        return {key[i] for i in range(lo, hi) if not part[i]}

    def walk(self, rng, lo, hi, steps, forms=None):
        """Words of one text at about these distances, if need be alike in form to another's.

        Every word is a member of some real pair, so that folded sets look like real ones.
        """
        key, form, part = self.text.key, self.text.form, self.text.part
        slots = [i for i in range(lo, hi) if key[i] in self.member and not part[i]]
        turn = int(rng.random() * len(slots)) if slots else 0
        for x in slots[turn:] + slots[:turn]:
            out = [x] if not forms or form[x] == forms[0] else []
            for step in steps:
                near = [
                    u for u in slots if out and u > out[-1] and abs(u - out[-1] - step) <= 5
                    and (not forms or form[u] == forms[len(out)]) and all(key[u] != key[o] for o in out)
                ]
                if not near:
                    break
                out.append(min(near, key=lambda u: (abs(u - out[-1] - step), u)))
            if len(out) == len(steps) + 1:
                return out
        return None

    def similar(self, rng, author, tag, home, lo, hi, size=40):
        """Of fifty stretches from other families, the one that shares most words with this one."""
        mine, best = self.words(lo, hi), None
        for _ in range(50):
            other = self.stretch(rng, author, tag, home, size)
            shared = len(mine & self.words(*other[:2]))
            if best is None or shared > best[0]:
                best = shared, other
        return best[1]

    def draw(self, rng):
        """x and u from one text, y and v from the most similar of fifty others."""
        text, study = self.text, self.study
        for _ in range(20000):
            author, tag, distance = self.cases[int(rng.random() * len(self.cases))]
            lo, hi, home = self.stretch(rng, author, tag)
            one = self.walk(rng, lo, hi, [distance])
            if not one:
                continue
            other = self.similar(rng, author, tag, home, lo, hi)
            forms = text.form[one[0]], text.form[one[1]]
            two = self.walk(rng, *other[:2], [distance], forms)
            keys = [text.key[p] for p in (one[0], two[0], one[1], two[1])] if two else []
            if len(set(keys)) == 4 and study.neutral(sounds(study.names, keys, forms)):
                return one, two, keys, (home, other[2])
        sys.exit("Folded prose cannot be made from this text.")


def counted(study, keys, n):
    """Four words x, y, u, v and their counts. The right sorting has x with u."""
    ratio, clear = lean(n)
    words = (study.names.words[k] for k in keys)
    return {**dict(zip(("x", "y", "u", "v", "xu", "xv", "yu", "yv"), (*words, *n))), "ratio": ratio, "clear": clear}


def real_phrases(study, index, cuts, most):
    """Pairs of two or three words a side. Grammar sorts their words, so the right answer is known.

    In "Thy mercy came before all beings and Thy bounty embraced all things" mercy goes with
    beings and bounty with things. One place for each pair, in the order of the hashes.
    """
    best, out = {}, []
    for p in study.places.all:
        if len(study.types.words[p.type][0]) > 1 and (p.type not in best or p.mark < best[p.type].mark):
            best[p.type] = p
    for p in sorted(best.values(), key=lambda p: p.mark):
        first, second = study.types.words[p.type]
        at = study.text.pairs[p.pair].pos
        for i, j in ((0, 1), (1, 2), (0, 2)):
            keys = (first[i], second[i], first[j], second[j]) if j < len(first) else ()
            if len(set(keys)) == 4:
                forms = study.text.form[at + i], study.text.form[at + j]
                if cuts["languages"][PASSAGE[p.tag]] and study.neutral(sounds(study.names, keys, forms)):
                    n = index.links([frozenset([k]) for k in keys], p.families)
                    out.append({"source": p.home, **counted(study, keys, n)})
                break
        if len(out) == most:
            break
    return out


def accuracy(rows, k):
    """Share sorted rightly among those clear at k, with limits that allow for shared sources."""
    rows = [r for r in rows if r["clear"] >= k]
    if not rows:
        return {"n": 0, "share": 0.0, "low": 0.0, "high": 1.0}
    n, right, homes = len(rows), sum(r["ratio"] > 0 for r in rows), defaultdict(float)
    for r in rows:
        homes[r["source"]] += (r["ratio"] > 0) - right / n
    error = math.sqrt(math.fsum(d * d for d in homes.values())) / n
    return {"n": n, "share": right / n, "low": right / n - 1.96 * error, "high": right / n + 1.96 * error}


def scorable(study, rows, cuts):
    """Order plays no part here: a direction, no side taken by sound, a language that is counted."""
    return [r for r in rows if r["clear"] >= 0 and study.neutral(r) and cuts["languages"][r["passage"]]]


def fold(args):
    """Measure the counts on known sortings, fix the cut-off and choose distant partners."""
    before, answered = opened((args.census, "census"), (args.cuts, "cuts"))
    out, study, cuts = fresh(args.out), Study.of(args), load(answered / "cuts.json")
    chosen, rows = matched(study, before)
    usable = scorable(study, rows, cuts)
    if not usable:
        sys.exit("No combination can be scored. The count is inconclusive.")
    folds, made = Folds(study, usable), []
    index, text = Index(study.text, folds.member), study.text
    for build in range(5):
        rng = generator("fold", build)
        for _ in range(args.folds):
            (x, u), (y, v), keys, homes = folds.draw(rng)
            n = index.links([frozenset([k]) for k in keys], frozenset(homes), ((0, text, x, u), (3, text, y, v)))
            made.append({"build": build, "source": homes[0], "other": homes[1], **counted(study, keys, n)})
    phrases, levels = real_phrases(study, index, cuts, args.folds), {}
    for k in (0, 1, 2):
        real = sum(r["clear"] >= k for r in usable)
        a = accuracy(made, k)
        builds = [accuracy([r for r in made if r["build"] == b], k)["share"] for b in range(5)]
        worth = real * max(0.0, a["share"] - 0.5) ** 2
        levels[k] = {"real": real, "folded": a, "builds": builds, "phrases": accuracy(phrases, k), "worth": worth}
    cut = max(levels, key=lambda k: (levels[k]["worth"], -k))
    scored = [r for r in usable if r["clear"] >= cut]
    far = distant(study, scored, {r["id"]: v for r, v in zip(rows, chosen)}, cut)
    table(out / "folded.csv", made)
    table(out / "phrases.csv", phrases)
    table(out / "scored.csv", [{"id": r["id"], "mark": r["mark"]} for r in scored])
    table(out / "distant.csv", far)
    write(out / "fold.json", {"cut_off": cut, "levels": levels, "to_score": len(scored), "distant": len(far), "cuts": cuts})
    seal(out, "fold", before, answered)


def distant(study, scored, vote, cut, tries=9, most=3):
    """For each scored vote, up to three voting places in other paragraphs of its record.

    Same free pair, same shuffles, ratios as clear as can be had. Whatever belongs to the work
    or to its genre, and not to the neighbour, should show here as well.
    """
    text, places, kinds = study.text, study.places.all, study.types
    rings, plans, words = defaultdict(dict), [], set()
    for r in scored:
        v = vote[r["id"]]
        for n, pos in ((v.a, v.pos_a), (v.b, v.pos_b)):
            rings[r["record"]].setdefault((places[n].mark, n), pos)
    rings = {pin: sorted((*at, pos) for at, pos in ring.items()) for pin, ring in rings.items()}
    for r in scored:
        v, options = vote[r["id"]], []
        base, pos = (v.a, v.pos_a) if places[v.a].type in study.free else (v.b, v.pos_b)
        kind, ring = places[base].type, rings[r["record"]]
        turn = int(v.mark, 16) % len(ring)
        for _, n, q in ring[turn:] + ring[:turn]:
            other = places[n].type
            if text.where[q] != text.where[pos] and other != kind:
                member = four(kinds, kind, other)
                if all(member) and study.neutral(study.sound(text, kind, other, pos, q)):
                    options.append((n, member))
                    words.update(k for m in member for k in m)
                    if len(options) == tries:
                        break
        plans.append((r, base, options))
    index, used, out = Index(text, words), set(), []
    for r, base, options in plans:
        target, good = strength([r["xu"], r["xv"], r["yu"], r["yv"]]), []
        for turn, (n, member) in enumerate(options):
            both = frozenset((places[base].type, places[n].type))
            if both not in used:
                counts = index.links(member, places[base].families | places[n].families)
                ratio, clear = lean(counts)
                if clear >= cut:
                    good.append((abs(strength(counts) - target), turn, n, both, counts, ratio))
        for _, _, n, both, counts, ratio in sorted(good)[:most]:
            if both not in used:
                used.add(both)
                out.append({
                    "id": r["id"], "base": base, "partner": n, "pair_a": study.title(places[base].type),
                    "pair_b": study.title(places[n].type), "xu": counts[0], "xv": counts[1], "yu": counts[2], "yv": counts[3],
                    "ratio": ratio, "marks": marks(places, base, n),
                })
    return out


def marks(places, a, b):
    """The two places by their hashes, never read back as a number."""
    return f"{places[a].mark[:12]}-{places[b].mark[:12]}"


def strength(n):
    """The ratio in standard errors, without its sign."""
    return abs(math.log((n[0] + 0.5) * (n[3] + 0.5) / ((n[1] + 0.5) * (n[2] + 0.5)))) / math.sqrt(sum(1 / (c + 0.5) for c in n))


# The count


class Count:
    """Scored combinations as edges over one set of shuffles.

    Only edges that the shuffle can move are compared. So the denominator is fixed before any
    score is opened.
    """

    def __init__(self, study, text, places, chosen, rows):
        self.study, self.places, self.types = study, places.all, [p.type for p in places.all]
        self.where = {n: p for v in chosen for n, p in ((v.a, v.pos_a), (v.b, v.pos_b))}
        self.used = set(self.where)
        if not study.rules.voting:
            self.used |= {n for n, p in enumerate(places.all) if p.type in study.free and p.order is not None}
        self.shuffles = Shuffles(places.all, self.used, study.free, study.title)
        self.all, self.rows, self.edges, self.keys = [], [], [], []
        for v, r in zip(chosen, rows):
            edge = v.a, v.b, int(r["ratio"] < 0)
            self.all.append((r, edge))
            if self.shuffles.moves(edge):
                self.rows.append(r), self.edges.append(edge)
                self.keys.append((self.types[v.a], self.types[v.b], "f" + text.record(v.pos_a)[1]))

    def compare(self, some=None):
        """Written orders against the shuffles, for all edges or for some of them."""
        some = range(len(self.edges)) if some is None else some
        return self.shuffles.compare([self.edges[i] for i in some], [self.keys[i] for i in some])

    def orders(self):
        """Every scored combination with its positions, counts, orders and vote."""
        s = self.shuffles
        return [
            {**r, "order_a": self.places[e[0]].order, "order_b": self.places[e[1]].order, "in_step": s.seen(e),
             "expected": round(s.hope(e), 6), "can_move": int(s.moves(e))}
            for r, e in self.all
        ]


def main_count(study, before, folded):
    """The votes that the fold stage chose to score."""
    chosen, rows = matched(study, before)
    ids = {r["id"] for r in rows_of(folded / "scored.csv")}
    both = [(v, r) for v, r in zip(chosen, rows) if r["id"] in ids]
    return Count(study, study.text, study.places, [v for v, _ in both], [r for _, r in both])


def sound_count(study, before, cuts, measure):
    """The same count and shuffle where sound does take a side, with sound in place of sense."""
    both = [(v, {**r, "ratio": r[measure]}) for v, r in zip(*matched(study, before)) if r[measure] and cuts["languages"][r["passage"]]]
    return Count(study, study.text, study.places, [v for v, _ in both], [r for _, r in both]).compare()


class Safeguards:
    """Three counts that a pass must survive. They can take it away and never give one."""

    CUSTOM, DISTANT, FORM = "balanced over custom", "neighbours against distant pairs", "shuffled within written form"

    def __init__(self, study, count, far):
        edges, shuffles = count.edges, count.shuffles
        at, near, self.far = {r["id"]: i for i, r in enumerate(count.rows)}, {}, []
        for f in far:
            edge = f["base"], f["partner"], int(f["ratio"] < 0)
            if f["marks"] != marks(count.places, *edge[:2]):
                sys.exit("The distant partners do not match the places rebuilt from the collection.")
            if f["id"] in at and shuffles.moves(edge):
                near[at[f["id"]]] = True
                self.far.append(edge)
        lists = list(near), list(range(len(edges), len(edges) + len(self.far)))
        fine = Shuffles(count.places, count.used, study.free, study.title, by_form=True)
        self.checks = {
            self.CUSTOM: balanced(shuffles, edges),
            self.DISTANT: Weighed(shuffles, edges + self.far, lists, [len(lists[1]), -len(lists[0])]),
            self.FORM: Weighed(fine, edges, [[i for i, e in enumerate(edges) if fine.moves(e)]], [1]),
        }

    def told(self, flags):
        return {name: check.told(flags) for name, check in self.checks.items()}

    def hold(self, flags):
        """flags tell which edges are in step, the neighbours first and then the distant pairs."""
        enough = min(map(len, self.checks[self.DISTANT].lists)) >= ENOUGH
        return {name: check.p(flags) <= 0.05 and (enough or name != self.DISTANT) for name, check in self.checks.items()}


def gate(count, hopes, flags, limits):
    """The plan's three conditions in the searched part, and the gain without twenty pairs."""
    parts = [f - h for f, h in zip(flags, hopes)]
    trimmed = trim(count.edges, parts, count.types)
    return {
        "p_at_most_.01": limits["needed"] is not None and sum(flags) >= limits["needed"],
        "habit_at_least_one_in_ten": limits["floor"] is not None and math.fsum(parts) / len(parts) >= limits["floor"],
        "gain_without_twenty": trimmed > 0,
    }, trimmed


def plant(args):
    """Fix every limit before the score is opened."""
    before, folded = opened((args.census, "census"), (args.fold, "fold"))
    out, study, facts = fresh(args.out), Study.of(args), load(folded / "fold.json")
    count, level = main_count(study, before, folded), facts["levels"][str(facts["cut_off"])]
    limits = {"scored": len(count.all), "denominator": len(count.edges), "accuracy": level["folded"]["share"]}
    if count.edges:
        limits.update(planted(study, count, level, rows_of(folded / "distant.csv"), args.trials))
    limits["sound_as_planned"] = sound_count(study, before, facts["cuts"], "sound")
    limits["sound_last_letter"] = sound_count(study, before, facts["cuts"], "last")
    write(out / "limits.json", limits)
    seal(out, "plant", before, folded)


def planted(study, count, level, far, trials):
    """Habits set in step on purpose, against the shuffles that the score will meet."""
    edges, shuffles, right = count.edges, count.shuffles, level["folded"]["share"]
    n, hopes, totals = len(edges), list(map(shuffles.hope, edges)), shuffles.totals(edges)
    mean = math.fsum(hopes) / n
    limits = {
        "mean_of_shuffles": mean, "spread_of_shuffles": math.sqrt(math.fsum((t - mean * n) ** 2 for t in totals) / len(totals)) / n,
        "needed": least(totals, 0.01), "floor": 0.1 * (right - mean) if right - mean >= MARGIN else None, "planted": {},
    }
    guard = Safeguards(study, count, far)
    planter = Planter(shuffles, edges, count.where, guard.far)
    for habit in LEVELS:
        tried = []
        for t in range(trials):
            flags = planter.trial(habit / 100, right, generator("plant", habit, t), t)
            three = gate(count, hopes, flags[:n], limits)[0]
            tried.append((
                sum(flags[:n]) / n - mean, three["p_at_most_.01"], all(three.values()),
                all(three.values()) and all(guard.hold(flags).values()),
            ))
        names = "mean_gain", "p_reached", "all_three_reached", "safeguards_too"
        limits["planted"][habit] = {name: math.fsum(column) / trials for name, column in zip(names, zip(*tried))}
    limits["smallest_found"] = next((h for h in LEVELS if limits["planted"][h]["p_reached"] >= 0.8), None)
    return {**limits, **quarter(planter, level, n, mean, 10 * trials)}


def quarter(planter, level, n, mean, trials):
    """The score that a net habit of one in four would seldom fall to, or why none can be given."""
    phrases, low = level["phrases"], min(level["folded"]["low"], level["phrases"]["low"])
    if phrases["n"] < ENOUGH:
        why = f"Only {phrases['n']} real phrases with a known sorting can be measured, so accuracy on real pairs is unknown and no habit can be excluded."
        return {"against": None, "why_no_against": why}
    if low <= 0.5:
        return {"against": None, "accuracy_low": low, "why_no_against": "The lower limit of the accuracy does not exceed one half, so no habit can be excluded."}
    scores = sorted(sum(planter.trial(0.25, low, generator("against", t), t % planter.shuffles.rounds)[:n]) for t in range(trials))
    return {
        "against": scores[max(0, int(0.05 * trials) - 1)] - 1,  # fewer than one trial in twenty scores as low
        "accuracy_low": low, "gain_of_planted_quarter": math.fsum(scores) / trials / n - mean,
    }


def score(args):
    """Open the searched part once."""
    before, folded, fixed = opened((args.census, "census"), (args.fold, "fold"), (args.plant, "plant"))
    out, study, facts, limits = fresh(args.out), Study.of(args), load(folded / "fold.json"), load(fixed / "limits.json")
    count = main_count(study, before, folded)
    if len(count.edges) != limits["denominator"]:
        sys.exit("The denominator has changed since the limits were fixed.")
    if not count.edges:
        sys.exit("Nothing can be scored. The count is inconclusive.")
    guard, shuffles, main = Safeguards(study, count, rows_of(folded / "distant.csv")), count.shuffles, count.compare()
    flags = list(map(shuffles.seen, count.edges + guard.far))
    three, trimmed = gate(count, list(map(shuffles.hope, count.edges)), flags[: main["n"]], limits)
    lost = sum(r["clear"] >= facts["cut_off"] for r in scorable(study, rows_of(before / "disputed.csv"), facts["cuts"]))
    totals = shuffles.totals(count.edges)
    swing = [upper(main["in_step"] + side * lost / 2, totals) for side in (1, -1)]
    split = "copies that disagree on order"
    holds = {**guard.hold(flags), split: (swing[0] <= 0.01) == (swing[1] <= 0.01)}
    result = {
        **verdict(main, three, limits, facts["cuts"], holds, lost), "rules": args.rules.name, "main": main,
        "planned_conditions": three, "gain_without_twenty": trimmed, "safeguards_hold": holds,
        "safeguards": {**guard.told(flags), split: {"n": lost, "p_if_all_in_step": swing[0], "p_if_all_out": swing[1]}},
        "parts": parts_of(count, facts["cuts"]["kinds"]), "limits": limits,
    }
    write(out / "result.json", result)
    table(out / "orders.csv", count.orders())
    table(out / "copies-that-disagree.csv", disagreeing(study))
    seal(out, "score", before, folded, fixed)
    print(json.dumps({k: result[k] for k in ("verdict", "why", "statement", "net_quarter", "reserve_unlocked")}, ensure_ascii=False, indent=1))


def verdict(main, three, limits, cuts, holds, lost):
    """The gate logic of decisions.md."""
    why, lead = [], limits["accuracy"] - limits["mean_of_shuffles"]
    if main["n"] < 1000:
        why.append(f"only {main['n']} combinations can be scored")
    if limits["accuracy"] < 0.55:
        why.append(f"accuracy on folded prose is {limits['accuracy']:.3f}")
    if limits["floor"] is None:
        why.append("the accuracy leads the shuffled mean by less than three points, so the planned habit has no meaning")
    if limits["smallest_found"] is None:
        why.append("no planted habit up to one in three is found in 80 of 100 trials")
    if limits["sound_as_planned"].get("p", 1) > 0.01:
        why.append("the sound count does not reach .01")
    if not cuts["passed"]["Arabic"]:
        why.append("the cutting check fails for Arabic")
    passed, crossed = all(three.values()), main["p_out_of_step"] <= 0.01
    habit, most = (main["gain"] / lead, main["interval"][1] / lead) if lead >= MARGIN else (None, None)
    first = (
        "inconclusive" if why else "support" if passed else "out of step" if crossed
        else "against" if most < 0.25 else "inconclusive"
    )
    low_score = limits["against"] is not None and main["in_step"] + lost / 2 <= limits["against"]
    if not why and not passed and not crossed:
        if main["p"] <= 0.01:
            why.append("the gain is more than chance and too small or too narrow: " + ", ".join(k.replace("_", " ") for k, v in three.items() if not v))
        elif limits["against"] is None:
            why.append("the gain may be chance, and no habit can be excluded either")
        elif not low_score:
            why.append("the gain may be chance, and a net habit of one in four would also score this low at times")
    if why:
        name = "inconclusive"
    elif passed and all(holds.values()):
        name = PASSED
    elif passed:
        name = "passes as planned, but a safeguard leaves another explanation open"
        why = [f"fails: {k}" for k, v in holds.items() if not v]
    elif crossed:
        name = "out of step, which counts against two columns"
    else:
        name = "against a net habit of one in four"
    gain, low, high = (100 * x for x in (main["gain"], *main["interval"]))
    return {
        "verdict": name, "why": why, "reserve_unlocked": name == PASSED,
        "statement": f"Beyond each pair's usual order, neighbours agreed with the counts {gain:+.2f} points more often than shuffled orders (95% interval {low:+.2f} to {high:+.2f}, one-sided p = {main['p']:.4f}, {main['n']} combinations).",
        "net_quarter": limits.get("why_no_against") or (
            "A net habit of one in four, planted under the assumptions in decisions.md, would "
            + ("score this low in fewer than one trial in twenty." if low_score else "score this low in at least one trial in twenty.")
        ),
        "as_first_planned": {
            "verdict": first, "habit": habit, "upper_limit": most,
            "note": "Gain divided by the lead of folded accuracy over the shuffled mean. It would measure a habit only if real neighbours were sorted as well as folded prose and none were crossed on purpose. Neither can be checked, so it says nothing about purpose or about how common a habit is.",
        },
    }


def parts_of(count, kinds):
    """Named subsets over the same shuffles. They isolate a cause or report a group."""
    common = {p for p, _ in Counter(r[s] for r in count.rows for s in ("pair_a", "pair_b")).most_common(20)}

    def plain(r):
        return all(kinds.get(r[f"pair_{s}"]) == ["N", "N"] for s in "ab" if r[f"free_{s}"])

    tests = {
        "Báb": lambda r: r["author"] == "BB", "Bahá’u’lláh": lambda r: r["author"] == "BH",
        "Arabic passages": lambda r: r["passage"] == "Arabic", "Persian passages": lambda r: r["passage"] == "Persian",
        "one word a side": lambda r: r["size_a"] == r["size_b"] == 1, "longer members": lambda r: max(r["size_a"], r["size_b"]) > 1,
        "first neighbours of a passage": lambda r: r["first"], "later neighbours": lambda r: not r["first"],
        "a pronoun on either pair": lambda r: "pronoun" in (r["form_a"], r["form_b"]),
        "no pronoun": lambda r: "pronoun" not in (r["form_a"], r["form_b"]),
        "quoted in another family": lambda r: r["quoted"], "not quoted": lambda r: not r["quoted"],
        "without the twenty commonest pairs": lambda r: not {r["pair_a"], r["pair_b"]} & common,
        "all four links alike in sound": lambda r: r["even"], "both columns hold": lambda r: r["held"] == 1,
        "one column only": lambda r: r["held"] == 0, "neither opposites, ranked nor echoes": plain,
    }
    return {name: count.compare([i for i, r in enumerate(count.rows) if test(r)]) for name, test in tests.items()}


def disagreeing(study):
    """Every typed copy of a place whose copies do not have the same order."""
    out = []
    for p, n in zip(study.text.pairs, study.places.of):
        if study.places.all[n].order is None:
            pin, number, word = study.text.address(p.pos)
            title = study.title(p.type)
            out.append({"passage": n, "pair": title, "first": title.split(" / ")[p.order], "record": pin, "paragraph": number, "word": word})
    return sorted(out, key=lambda r: (r["passage"], r["record"], r["paragraph"], r["word"]))


def other(args, stage):
    """The same count on 'Abdu'l-Bahá, or on the reserve once it is unlocked.

    Words, free pairs and counts all come from the searched part.
    """
    before, folded, scored = opened((args.census, "census"), (args.fold, "fold"), (args.score, "score"))
    result = load(scored / "result.json")
    if stage == "reserve" and not result["reserve_unlocked"]:
        sys.exit(f"The reserve stays closed. Searched part: {result['verdict']}.")
    out, study, facts = fresh(args.out), Study.of(args), load(folded / "fold.json")
    if stage == "reserve":
        ids, places = {r["id"] for r in rows_of(folded / "scored.csv")}, study.places.all
        kinds = [(places[v.a].type, places[v.b].type) for v, r in zip(*matched(study, before)) if r["id"] in ids]
        banned, records = {(min(k), max(k)) for k in kinds}, study.source.records("reserve")
    else:
        banned, records = frozenset(), study.source.other_author()
    text = study.lay(study.read(records)).finish(study.text.recurrent)
    places = Places(text, known=study.text)
    book, _, why = votes(text, places, study.free, banned)
    found, rows = study.describe(text, places, book, "R" if stage == "reserve" else "A")
    ids = {r["id"] for r in scorable(study, rows, facts["cuts"]) if r["clear"] >= facts["cut_off"]}
    both = [(v, r) for v, r in zip(found, rows) if r["id"] in ids]
    count = Count(study, text, places, [v for v, _ in both], [r for _, r in both])
    edges, shuffles, main = count.edges, count.shuffles, count.compare()
    data = {"left_out": {**why, "copies of the searched part": places.copied}, "scored": len(both), "main": main}
    if edges:
        hopes, n = list(map(shuffles.hope, edges)), len(edges)
        data["gain_without_twenty"] = trim(edges, [shuffles.seen(e) - h for e, h in zip(edges, hopes)], count.types)
        data[Safeguards.CUSTOM] = balanced(shuffles, edges).told(list(map(shuffles.seen, edges)))
    if stage == "author":
        data["does_the_same"] = (
            "yes" if main.get("p", 1) <= 0.05 else "no" if edges and main["interval"][1] < result["main"]["gain"] else "cannot tell"
        )
    else:
        data["confirmed"] = bool(edges) and main["p"] <= 0.05 and data["gain_without_twenty"] > 0
        if edges:
            needed, planter, reached = least(shuffles.totals(edges), 0.05), Planter(shuffles, edges, count.where), []
            for t in range(args.trials):
                flags = planter.trial(0.25, result["limits"]["accuracy"], generator("reserve", t), t)
                hit = needed is not None and sum(flags) >= needed
                reached.append((hit, hit and trim(edges, [f - h for f, h in zip(flags, hopes)], count.types) > 0))
            data["planted_quarter"] = dict(zip(("p_reached", "both_reached"), (sum(c) / args.trials for c in zip(*reached))))
    write(out / "result.json", data)
    table(out / "orders.csv", count.orders())
    seal(out, stage, before, folded, scored)
    print(json.dumps({k: data[k] for k in ("main", "confirmed", "does_the_same") if k in data}, ensure_ascii=False, indent=1))


def report(args):
    """Put the finished stages side by side and say what the plan's table and the gates allow."""
    stages = [(args.score, "score"), (args.author, "author"), (args.reserve, "reserve"), (args.sorting, "sorting")]
    stages = [(path, stage) for path, stage in stages if path]
    opened(*stages)
    given = {stage: load(Path(path) / "result.json") for path, stage in stages}
    count = given.pop("score")
    beside = [load(opened((path, "score")) / "result.json") for path in args.beside]
    passed, reserve = count["verdict"] == PASSED, given.get("reserve", {}).get("confirmed")
    sorted_well, parts = given.get("sorting", {}).get("verdict") == "passes", count["parts"]
    two = {
        name: "too few to tell" if parts[name]["n"] < ENOUGH else "yes" if parts[name]["p"] <= 0.05 else "no"
        for name in ("both columns hold", "neither opposites, ranked nor echoes")
    }
    says = []
    if not passed:
        says.append(f"Searched part: {count['verdict']}.")
        says += [f"Reason: {why}." for why in count["why"]]
    elif reserve is None:
        says.append("The searched part passes. The reserve is unlocked and has not been opened.")
    elif reserve:
        says.append("Both parts pass.")
    else:
        found = 100 * given["reserve"].get("planted_quarter", {"both_reached": 0})["both_reached"]
        says.append(f"Not confirmed: the searched part passes and the reserve fails. In {found:.0f} of 100 trials the reserve would have found a net habit of one in four.")
    if passed and given.get("author", {}).get("does_the_same") == "yes":
        says.append("‘Abdu’l-Bahá does the same, so it is a shared art of prose.")
    if passed and "sorting" in given and not sorted_well:
        says.append("A habit of order, and no second text.")
    if passed and set(two.values()) != {"yes"}:
        says.append("Opposites, ranked pairs, echoes or a single column may account for the gain. No second text may be claimed.")
    due = passed or sorted_well
    says.append("Reading step 2 is due." if due else "Reading step 2 is not due: neither the count nor the sorting passes.")
    first = count["as_first_planned"]
    share = "undefined" if first["habit"] is None else f"{100 * first['habit']:.0f}%, upper limit {100 * first['upper_limit']:.0f}%"
    out = fresh(args.out)
    write(out / "report.json", {"says": says, "two_columns": two, "step_2_due": due, "count": count, **given, "beside": beside})
    lines = ["# What the stages allow", "", *[f"- {s}" for s in says], "", count["statement"], "", count["net_quarter"], ""]
    lines += [f"By the plan's first wording of the verdict, on this count: {first['verdict']} (habit {share}). {first['note']}", ""]
    for old in beside:
        name = old["as_first_planned"]["verdict"] if old["rules"] == "plan" else old["verdict"]
        lines += [f"For comparison only, with `--rules {old['rules']}`: {name}. {old['statement']}", ""]
    lines += ["| Searched part | n | Gain, points | One-sided p |", "|---|---:|---:|---:|"]
    for name, p in [("**All**", count["main"]), *parts.items()]:
        lines.append(f"| {name} | {p['n']} | {100 * p['gain']:+.2f} | {p['p']:.4f} |" if p["n"] else f"| {name} | 0 | | |")
    lines += ["", "Only the first row decides.", "", "| A pass must survive | Holds |", "|---|---|"]
    lines += [f"| {k} | {'yes' if v else 'no'} |" for k, v in count["safeguards_hold"].items()]
    lines += [f"| *For two columns:* {k} | {v} |" for k, v in two.items()]
    lines += ["", "How often a planted net habit is found, and so how much a miss or a failed safeguard can mean:", ""]
    lines += ["| Planted habit | p ≤ .01 | All three conditions | Safeguards too |", "|---|---:|---:|---:|"]
    for habit, found in count["limits"]["planted"].items():
        lines.append(f"| {habit}% | " + " | ".join(f"{100 * found[k]:.0f}%" for k in ("p_reached", "all_three_reached", "safeguards_too")) + " |")
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    seal(out, "report", *[Path(path) for path, _ in stages])
    print("\n".join(says))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rules", default="guarded", choices=RULES, help="for comparison only: plan is the first wording, short takes five shared words for a copy")
    parser.add_argument("--changed", metavar="REASON", help="go on although a program changed, and log why")
    stages = parser.add_subparsers(dest="stage", required=True)
    needs = {
        "debug": (), "census": (), "fold": ("census", "cuts"), "plant": ("census", "fold"), "score": ("census", "fold", "plant"),
        "author": ("census", "fold", "score"), "reserve": ("census", "fold", "score"),
    }
    for name, inputs in needs.items():
        stage = stages.add_parser(name)
        stage.add_argument("collection", help="folder with the 17 pinned archives")
        for i in inputs:
            stage.add_argument(i, help=f"finished {i} folder")
        stage.add_argument("out", help="new folder to write")
        if name == "fold":
            stage.add_argument("--folds", type=int, default=2000, help="folded neighbours in each of five builds")
        if name in ("plant", "reserve"):
            stage.add_argument("--trials", type=int, default=100, help="trials for each planted habit")
    last = stages.add_parser("report")
    last.add_argument("score", help="finished score folder")
    last.add_argument("out", help="new folder to write")
    for name in ("author", "reserve", "sorting"):
        last.add_argument(f"--{name}", help=f"finished {name} folder, if there is one")
    last.add_argument("--beside", nargs="*", default=[], metavar="SCORE", help="finished score folders under other rules")
    args = parser.parse_args()
    args.rules = RULES[args.rules]
    if args.changed:
        CHANGED.append(args.changed)
    if args.stage in ("author", "reserve"):
        other(args, args.stage)
    else:
        {"debug": debug, "census": census, "fold": fold, "plant": plant, "score": score, "report": report}[args.stage](args)


if __name__ == "__main__":
    main()
