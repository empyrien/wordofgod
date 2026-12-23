"""The count, stage by stage. Run from the repository root in the order of commands.md.

    debug    pairs found in the families set aside, to check the cutting by eye
    census   one place for every combination and its four counts, with no order shown
    fold     accuracy on known sortings, the cut-off, distant partners
    plant    the shuffles, the planted habits, the sound count and every limit
    score    the searched part, once
    author   the same count for 'Abdu'l-Bahá
    reserve  the reserve, only if the primary score has unlocked it
    report   the finished stages side by side, and whether reading step 2 is due

What plan.md leaves open is settled in decisions.md. Without --rules a stage belongs to the
primary run. --rules plan or short, before the name of the stage, repeats the count for
comparison. Every stage writes one new folder with a seal, which names its run and every
folder it rests on. A stage refuses folders of another run or with other forebears.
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
from shuffle import (  # noqa: E402
    Planter, Shuffles, Weighed, balanced, even_handed, generator, least, pools, trim, upper,
)
from wording import (  # noqa: E402
    GUARDED, REACH, RULES, SOUNDS, Cutter, Index, Lazy, Names, Places, Text, four, gap, held, lean, neighbours, sounds, spell,
    stretches, tokens, votes,
)

sys.path.append(str(HERE.parent / "all-records"))
import inclusion  # noqa: E402

inv = inclusion.inv
PROGRAMS = "lists.py", "wording.py", "shuffle.py", "study.py", "packet.py"
QUOTED = "hidden-claims", "asked-sentences", "two-oceans", "letter-instructions", "bab-answers"
PASSAGE = "Arabic", "Persian"
FORMS = "bare", "article", "pronoun"
LEVELS = 10, 15, 20, 25, 33  # planted habits, in per cent
MARGIN = 0.03  # least lead of the accuracy over the shuffled mean for a habit to mean anything
LEAST = 1000  # combinations without which the plan calls the count inconclusive
ENOUGH = 100  # least size of any group on which a safeguard or a claim rests
FAR = 50  # a distant partner stands at least this many words away
LOOSE = 3  # words by which folded prose may miss a wanted distance
CHANGED = []  # reasons given with --changed

PASSED = "passes in the searched part"
UNSAFE = "passes as planned, but a safeguard does not hold"
CROSSED = "less agreement than shuffled orders"
LITTLE = "less net agreement than a uniform planted habit of one in four"
OPEN = "inconclusive"
MEANING = {
    PASSED: "The order of pairs answers to their neighbours beyond custom, sound, form and genre, as far as these checks reach. That alone shows no second text.",
    UNSAFE: "The planned count passes, and another explanation stays open or could not be examined.",
    CROSSED: "The plan counts this against two columns. It proves no chain and does not rule out two columns in some passages.",
    LITTLE: "This limits the net effect that this measure can see, if every place shared one habit and one accuracy. It says nothing about intention, about how many passages have two fitting readings, or about steps and crossings that cancel.",
    OPEN: "No conclusion either way.",
}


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


def load(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def fresh(path):
    """Make a new folder. An existing one is never touched."""
    path = Path(path)
    if path.exists():
        sys.exit(f"{path} exists. Choose a new destination.")
    path.mkdir(parents=True)
    return path


def run_of(rules):
    return "primary" if rules.name == "guarded" else f"comparison {rules.name}"


def seal(out, stage, run, *before, borrowed=(), collection=None):
    """Log what a stage wrote, in which run, with which programs, and all it rests on.

    The first stages rest on the collection alone. No path or date goes in, so an exact
    repetition gives the same seal.
    """
    rests, changed = {"collection": collection} if collection else {}, list(CHANGED)
    for b in before:
        note = load(b / "seal.json")
        rests.update({**note["rests"], note["stage"]: digest(b / "seal.json")})
        changed += [reason for reason in note["changed"] if reason not in changed]
    write(out / "seal.json", {
        "stage": stage, "run": run, "files": {str(p.relative_to(out)): digest(p) for p in sorted(out.rglob("*")) if p.is_file()},
        "programs": {n: digest(HERE / n) for n in PROGRAMS}, "changed": changed, "rests": rests,
        "borrowed": {load(b / "seal.json")["stage"]: digest(b / "seal.json") for b in borrowed},
    })
    print(f"{stage} ({run} run): {out}")


def finished(path, stage, strict=False):
    """Take one finished stage. Refuse a changed file or program.

    --changed excuses a changed program and nothing else. strict accepts no excuse.
    """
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
    if changed and (strict or not CHANGED):
        sys.exit(f"Changed since {path}: {', '.join(changed)}." + ("" if strict else " Repeat with --changed REASON to go on."))
    if strict and note["changed"]:
        sys.exit(f"{path} rests on programs that were changed on the way: {'; '.join(note['changed'])}.")
    return path, note


def opened(run, *given, strict=False):
    """Take finished stages as (folder, stage), all of one run and with the same forebears."""
    paths, rests = [], defaultdict(dict)
    for path, stage in given:
        path, note = finished(path, stage, strict)
        if note["run"] != run:
            sys.exit(f"{path} belongs to the {note['run']} run, not to the {run} run.")
        paths.append(path)
        for name, value in {**note["rests"], stage: digest(path / "seal.json")}.items():
            rests[name].setdefault(value, path)
    for name, holders in rests.items():
        if len(holders) > 1:
            sys.exit(f"These folders do not belong together. They rest on different {name} folders: {', '.join(map(str, holders.values()))}.")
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

    def label(self):
        """What the parts depend on: the archives, the families and the ones set aside."""
        told = inv.SNAPSHOT["sha256"], sorted((pin, r["main"]) for pin, r in inclusion.GROUPS.items()), sorted(self.aside)
        return sha256(json.dumps(told, ensure_ascii=False).encode()).hexdigest()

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
        """Number the words of every stretch, and check each first paragraph against normalize."""
        out, number = [], self.toks.__getitem__
        for pin, family, author, language, paragraphs in records:
            lines = []
            for n, raw in enumerate(paragraphs, 1):
                parts = stretches(raw, guarded=self.rules.guarded)
                if n == 1 and [w for words, _, _ in parts for w in words] != inv.normalize(raw).split():
                    sys.exit(f"{pin}: the word table differs from the project's normalize.")
                lines.append((n, [(list(map(number, words)), before, after) for words, before, after in parts]))
            out.append((pin, family, author, language, lines))
        return sorted(out, key=lambda r: r[0])

    def _vocabulary(self, records):
        """In how many families of the searched part does each spelled word stand?"""
        spelled, seen = Names(), defaultdict(set)
        form = Lazy(lambda t: spelled[spell(self.toks.words[t])])
        for _, family, _, _, lines in records:
            for _, parts in lines:
                for ids, _, _ in parts:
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
        n = index.links(vote.words, vote.bars, a.families | b.families if text is self.text else frozenset())
        side, errors, ratio, clear = lean(n)
        pin, number, word_a = text.address(vote.pos_a)
        return {
            "id": name, "record": pin, "paragraph": number, "word_a": word_a, "word_b": text.address(vote.pos_b)[2],
            "author": a.author, "language": a.language,
            "passage": PASSAGE[max(a.tag, b.tag)], "pair_a": self.title(a.type), "pair_b": self.title(b.type),
            "size_a": size[0], "size_b": size[1], "form_a": FORMS[min(2, max(a.form))], "form_b": FORMS[min(2, max(b.form))],
            "gap": vote.gap, "apart": vote.apart, "first": vote.first, "quoted": int(max(len(a.families), len(b.families)) > 1),
            "free_a": int(a.type in self.free), "free_b": int(b.type in self.free),
            "xu": n[0], "xv": n[1], "yu": n[2], "yv": n[3], "side": side, "errors": f"{errors:.4f}", "ratio": f"{ratio:.4f}", "clear": clear,
            **self.sound(text, a.type, b.type, vote.pos_a, vote.pos_b),
            "held": int(held(index, vote.words, n)) if max(size) == 1 else -1, "mark": vote.mark,
        }

    def sound(self, text, a, b, pos_a, pos_b):
        """The sorting that sound would prefer for two kinds of pair at two places."""
        one, two = self.types.words[a], self.types.words[b]
        forms = text.form[pos_a + len(one[0]) - 1], text.form[pos_b + len(two[0]) - 1]
        return sounds(self.names, [m[-1] for m in one + two], forms, text.tag[pos_a] or text.tag[pos_b])

    def neutral(self, sound):
        """Sound takes no side."""
        return not any(sound[m] for m in (SOUNDS if self.rules.guarded else SOUNDS[:1]))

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
        mid, end, para = p.pos + p.size, p.pos + 2 * p.size, text.paras[p.para]
        lines.append({
            "record": pin, "paragraph": number, "word": word, "passage": PASSAGE[text.tag[p.pos]],
            "before": words(max(p.pos - 5, para.start), p.pos), "first": words(p.pos, mid),
            "second": words(mid, end), "after": words(end, min(end + 5, para.end)),
        })
    table(out / "pairs.csv", lines)
    write(out / "tally.json", tallied(text))
    table(out / "gaps.csv", gaps_of(text))
    seal(out, "debug", run_of(args.rules), collection=study.source.label())


def tallied(text):
    return {f"{why}, {tag}": n for (why, tag), n in sorted(text.tally.items())}


def gaps_of(text):
    """Every explicit gap, by record, paragraph and the number of words before it."""
    return [{"record": pin, "paragraph": n, "after_word": word, "sign": str(sign), "text_missing": int(sign.omits)} for pin, n, word, sign in text.gaps]


def census(args):
    """Choose one place for each combination and count which word goes with which."""
    out, study = fresh(args.out), Study.of(args)
    text, places = study.text, study.places
    index = study.index(study.votes.values(), study.disputed.values())
    _, rows = study.describe(text, places, study.votes, "V", index)
    _, lost = study.describe(text, places, study.disputed, "D", index)
    table(out / "votes.csv", rows)
    table(out / "disputed.csv", lost)
    table(out / "gaps.csv", gaps_of(text))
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
        "run": run_of(args.rules), "records": len(text.records), "words": sum(p.end - p.start for p in text.paras),
        "families": len({r[1] for r in text.records}), "set_aside": sorted(study.source.aside),
        "gaps": {"paragraphs": len({g[:2] for g in text.gaps}), "signs": dict(Counter(str(g[3]) for g in text.gaps).most_common())},
        "passages_of_four_pairs": sum(len(chain) > 3 for chain in neighbours(text)),
        "each_place_of_and": tallied(text), "combinations_left_out": dict(study.why), "groups": counts,
    })
    chars = Counter(c for t in study.toks.words for c in t)
    write(out / "letters.json", {f"{c} U+{ord(c):04X}": n for c, n in chars.most_common()})
    seal(out, "census", run_of(args.rules), collection=study.source.label())


def matched(study, before):
    """Pair the saved facts with the votes rebuilt from the collection. They must agree."""
    if load(before / "seal.json")["rests"]["collection"] != study.source.label():
        sys.exit("The census read other archives, families or families set aside.")
    chosen, rows = sorted(study.votes.values(), key=lambda v: v.mark), rows_of(before / "votes.csv")
    if [v.mark for v in chosen] != [r["mark"] for r in rows]:
        sys.exit("The votes rebuilt from the collection differ from the census.")
    return chosen, rows


class Folds:
    """Neighbours made from two genuine texts by one author, so that the right sorting is known."""

    def __init__(self, study, rows):
        self.study, self.text, self.dropped = study, study.text, Counter()
        text = self.text
        self.member = {k for p in text.pairs for m in study.types.words[p.type] for k in m}
        self.at, homes = defaultdict(lambda: array("I")), defaultdict(set)
        for para in text.paras:
            _, home, author, _ = text.records[para.record]
            for tag in (0, 1) if para.end - para.start >= 20 else ():
                some = [p for p in range(para.start, para.end) if text.tag[p] == tag]
                if some:
                    self.at[author, tag].extend(some)
                    homes[author, tag].add(home)
        cases = [(r["author"], int(r["passage"] == "Persian"), r["apart"]) for r in rows]
        self.cases = [c for c in cases if len(homes[c[:2]]) >= 10]
        if not self.cases:
            sys.exit("Too little text for folded prose.")

    def stretch(self, rng, author, tag, other=None, size=40):
        """Up to this many words of one stretch by this author, from a place drawn at random."""
        text, at = self.text, self.at[author, tag]
        while True:
            p = at[int(rng.random() * len(at))]
            para = text.paras[text.where[p]]
            if text.records[para.record][1] != other:
                lo = max(para.start, min(p, para.end - size))
                return lo, min(lo + size, para.end), text.records[para.record][1]

    def words(self, lo, hi):
        part, key = self.text.part, self.text.key
        return {key[i] for i in range(lo, hi) if not part[i]}

    def walk(self, rng, lo, hi, steps, forms=None):
        """Words of one text at about these distances, if need be alike in form to another's.

        The distances are those within one column, where the other members are not read.
        Every word is a member of some real pair, so that folded sets look like real ones.
        """
        key, form, part = self.text.key, self.text.form, self.text.part
        slots = [i for i in range(lo, hi) if key[i] in self.member and not part[i]]
        turn = int(rng.random() * len(slots)) if slots else 0
        for x in slots[turn:] + slots[:turn]:
            out = [x] if not forms or form[x] == forms[0] else []
            for step in steps:
                near = [
                    u for u in slots if out and u > out[-1] and abs(u - out[-1] - step) <= LOOSE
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
        """x and u from one text, y and v from the most similar of fifty others.

        A case keeps its author, language and distance until it is made, so that hard cases are
        not traded for easy ones. A case given up after fifty tries is counted.
        """
        text, study = self.text, self.study
        for _ in range(1000):
            author, tag, distance = self.cases[int(rng.random() * len(self.cases))]
            for _ in range(50):
                lo, hi, home = self.stretch(rng, author, tag)
                one = self.walk(rng, lo, hi, [distance])
                if not one:
                    continue
                other = self.similar(rng, author, tag, home, lo, hi)
                forms = text.form[one[0]], text.form[one[1]]
                two = self.walk(rng, *other[:2], [distance], forms)
                keys = [text.key[p] for p in (one[0], two[0], one[1], two[1])] if two else []
                if len(set(keys)) == 4 and study.neutral(sounds(study.names, keys, forms, tag)):
                    return one, two, keys, (home, other[2]), distance
            self.dropped[f"{author} {PASSAGE[tag]}"] += 1
        sys.exit("Folded prose cannot be made from this text.")


def counted(study, keys, n):
    """Four words x, y, u, v and their counts. The right sorting has x with u."""
    side, errors, _, clear = lean(n)
    words = (study.names.words[k] for k in keys)
    return {**dict(zip(("x", "y", "u", "v", "xu", "xv", "yu", "yv"), (*words, *n))), "side": side, "errors": f"{errors:.4f}", "clear": clear}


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
                if cuts["languages"][PASSAGE[p.tag]] and study.neutral(sounds(study.names, keys, forms, p.tag)):
                    n = index.links([frozenset([k]) for k in keys], skip=p.families)
                    out.append({"source": p.home, "other": p.home, **counted(study, keys, n)})
                break
        if len(out) == most:
            break
    return out


def accuracy(rows, k, real):
    """Share sorted rightly at this cut-off, if the rows were as clear as the real neighbours.

    real counts real neighbours at each level. A level without any made case counts one half.
    The limits allow for cases that share either of their two sources.
    """
    rows = [r for r in rows if r["clear"] >= k and real[r["clear"]]]
    n, whole = Counter(r["clear"] for r in rows), sum(real[c] for c in range(k, 3))
    if not rows:
        return {"n": 0, "share": 0.0, "low": 0.0, "high": 1.0, "unweighted": 0.0}
    right = {c: sum(r["side"] > 0 for r in rows if r["clear"] == c) / n[c] for c in n}
    value = math.fsum(real[c] / whole * right.get(c, 0.5) for c in range(k, 3))
    parts = [(r, real[r["clear"]] / whole / n[r["clear"]] * ((r["side"] > 0) - right[r["clear"]])) for r in rows]

    def by(*fields):
        sums = defaultdict(list)
        for r, d in parts:
            sums[tuple(r[f] for f in fields)].append(d)
        return math.fsum(math.fsum(ds) ** 2 for ds in sums.values())

    one, two, both = by("source"), by("other"), by("source", "other")
    error = 1.96 * math.sqrt(max(one, two, one + two - both))
    return {"n": len(rows), "share": value, "low": value - error, "high": value + error, "unweighted": sum(r["side"] > 0 for r in rows) / len(rows)}


def scorable(study, rows, cuts):
    """Order plays no part here: a direction, no side taken by sound, a language that is counted."""
    return [r for r in rows if r["clear"] >= 0 and study.neutral(r) and cuts["languages"][r["passage"]]]


def fold(args):
    """Measure the counts on known sortings, fix the cut-off and choose distant partners.

    A comparison run has no cutting check of its own. It borrows the primary run's, and its
    seal says so.
    """
    run = run_of(args.rules)
    if run == "primary":
        before, answered = opened(run, (args.census, "census"), (args.cuts, "cuts"))
    else:
        before, (answered, note) = opened(run, (args.census, "census")), finished(args.cuts, "cuts")
        if note["run"] != "primary" or note["rests"]["collection"] != load(before / "seal.json")["rests"]["collection"]:
            sys.exit(f"{answered} is not the primary run's cutting check for this collection.")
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
            (x, u), (y, v), keys, homes, distance = folds.draw(rng)
            n = index.links([frozenset([k]) for k in keys], skip=frozenset(homes), seeds=((0, text, x, u), (3, text, y, v)))
            made.append({"build": build, "source": homes[0], "other": homes[1], "wanted": distance, "one": u - x, "two": v - y, **counted(study, keys, n)})
    phrases, real, levels = real_phrases(study, index, cuts, args.folds), Counter(r["clear"] for r in usable), {}
    vote = {r["id"]: v for r, v in zip(rows, chosen)}
    # Half of the source families choose the cut-off. The others measure its accuracy.
    half = [int(sha256(f"half/{r['source']}".encode()).hexdigest(), 16) % 2 for r in made]
    for k in (0, 1, 2):
        some = [vote[r["id"]] for r in usable if r["clear"] >= k]
        turn = turnable(study, some)
        n = sum(v.a in turn or v.b in turn for v in some) if args.rules.guarded else len(some)
        chooser = accuracy([r for r, h in zip(made, half) if h], k, real)["share"]
        levels[k] = {
            "real": len(some), "counted": n, "chooser": chooser, "worth": n * max(0.0, chooser - 0.5) ** 2,
            "folded": accuracy([r for r, h in zip(made, half) if not h], k, real),
            "builds": [accuracy([r for r in made if r["build"] == b], k, real)["share"] for b in range(5)], "phrases": accuracy(phrases, k, real),
        }
    # The plan's rule, among the levels that leave enough votes for any result if there are such.
    ample = [k for k in levels if levels[k]["counted"] >= LEAST] if args.rules.guarded else []
    cut = max(ample or levels, key=lambda k: (levels[k]["worth"], -k))
    scored = [r for r in usable if r["clear"] >= cut]
    far = distant(study, scored, vote, cut)
    table(out / "folded.csv", made)
    table(out / "phrases.csv", phrases)
    table(out / "scored.csv", [{"id": r["id"], "mark": r["mark"]} for r in scored])
    table(out / "distant.csv", far)
    near = {r["id"]: r for r in scored}
    write(out / "fold.json", {
        "run": run, "cut_off": cut, "levels": levels, "to_score": len(scored), "clear": dict(sorted(real.items())), "cuts": cuts,
        "distances": {name: math.fsum(r[name] for r in made) / len(made) for name in ("wanted", "one", "two")}, "cases_given_up": dict(folds.dropped),
        "distant": {
            "pairs": len(far), "neighbours": len({f["id"] for f in far}),
            "errors": math.fsum(float(f["errors"]) for f in far) / max(1, len(far)),
            "errors_of_neighbours": math.fsum(float(near[f["id"]]["errors"]) for f in far) / max(1, len(far)),
        },
    })
    seal(out, "fold", run, *([before, answered] if run == "primary" else [before]), borrowed=[] if run == "primary" else [answered])


def turnable(study, chosen):
    """Places whose orders could change hands if these votes were scored. No order is compared."""
    used = {n for v in chosen for n in (v.a, v.b)}
    return {n for _, pool in pools(study.places.all, used, study.free, study.title) for n in pool}


def distant(study, scored, vote, cut, tries=9, most=3):
    """For each scored vote, up to three voting places in other paragraphs of its record.

    The pair that the shuffle can turn stays the same, with the same language of the passage and
    ratios as clear as can be had. Whatever belongs to the work or to its genre, and not to the
    neighbour, should show here as well. Two places that are neighbours in any copy are no
    distant pair, even if other copies of them stand far apart.
    """
    text, places, kinds = study.text, study.places.all, study.types
    movable, close = turnable(study, [vote[r["id"]] for r in scored]), set()
    for chain in neighbours(text):
        for i in chain:
            for j in range(i + 1, chain.stop):
                if gap(text.pairs[i], text.pairs[j]) >= REACH:
                    break
                close.add(frozenset((study.places.of[i], study.places.of[j])))
    rings, plans, words = defaultdict(dict), [], set()
    for r in scored:
        v = vote[r["id"]]
        for n, pos in ((v.a, v.pos_a), (v.b, v.pos_b)):
            rings[r["record"]].setdefault((places[n].mark, n), pos)
    rings = {pin: sorted((*at, pos) for at, pos in ring.items()) for pin, ring in rings.items()}
    for r in scored:
        v, options = vote[r["id"]], []
        ends = [(n, pos) for n, pos in ((v.a, v.pos_a), (v.b, v.pos_b)) if n in movable]
        if not ends:
            continue
        (base, pos), ring = ends[0], rings[r["record"]]
        kind, para, turn = places[base].type, text.paras[text.where[pos]], int(v.mark, 16) % len(ring)
        for _, n, q in ring[turn:] + ring[:turn]:
            other = places[n].type
            if other == kind or places[n].tag != places[base].tag or frozenset((base, n)) in close:
                continue
            if text.paras[text.where[q]].number == para.number or abs(q - pos) < FAR:
                continue
            member, bars = four(kinds, kind, other)
            if all(member) and study.neutral(study.sound(text, kind, other, pos, q)):
                options.append((n, member, bars))
                words.update(k for m in member for k in m)
                if len(options) == tries:
                    break
        plans.append((r, base, options))
    index, taken, out = Index(text, words), set(), []
    for r, base, options in plans:
        target, good = lean([r["xu"], r["xv"], r["yu"], r["yv"]])[1], []
        for turn, (n, member, bars) in enumerate(options):
            both = frozenset((places[base].type, places[n].type))
            if both not in taken:
                counts = index.links(member, bars, places[base].families | places[n].families)
                side, errors, _, clear = lean(counts)
                if clear >= cut:
                    good.append((abs(errors - target), turn, n, both, counts, side, errors))
        for _, _, n, both, counts, side, errors in sorted(good)[:most]:
            if both not in taken:
                taken.add(both)
                out.append({
                    "id": r["id"], "base": base, "partner": n, "pair_a": study.title(places[base].type),
                    "pair_b": study.title(places[n].type), "xu": counts[0], "xv": counts[1], "yu": counts[2], "yv": counts[3],
                    "side": side, "errors": f"{errors:.4f}", "marks": marks(places, base, n),
                })
    return out


def marks(places, a, b):
    """The two places by their hashes, never read back as a number."""
    return f"{places[a].mark[:12]}-{places[b].mark[:12]}"


# The count


class Count:
    """Scored combinations as edges over one set of shuffles.

    Only edges that the shuffle can move are compared. So the denominator is fixed before any
    score is opened.
    """

    def __init__(self, study, text, places, chosen, rows):
        self.study, self.places, self.types, self.usual = study, places.all, [p.type for p in places.all], places.usual()
        self.where = {n: p for v in chosen for n, p in ((v.a, v.pos_a), (v.b, v.pos_b))}
        self.used = set(self.where)
        if not study.rules.guarded:  # the plan shuffles every place of a free pair, voting or not
            self.used |= {n for n, p in enumerate(places.all) if p.type in study.free and p.order is not None}
        self.shuffles = Shuffles(places.all, self.used, study.free, study.title)
        self.all, self.rows, self.edges, self.keys = [], [], [], []
        for v, r in zip(chosen, rows):
            edge = v.a, v.b, int(r["side"] < 0)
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
    wanted = {(r["id"], r["mark"]) for r in rows_of(folded / "scored.csv")}
    both = [(v, r) for v, r in zip(chosen, rows) if (r["id"], r["mark"]) in wanted]
    if len(both) != len(wanted):
        sys.exit("The votes to score are not those of this census.")
    return Count(study, study.text, study.places, [v for v, _ in both], [r for _, r in both])


def sound_count(study, before, cuts, measure):
    """The same count and shuffle where sound does take a side, with sound in place of sense."""
    both = [
        (v, {**r, "side": 1 if r[measure] > 0 else -1}) for v, r in zip(*matched(study, before))
        if r[measure] and cuts["languages"][r["passage"]]
    ]
    return Count(study, study.text, study.places, [v for v, _ in both], [r for _, r in both]).compare()


class Safeguards:
    """Three counts that a pass must survive. They can take it away and never give one."""

    CUSTOM, DISTANT, FORM = "balanced over custom", "neighbours against distant pairs", "shuffled within written form"
    COPIES = "copies that disagree on order"

    def __init__(self, study, count, far, lost):
        edges, shuffles, self.lost = count.edges, count.shuffles, lost
        at, groups, self.far = {r["id"]: i for i, r in enumerate(count.rows)}, defaultdict(list), []
        for f in far:
            edge = f["base"], f["partner"], int(f["side"] < 0)
            if f["marks"] != marks(count.places, *edge[:2]):
                sys.exit("The distant partners do not match the places rebuilt from the collection.")
            if f["id"] in at and shuffles.moves(edge):
                groups[at[f["id"]]].append(len(edges) + len(self.far))
                self.far.append(edge)
        fine = Shuffles(count.places, count.used, study.free, study.title, by_form=True)
        self.size, self.totals = len(edges), sorted(shuffles.totals(edges))
        self.checks = {
            self.CUSTOM: balanced(shuffles, edges, count.usual),
            self.DISTANT: even_handed(shuffles, edges + self.far, groups),
            self.FORM: Weighed(fine, edges, [("all", 1, [i for i, e in enumerate(edges) if fine.moves(e)])]),
        }

    def told(self, flags):
        seen = sum(flags[: self.size])
        swing = {f"p_if_all_{way}": upper(seen + side * self.lost / 2, self.totals) for way, side in (("in_step", 1), ("out", -1))}
        return {**{name: check.told(flags) for name, check in self.checks.items()}, self.COPIES: {"n": self.lost, **swing}}

    def states(self, flags):
        """Holds, fails, or cannot be examined for lack of cases. Only the first lets a pass stand."""
        told, out = self.told(flags), {}
        for name, check in self.checks.items():
            n = told[name]["n"].values()
            few = len(n) < (1 if name == self.FORM else 2) or min(n) < ENOUGH
            out[name] = "cannot be examined" if few else "holds" if told[name]["p"] <= 0.05 else "fails"
        one, two = (told[self.COPIES][k] <= 0.01 for k in ("p_if_all_in_step", "p_if_all_out"))
        return {**out, self.COPIES: "holds" if one == two else "fails"}


def disputed_votes(study, before, facts):
    """Combinations that would be scored if the copies of a place agreed on its order."""
    rows = scorable(study, rows_of(before / "disputed.csv"), facts["cuts"])
    return sum(r["clear"] >= facts["cut_off"] for r in rows)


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
    run = run_of(args.rules)
    before, folded = opened(run, (args.census, "census"), (args.fold, "fold"))
    out, study, facts = fresh(args.out), Study.of(args), load(folded / "fold.json")
    count, level = main_count(study, before, folded), facts["levels"][str(facts["cut_off"])]
    limits = {"run": run, "scored": len(count.all), "denominator": len(count.edges), "accuracy": level["folded"]["share"]}
    if count.edges:
        guard = Safeguards(study, count, rows_of(folded / "distant.csv"), disputed_votes(study, before, facts))
        limits.update(planted(count, level, guard, args.trials))
    limits["sound_as_planned"] = sound_count(study, before, facts["cuts"], "sound")
    limits["sound_last_letter"] = sound_count(study, before, facts["cuts"], "last")
    write(out / "limits.json", limits)
    seal(out, "plant", run, before, folded)


def planted(count, level, guard, trials):
    """Habits set in step on purpose, against the shuffles that the score will meet.

    A habit of h brings a gain of h times the lead of the accuracy over the shuffled mean, as in
    the plan. "Detected" means p alone. It is no pass.
    """
    edges, shuffles, right = count.edges, count.shuffles, level["folded"]["share"]
    n, hopes, totals = len(edges), list(map(shuffles.hope, edges)), shuffles.totals(edges)
    planter = Planter(shuffles, edges, count.where, guard.far)
    mean, lead = planter.mean, right - planter.mean
    limits = {
        "mean_of_shuffles": mean, "spread_of_shuffles": math.sqrt(math.fsum((t - mean * n) ** 2 for t in totals) / len(totals)) / n,
        "needed": least(totals, 0.01), "floor": 0.1 * lead if lead >= MARGIN else None, "planted": {},
        "smallest": {"detected": None, "all_three": None, "passing": None},
    }
    if lead < MARGIN:
        return {**limits, "against": None, "why_no_against": "The accuracy leads the shuffled mean by less than three points, so no habit has a meaning."}
    for habit, pull in zip(LEVELS, planter.tuned([h / 100 * lead for h in LEVELS], right, "plant")):
        if pull is None:
            limits["planted"][habit] = {"pull": None}  # fixed counts leave no room for it
            continue
        tried = []
        for t in range(trials):
            flags = planter.trial(pull, right, generator("plant", habit, t), t)
            three = gate(count, hopes, flags[:n], limits)[0]
            safe = all(three.values()) and set(guard.states(flags).values()) == {"holds"}
            tried.append((planter.gain(flags), three["p_at_most_.01"], all(three.values()), safe))
        gain, detected, three, passing = (math.fsum(column) / trials for column in zip(*tried))
        limits["planted"][habit] = {"pull": pull, "gain": gain, "reads_as": gain / lead, "detected": detected, "all_three": three, "passing": passing}
    for name in limits["smallest"]:
        limits["smallest"][name] = next((h for h in LEVELS if limits["planted"][h].get(name, 0) >= 0.8), None)
    return {**limits, **quarter(planter, level, 10 * trials)}


def quarter(planter, level, trials):
    """The score that a net habit of one in four would seldom fall to, or why none can be given."""
    phrases, low = level["phrases"], min(level["folded"]["low"], level["phrases"]["low"])
    if phrases["n"] < ENOUGH:
        why = f"Only {phrases['n']} real phrases with a known sorting can be measured, so accuracy on real pairs is unknown and no habit can be excluded."
        return {"against": None, "why_no_against": why}
    told = {"accuracy_low": low, "against": None}
    if low - planter.mean < MARGIN:
        return {**told, "why_no_against": "The lower limit of the accuracy leads the shuffled mean by less than three points, so no habit can be excluded."}
    wanted = 0.25 * (low - planter.mean)
    pull = planter.tuned([wanted], low, "against")[0]
    if pull is None:
        return {**told, "why_no_against": "Fixed counts leave no room for a habit of one in four, so it cannot be excluded."}
    trials = [planter.trial(pull, low, generator("against", t), t % planter.shuffles.rounds) for t in range(trials)]
    scores = sorted(sum(flags[: planter.size]) for flags in trials)
    return {
        **told, "against": scores[max(0, int(0.05 * len(scores)) - 1)] - 1,  # fewer than one trial in twenty scores as low
        "wanted_gain_of_a_quarter": wanted, "gain_of_planted_quarter": math.fsum(map(planter.gain, trials)) / len(trials),
    }


def score(args):
    """Open the searched part once."""
    run = run_of(args.rules)
    before, folded, fixed = opened(run, (args.census, "census"), (args.fold, "fold"), (args.plant, "plant"))
    out, study = fresh(args.out), Study.of(args)
    count, result = scored(study, before, folded, fixed)
    write(out / "result.json", result)
    table(out / "orders.csv", count.orders())
    table(out / "copies-that-disagree.csv", disagreeing(study))
    seal(out, "score", run, before, folded, fixed)
    print(json.dumps({k: result[k] for k in ("run", "verdict", "meaning", "why", "statement", "detection", "net_quarter", "reserve_unlocked")}, ensure_ascii=False, indent=1))


def scored(study, before, folded, fixed):
    """The score and everything said about it, from the frozen stages alone."""
    facts, limits, run = load(folded / "fold.json"), load(fixed / "limits.json"), run_of(study.rules)
    count = main_count(study, before, folded)
    if len(count.edges) != limits["denominator"]:
        sys.exit("The denominator has changed since the limits were fixed.")
    if not count.edges:
        sys.exit("Nothing can be scored. The count is inconclusive.")
    guard = Safeguards(study, count, rows_of(folded / "distant.csv"), disputed_votes(study, before, facts))
    shuffles, main = count.shuffles, count.compare()
    flags = list(map(shuffles.seen, count.edges + guard.far))
    three, trimmed = gate(count, list(map(shuffles.hope, count.edges)), flags[: main["n"]], limits)
    states = guard.states(flags)
    return count, {
        "run": run, **verdict(run, main, three, limits, facts["cuts"], states, guard.lost), "main": main,
        "gain_over_all_scored": main["gain"] * main["n"] / len(count.all),
        "planned_conditions": three, "gain_without_twenty": trimmed, "safeguards": states, "safeguards_in_full": guard.told(flags),
        "parts": parts_of(count, facts["cuts"]["kinds"]), "limits": limits,
    }


def verdict(run, main, three, limits, cuts, states, lost):
    """The gate logic of decisions.md. Only a pass of the primary run unlocks the reserve."""
    why, lead = [], limits["accuracy"] - limits["mean_of_shuffles"]
    if main["n"] < LEAST:
        why.append(f"only {main['n']} combinations can be scored")
    if limits["accuracy"] < 0.55:
        why.append(f"accuracy on folded prose is {limits['accuracy']:.3f}")
    if limits["floor"] is None:
        why.append("the accuracy leads the shuffled mean by less than three points, so the planned habit has no meaning")
    if limits["smallest"]["detected"] is None:
        why.append("no planted habit up to one in three is detected in 80 of 100 trials")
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
        name = OPEN
    elif passed:
        name = PASSED if set(states.values()) == {"holds"} else UNSAFE
        why = [f"{k}: {v}" for k, v in states.items() if v != "holds"]
    else:
        name = CROSSED if crossed else LITTLE
    gain, low, high = (100 * x for x in (main["gain"], *main["interval"]))
    rates = limits["planted"].get("25") or limits["planted"].get(25) or {}
    return {
        "verdict": name, "meaning": MEANING[name], "why": why, "reserve_unlocked": run == "primary" and name == PASSED,
        "statement": f"Beyond each pair's usual order, neighbours agreed with the counts {gain:+.2f} points more often than shuffled orders (95% interval {low:+.2f} to {high:+.2f}, one-sided p = {main['p']:.4f}, {main['n']} combinations).",
        "detection": "A net habit of one in four could not be planted." if rates.get("pull") is None else (
            f"Of 100 trials with a planted net habit of one in four, p alone detects it in {100 * rates['detected']:.0f}. "
            f"{100 * rates['all_three']:.0f} meet the plan's three conditions and {100 * rates['passing']:.0f} the safeguards too. Only the last would be a pass."
        ),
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
        "first neighbours of a passage": lambda r: r["first"] == 1, "later neighbours of a passage": lambda r: r["first"] == 0,
        "outside passages of four pairs": lambda r: r["first"] < 0,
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


def author(args):
    """The same count on 'Abdu'l-Bahá. Words, free pairs and counts come from the searched part."""
    run = run_of(args.rules)
    before, folded, done = opened(run, (args.census, "census"), (args.fold, "fold"), (args.score, "score"))
    out, study, facts = fresh(args.out), Study.of(args), load(folded / "fold.json")
    matched(study, before)
    count, data = elsewhere(study, facts, study.source.other_author(), "A")
    main, gain = data["main"], load(done / "result.json")["main"]["gain"]
    present = main.get("p", 1) <= 0.05
    data = {
        "run": run, **data, "does_it": "yes" if present else "not shown", "gain_of_the_searched_part": gain,
        "as_large": "cannot tell" if not main["n"] else "no" if main["interval"][1] < gain else "yes" if present else "cannot tell",
    }
    write(out / "result.json", data)
    table(out / "orders.csv", count.orders())
    seal(out, "author", run, before, folded, done)
    print(json.dumps({k: data[k] for k in ("run", "main", "does_it", "as_large")}, ensure_ascii=False, indent=1))


def elsewhere(study, facts, records, letter, banned=frozenset()):
    """Lay out other records and count them with the searched part's words, pairs and cut-off."""
    text = study.lay(study.read(records)).finish(study.text.recurrent)
    places = Places(text, known=study.text)
    book, _, why = votes(text, places, study.free, banned)
    found, rows = study.describe(text, places, book, letter)
    ids = {r["id"] for r in scorable(study, rows, facts["cuts"]) if r["clear"] >= facts["cut_off"]}
    both = [(v, r) for v, r in zip(found, rows) if r["id"] in ids]
    count = Count(study, text, places, [v for v, _ in both], [r for _, r in both])
    data = {"left_out": {**why, "copies of the searched part": places.copied}, "scored": len(both), "main": count.compare()}
    if count.edges:
        flags = list(map(count.shuffles.seen, count.edges))
        data["gain_without_twenty"] = trim(count.edges, [f - count.shuffles.hope(e) for e, f in zip(count.edges, flags)], count.types)
        data[Safeguards.CUSTOM] = balanced(count.shuffles, count.edges, count.usual).told(flags)
    return count, data


def reserve(args):
    """Open the reserve, if the primary run has earned it.

    The whole chain must be unbroken and its programs unchanged. The score is worked out again
    from the frozen stages and must come out the same before a single record is decoded.
    """
    run = run_of(args.rules)
    if run != "primary" or CHANGED:
        sys.exit("Only the primary run, with unchanged programs, may open the reserve.")
    given = (args.census, "census"), (args.fold, "fold"), (args.plant, "plant"), (args.score, "score")
    before, folded, fixed, done = opened(run, *given, strict=True)
    result = load(done / "result.json")
    if not result["reserve_unlocked"]:
        sys.exit(f"The reserve stays closed. Searched part: {result['verdict']}.")
    study = Study.of(args)
    if json.loads(json.dumps(scored(study, before, folded, fixed)[1])) != result:
        sys.exit("The reserve stays closed. The score does not come out the same again.")
    out, facts, places = fresh(args.out), load(folded / "fold.json"), study.places.all
    ids = {r["id"] for r in rows_of(folded / "scored.csv")}
    kinds = [(places[v.a].type, places[v.b].type) for v, r in zip(*matched(study, before)) if r["id"] in ids]
    count, data = elsewhere(study, facts, study.source.records("reserve"), "R", {(min(k), max(k)) for k in kinds})
    main, edges, shuffles = data["main"], count.edges, count.shuffles
    data["confirmed"] = bool(edges) and main["p"] <= 0.05 and data["gain_without_twenty"] > 0
    if edges:
        planter, right = Planter(shuffles, edges, count.where), result["limits"]["accuracy"]
        needed, reached = least(shuffles.totals(edges), 0.05), []
        pull = planter.tuned([0.25 * (right - planter.mean)], right, "reserve")[0] if right > planter.mean else None
        for t in range(args.trials) if pull is not None else ():
            flags = planter.trial(pull, right, generator("reserve", t), t)
            hit = needed is not None and sum(flags) >= needed
            reached.append((hit, hit and trim(edges, [f - shuffles.hope(e) for e, f in zip(edges, flags)], count.types) > 0))
        data["planted_quarter"] = dict(zip(("detected", "confirmed"), (sum(c) / args.trials for c in zip(*reached)))) if reached else None
    write(out / "result.json", {"run": run, **data})
    table(out / "orders.csv", count.orders())
    seal(out, "reserve", run, before, folded, fixed, done)
    print(json.dumps({k: data[k] for k in ("main", "confirmed", "planted_quarter") if k in data}, ensure_ascii=False, indent=1))


def report(args):
    """Put the finished stages side by side and say what the plan's table and the gates allow."""
    run = run_of(args.rules)
    stages = [(args.score, "score"), (args.author, "author"), (args.reserve, "reserve"), (args.sorting, "sorting")]
    stages = [(path, stage) for path, stage in stages if path]
    opened(run, *stages)
    given = {stage: load(Path(path) / "result.json") for path, stage in stages}
    count, beside = given.pop("score"), []
    for path in args.beside:
        path, note = finished(path, "score")
        if note["run"] == "primary":
            sys.exit(f"{path} is a primary score. --beside is for comparison runs.")
        beside.append(load(path / "result.json"))
    passed, held_out = count["verdict"] == PASSED and run == "primary", given.get("reserve", {}).get("confirmed")
    sorted_well, parts = given.get("sorting", {}).get("verdict") == "passes", count["parts"]
    two = {
        name: "too few to tell" if parts[name]["n"] < ENOUGH else "yes" if parts[name]["p"] <= 0.05 else "no"
        for name in ("both columns hold", "neither opposites, ranked nor echoes")
    }
    says = [] if run == "primary" else [f"THIS IS THE {run.upper()} RUN. It decides nothing."]
    if not passed:
        says += [f"Searched part: {count['verdict']}. {count['meaning']}", *(f"Reason: {why}." for why in count["why"])]
    elif held_out is None:
        says.append("The searched part passes. The reserve is unlocked and has not been opened.")
    elif held_out:
        says.append("Both parts pass.")
    else:
        power = 100 * (given["reserve"].get("planted_quarter") or {"confirmed": 0})["confirmed"]
        says.append(f"Not confirmed: the searched part passes and the reserve fails. In {power:.0f} of 100 trials the reserve would have confirmed a planted net habit of one in four.")
    if passed and "author" in given:
        large = given["author"]["as_large"]
        says.append({"yes": "‘Abdu’l-Bahá does the same, so it belongs to a shared art of prose.", "no": "‘Abdu’l-Bahá does it less."}.get(large, "Whether ‘Abdu’l-Bahá does the same cannot be told."))
    if passed and "sorting" in given and not sorted_well:
        says.append("A habit of order, and no second text.")
    if passed and set(two.values()) != {"yes"}:
        says.append("Opposites, ranked pairs, echoes or a single column may account for the gain. No second text may be claimed.")
    due = passed or sorted_well
    says.append("Reading step 2 is due." if due else "Reading step 2 is not due: neither the count nor the sorting passes.")
    changed = [reason for path, _ in stages for reason in load(Path(path) / "seal.json")["changed"]]
    says += [f"A program was changed on the way: {reason}." for reason in dict.fromkeys(changed)]
    first = count["as_first_planned"]
    size = "undefined" if first["habit"] is None else f"{100 * first['habit']:.0f}%, upper limit {100 * first['upper_limit']:.0f}%"
    out = fresh(args.out)
    write(out / "report.json", {"run": run, "says": says, "two_columns": two, "step_2_due": due, "count": count, **given, "beside": beside})
    lines = [f"# What the stages allow ({run} run)", "", *[f"- {s}" for s in says], "", count["statement"], "", count["detection"], "", count["net_quarter"], ""]
    lines += [f"By the plan's first wording of the verdict, on this count: {first['verdict']} (habit {size}). {first['note']}", ""]
    for old in beside:
        name = old["as_first_planned"]["verdict"] if old["run"] == "comparison plan" else old["verdict"]
        lines += [f"For comparison only, the {old['run'].split()[-1]} rules: {name}. {old['statement']}", ""]
    lines += ["| Searched part | n | Gain, points | One-sided p |", "|---|---:|---:|---:|"]
    for name, p in [("**All**", count["main"]), *parts.items()]:
        lines.append(f"| {name} | {p['n']} | {100 * p['gain']:+.2f} | {p['p']:.4f} |" if p["n"] else f"| {name} | 0 | | |")
    lines += ["", "Only the first row decides.", "", "| A pass must survive | State |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in count["safeguards"].items()]
    lines += [f"| *For two columns:* {k} | {v} |" for k, v in two.items()]
    lines += ["", "How often a planted net habit is detected, and how often it would pass. Detection is no pass.", ""]
    lines += ["| Planted habit | Detected: p ≤ .01 alone | All three conditions | Passes: safeguards too |", "|---|---:|---:|---:|"]
    for habit, found in count["limits"]["planted"].items():
        cells = [f"{100 * found[k]:.0f}%" for k in ("detected", "all_three", "passing")] if found["pull"] is not None else ["cannot be planted", "", ""]
        lines.append(f"| {habit}% | " + " | ".join(cells) + " |")
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    seal(out, "report", run, *[Path(path) for path, _ in stages])
    print("\n".join(says))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rules", default="guarded", choices=RULES, help="guarded is the primary run. plan and short are for comparison")
    parser.add_argument("--changed", metavar="REASON", help="go on although a program changed, and log why")
    stages = parser.add_subparsers(dest="stage", required=True)
    needs = {
        "debug": (), "census": (), "fold": ("census", "cuts"), "plant": ("census", "fold"), "score": ("census", "fold", "plant"),
        "author": ("census", "fold", "score"), "reserve": ("census", "fold", "plant", "score"),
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
    last.add_argument("--beside", nargs="*", default=[], metavar="SCORE", help="finished score folders of comparison runs")
    args = parser.parse_args()
    args.rules = RULES[args.rules]
    if args.changed:
        CHANGED.append(args.changed)
    {
        "debug": debug, "census": census, "fold": fold, "plant": plant, "score": score, "author": author, "reserve": reserve, "report": report,
    }[args.stage](args)


if __name__ == "__main__":
    main()
