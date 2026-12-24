"""Run plan.md in stages that can be stopped and resumed. Commands and frozen choices: implementation.md

    python3 -B research/opus-second/study.py run --collection .work/collection --out .work/run --minutes 9
"""
import argparse
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter
from contextlib import contextmanager
from hashlib import sha256
import json
from math import exp, fsum, inf, lgamma, log
from pathlib import Path
import platform
import resource
import sys
import time

from rule import (ALPHABET, KNOWN, MASK, NEED, SEED, UNIT, Coder, Reference, Shapes, bounds, extend, figures,
                  forms, holm, options, profile, rng, shuffles, side_by_side, stem, twin_table)
import corpus
from corpus import Panel, Source, Text, digest, read_array, read_json, read_lines, write_array, write_json

HERE = Path(__file__).resolve().parent
HALF = UNIT // 2
FORKS = (("حيتان", "جنتان"), ("زمرا", "رمزا"), ("غرس", "عرش"))

PLAN = {
    "pool": 5000, "controls": 99, "average": 5,
    "lengths": [8, 12, 16, 24, 32], "stretches": 1000, "decisive_length": 24, "decisive_share": 0.8,
    "planted": 20, "planted_words": 16, "planted_families": 2, "planted_found": 18,
    "prayer": {"pin": "BB00432", "first": 5, "last": 324, "words": 331},
    "others": 999, "others_per_family": 20, "others_least": 199, "rare": 0.01,
    "near": 12, "far": [100, 300], "record": 400, "near_pairs": 200, "near_families": 100,
    "leave_out": 3, "beat": 95,
    "sets": 8, "orders": 999, "next": 8, "genuine_least": 6,
}
STAGES = ("prepare", "maps", "controls", "threshold", "calibrate", "real", "comparison", "tests", "packet")
OPEN = "I have a reviewed candidate"


# ---------------------------------------------------------------- one run directory

class Pause(Exception):
    pass


class Run:
    """The output folder, the settings, the log and the time allowed for this call."""

    def __init__(self, out, collection=None, minutes=0, settings=None):
        self.out, self.collection = Path(out), collection
        self.plan, self.synthetic = dict(PLAN), bool(settings)
        self.paths = {}
        if settings:
            values = json.loads(Path(settings).read_text(encoding="utf-8"))
            self.paths = {k: values.pop(k) for k in ("manifest", "families", "languages")}
            unknown = set(values) - set(PLAN)
            if unknown:
                raise SystemExit(f"Unknown settings: {sorted(unknown)}")
            self.plan.update(values)
        self.begun, self.since = time.monotonic(), None
        self.limit, self.longest = 60 * minutes, 0.0
        self.out.mkdir(parents=True, exist_ok=True)
        self._source = None

    def log(self, message):
        line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {message}"
        print(line, flush=True)
        with (self.out / "log.txt").open("a", encoding="utf-8") as f:
            f.write(line + "\n")

    def source(self):
        if self._source is None:
            if not self.collection:
                raise SystemExit("This stage reads the archives. Add --collection.")
            self._source = Source(self.collection, prayer=self.plan["prayer"]["pin"], **self.paths)
            pinned = corpus.ROOT / "partial-inventory/snapshot.json"
            if self.synthetic and self._source.manifest.read_bytes() == pinned.read_bytes():
                raise SystemExit("Settings are for invented collections only. The pinned one uses the plan.")
        return self._source

    def unit(self, name):
        """Call before each piece of work. Stops in good time if the next piece might not fit.

        Every call does at least one piece, so repeated calls always come to an end.
        """
        now = time.monotonic()
        if self.since is not None:
            self.longest = max(self.longest, now - self.since)
            if self.limit and now - self.begun + 1.2 * self.longest > self.limit:
                raise Pause(name)
        self.since = now

    def freeze(self):
        """One folder belongs to one version of the program, the settings and the project files."""
        files = [HERE / f"{n}.py" for n in ("rule", "corpus", "study", "packet")]
        files += [corpus.ROOT / n for n in (
            "partial-inventory/inventory.py", "blind/predict.py", "order-clues/commentary.py",
            "order-clues/stage.py")]
        files += [Path(self.paths.get(k) or corpus.ROOT / v) for k, v in (
            ("manifest", "partial-inventory/snapshot.json"), ("families", "text-families/components.csv"),
            ("languages", "partial-inventory/coverage.csv"))]
        now = dict(seed=SEED, plan=self.plan, synthetic=self.synthetic,
                   sha256={f.name: sha256(f.read_bytes()).hexdigest() for f in files})
        path = self.out / "frozen.json"
        if path.exists():
            old = read_json(path)
            if old != json.loads(json.dumps(now)):
                changed = [k for k in now["sha256"] if old["sha256"].get(k) != now["sha256"][k]]
                raise SystemExit(f"{self.out} was made by another version ({', '.join(changed) or 'settings'}). "
                                 "Keep it and give the new version its own --out folder.")
        else:
            write_json(path, now)
            for name, value in sorted(now["sha256"].items()):
                self.log(f"sha256 {value}  {name}")
        self.log(f"Python {platform.python_version()}, code {now['sha256']['study.py'][:12]}"
                 + (", INVENTED DATA" if self.synthetic else ""))


# ---------------------------------------------------------------- everything needed for scoring

class Lab:
    def __init__(self, run, other=None):
        self.run, self.plan = run, run.plan
        self.text = Text(run.out)
        self.panels = {"searched": Panel(run.out / "panels/searched")}
        self.names = self.text.names
        if other:
            self.names = self.names + read_lines(run.out / "panels" / other / "extra_names.txt")
            self.panels[other] = Panel(run.out / "panels" / other)
        self.ref = Reference(self.text.size, self.text.pairs, self.text.family_pairs, self.text.family_words)
        self.ref.count_words(range(self.text.count))
        self.ref.widen(len(self.names))
        self.small = [len(w) < 3 for w in self.names]
        self.stems, self.tails, numbers = forms(self.names)
        self.forks = {frozenset(numbers.get(stem(x), -1) for x in pair) for pair in FORKS}
        self.coder = Coder(self.names)
        families = self.ref.families
        self.known = [w for w, n in enumerate(families) if n >= KNOWN and not self.small[w]]
        self.present = sorted({
            w for p in self.panels.values() for w in range(len(p.offsets) - 1)
            if p.offsets[w + 1] > p.offsets[w] and not self.small[w]})
        self._typed = None

    def raw(self, panel, first, size):
        """Consecutive words exactly as typed, separate conjunctions included. Only the project's
        archives of the Báb and Bahá’u’lláh are kept in this form."""
        if panel.name == "comparison":
            return None
        if self._typed is None:
            self._typed = read_lines(self.text.folder / "typed.txt")
            extra = self.run.out / "panels" / panel.name / "extra_typed.txt"
            self._typed += read_lines(extra) if extra.exists() else []
        return " ".join("و " * (panel.flag[i] >> 1) + self._typed[panel.form[i]] for i in range(first, first + size))

    @contextmanager
    def without(self, panel, family):
        """Leave the family being read out of every count. Other panels were never counted."""
        if panel.name != "searched":
            yield
            return
        self.ref.enter(family)
        try:
            yield
        finally:
            self.ref.leave()


class Pairing:
    """One way of grouping letters, with the twins of every word that occurs."""

    def __init__(self, lab, shapes):
        self.lab = lab
        numbers = {}
        self.keys = lab.coder.keys(shapes)
        self.shape = [numbers.setdefault(k, len(numbers)) for k in self.keys]
        table = twin_table(self.shape, lab.known, lab.stems, lab.tails, lab.present)
        self.twins = [None] * len(lab.names)
        barely = {v for v in lab.known if lab.ref.families[v] == KNOWN}
        self.edge = set()
        for w, both in table.items():
            self.twins[w] = both
            if any(v in barely for some in both for v in some):
                self.edge.add(w)
        self._members, self._doubts = None, {}

    @contextmanager
    def reading(self, panel, family):
        """As `Lab.without`. A word found in only four other families is not established here."""
        with self.lab.without(panel, family):
            changed = {}
            if panel.name == "searched":
                families = self.lab.ref.families
                for w in self.lab.text.family_words(family):
                    if w in self.edge:
                        both = tuple(tuple(v for v in some if families[v] >= KNOWN) for some in self.twins[w])
                        changed[w], self.twins[w] = self.twins[w], both if any(both) else None
            try:
                yield
            finally:
                for w, both in changed.items():
                    self.twins[w] = both

    def members(self, shape):
        if self._members is None:
            self._members = {}
            for w, c in enumerate(self.shape):
                self._members.setdefault(c, []).append(w)
        return self._members[shape]

    def signature(self, words):
        return sha256(b"\0".join(self.keys[w] for w in words)).hexdigest()[:16]

    def doubt(self, words):
        """Why a second text is not counted: a set phrase, a copy, or nothing.

        FROZEN: the shapes of the whole text are looked up in every loaded panel, the text's own
        place included. Three families make a set phrase. Otherwise the text itself, as typed words
        in a row anywhere, makes it a copying variant.
        """
        key = tuple(words)
        if key not in self._doubts:
            self._doubts[key] = ("set phrase" if self.is_common(words)
                                 else "copying variant" if self.is_typed(words) else "")
        return self._doubts[key]

    def is_typed(self, words):
        """These very words stand typed in a row somewhere."""
        return any(True for panel in self.lab.panels.values()
                   for _ in panel.find(tuple(words), lambda w: w, lambda w: (w,)))

    def is_common(self, words):
        """The shapes of these words stand in a row in three families or more."""
        pattern, families = [self.shape[w] for w in words], set()
        for panel in self.lab.panels.values():
            for _, p in panel.find(pattern, self.shape.__getitem__, self.members):
                families.add((panel.name, panel.family[panel.record[p]]))
                if len(families) >= 3:
                    return True
        return False

    @staticmethod
    def longest_part(words, holds):
        """The longest part of four or more words for which `holds` is true, as [first, last + 1].

        The plan's checks look at a whole text. A set phrase or a copied stretch among other words
        passes them. Such parts are reported for real and invented passages alike and decide nothing.
        """
        best = None
        for a in range(len(words) - 3):
            if holds(words[a:a + 4]):
                b = a + 4
                while b < len(words) and holds(words[a:b + 1]):
                    b += 1
                if best is None or b - a > best[1] - best[0]:
                    best = [a, b]
        return best

    def open_words(self, panel):
        """Established words with a lexical twin that is established too, for test D.

        Both words of a pair occur in the family being read, so inside the searched part each must
        occur in five families more.
        """
        least = KNOWN + (panel.name == "searched")
        groups, open_ = {}, bytearray(len(self.shape))
        for v in self.lab.known:
            if self.lab.ref.families[v] >= least:
                groups.setdefault(self.shape[v], []).append(v)
        stems, tails = self.lab.stems, self.lab.tails
        for group in groups.values():
            if len(group) > 1:
                for v in group:
                    open_[v] = any(stems[u] != stems[v] and tails[u] != tails[v] for u in group)
        return open_


# ---------------------------------------------------------------- measures

def scan(lab, pairing, panel):
    """The upper limit of every paragraph, 0 if it has no text with four lexical replacements."""
    limits = array("q")
    for f in range(len(panel.labels)):
        ps = panel.paragraphs(f)
        if len(ps):
            with pairing.reading(panel, f):
                found = bounds([panel.text(p) for p in ps], pairing.twins, lab.small, lab.ref)
            limits.extend(int(v) if v > 0 else 0 for v in found)
    return limits


def beside(lab, pairing, panel, names=None):
    """Test D. Near and far pairs of each family: all, by author and by catalogue language."""
    open_, stems, tails, forks = pairing.open_words(panel), lab.stems, lab.tails, lab.forks
    plan, rows = lab.plan, []

    def related(u, w):
        return (stems[u] != stems[w] and tails[u] != tails[w]
                and (not forks or frozenset((stems[u], stems[w])) not in forks))
    for f, label in enumerate(panel.labels):
        found = {}
        for n in panel.of_family[f]:
            r = panel.records[n]
            if r[4] == r[5]:
                continue
            a, b = panel.start[r[4]], panel.end[r[5] - 1]
            if b - a < plan["record"]:
                continue
            near, far = side_by_side(
                panel.words[a:b].tolist(), [(panel.start[p] - a, panel.end[p] - a) for p in range(r[4], r[5])],
                pairing.shape, open_, related, plan["near"], plan["far"])
            for name in ("all", r[2], r[3]):
                both = found.setdefault(name, (set(), set()))
                both[0].update(near)
                both[1].update(far)
        if found:
            rows.append([label, {name: [len(a), len(b)] for name, (a, b) in found.items()}])
            if names is not None:
                names.update(found["all"][0])
    return rows


def ratio(rows, name="all", without=()):
    near = far = families = 0
    for label, found in rows:
        if label not in without and name in found:
            near += found[name][0]
            far += found[name][1]
            families += found[name][0] > 0
    return dict(near=near, far=far, families=families, ratio=near / far if far else 0.0)


def settle(lab, pairing, panel, wanted, least=0):
    """The best text of the wanted paragraphs and their steps from `least` upwards."""
    groups, out = {}, {}
    for p in sorted(wanted):
        groups.setdefault(panel.family[panel.record[p]], []).append(p)
    for f, ps in groups.items():
        with pairing.reading(panel, f):
            for p in ps:
                steps, best = profile(options(panel.text(p), pairing.twins, lab.small), lab.ref.s, lab.names)
                out[str(p)] = dict(steps=[s for s in steps if s["score"] >= least], best=best)
    return out


def reach(steps, level):
    return next((s for s in steps if s["score"] >= level), None)


def passages(pairing, panel, profiles, level):
    """The first eligible text to reach the level in each paragraph, in the order of the panel.

    FROZEN: the checks look at this passage alone, never at what follows it. Passages with the same
    shapes throughout are one text, counted at its first place.
    """
    found, seen = [], set()
    for p in sorted(map(int, profiles)):
        run = reach(profiles[str(p)]["steps"], level)
        if run is not None:
            name, why = pairing.signature(run["words"]), pairing.doubt(run["words"])
            if not why and name in seen:
                why = "repeated"
            seen.update([name] if not why else [])
            r = panel.records[panel.record[p]]
            found.append(dict(paragraph=p, run=run, doubt=why, signature=name, pin=r[0], family=r[1],
                              author=r[2], language=r[3]))
    return found


def counted(found, without=(), name="all"):
    """How many different passages count. Leaving families out can uncover a repeated one."""
    return len({f["signature"] for f in found if f["doubt"] in ("", "repeated") and f["family"] not in without
                and name in ("all", f["author"], f["language"])})


def crown(lab, pairing, panel, limits, profiles, allowed=None):
    """The best second text of the panel, read to its full length. Used for test B only.

    FROZEN: a paragraph whose best text is a set phrase or a copy drops out. Equal scores go to more
    replacements, then to the earlier paragraph.
    """
    order = sorted((p for p in range(len(limits)) if limits[p] > 0 and (allowed is None or p in allowed)),
                   key=lambda p: (-limits[p], p))
    best, i = None, 0
    while i < len(order) and (best is None or limits[order[i]] >= best["run"]["score"]):
        batch = [p for p in order[i:i + 20] if best is None or limits[p] >= best["run"]["score"]]
        missing = [p for p in batch if str(p) not in profiles]
        profiles.update(settle(lab, pairing, panel, missing))
        for p in batch:
            run = profiles[str(p)]["best"]
            if run is None:
                continue
            rank = (-run["score"], -sum(run["changed"]), p)
            if (best is None or rank < best["rank"]) and not pairing.doubt(run["words"]):
                r = panel.records[panel.record[p]]
                best = dict(paragraph=p, run=run, rank=rank, pin=r[0], family=r[1], author=r[2], language=r[3])
        i += len(batch)
    if best:
        del best["rank"]
    return best


def onward(lab, pairing, panel, p, run):
    """What the rule gives over the next eight words. Call inside `pairing.reading`."""
    size = lab.plan["next"]
    rest = panel.text(p)[run["end"] + 1:run["end"] + 1 + size]
    if len(rest) < size:
        return dict(missing=f"the paragraph ends after {len(rest)} more words")
    got, stop = extend(options(rest, pairing.twins, lab.small), run["words"][-1], lab.ref.s, lab.names)
    if got is None:
        return dict(missing=f"the text stops: a third longer word in a row has no twin, word {stop + 1} of the next")
    return dict(gain=got["score"], words=got["words"], changed=got["changed"])


def describe(lab, panel, p, run, raw=False):
    """A text in words, with its place and the score of every join. Call inside `pairing.reading`."""
    first = panel.start[p] + run["start"]
    typed = panel.words[first:first + len(run["words"])]
    pairs = zip(run["words"], run["words"][1:], run["changed"], run["changed"][1:])
    return dict(
        first=panel.place(first), last=panel.place(first + len(run["words"]) - 1),
        typed=" ".join(lab.names[w] for w in typed), second=" ".join(lab.names[w] for w in run["words"]),
        joins=[int(lab.ref.s(x, y)) if c or d else None for x, y, c, d in pairs],
        **(dict(raw=lab.raw(panel, first, len(typed))) if raw else {}))


def shortcut_drops(lab, pairing, panel, p):
    """Would the last sentence of step 6, taken alone, drop this paragraph?

    It gives nothing to a paragraph whose best run has fewer than four different lexical twins. A
    refrain can have a higher sum than a text that qualifies, and then the sentence removes that text
    whether the refrain comes before or after it. Step 5 makes the four different twins part of what
    a second text is, so the program looks for the best text among those that qualify. This answer is
    reported beside the counts and decides nothing.
    """
    best = profile(options(panel.text(p), pairing.twins, lab.small), lab.ref.s, lab.names, need=1)[1]
    words = panel.text(p)[best["start"]:best["end"] + 1]
    return len({v for w, v in zip(words, best["words"]) if w != v and v in pairing.twins[w][0]}) < NEED


def settle_in_slices(run, lab, pairing, panel, folder, limits, level, what):
    """`settle` for every paragraph whose limit reaches the level, saved every 300."""
    path = folder / "profiles.json"
    profiles = read_json(path) if path.exists() else {}
    missing = [p for p, v in enumerate(limits) if v >= level and str(p) not in profiles]
    for i in range(0, len(missing), 300):
        run.unit(f"{what}: paragraph {i + 1} of {len(missing)}")
        profiles.update(settle(lab, pairing, panel, missing[i:i + 300], level))
        write_json(path, profiles)
    if not path.exists():
        write_json(path, profiles)
    return profiles


def finish(lab, pairing, panel, folder, level, profiles, raw=False):
    """Passages at the level with their continuations, saved with all the reasons for not counting."""
    found = passages(pairing, panel, profiles, level)
    groups = {}
    for item in found:
        groups.setdefault(panel.family[panel.record[item["paragraph"]]], []).append(item)
    for f, items in groups.items():
        with pairing.reading(panel, f):
            for item in items:
                item["text"] = describe(lab, panel, item["paragraph"], item["run"], raw)
                if item["doubt"] in ("", "repeated"):
                    item["shortcut_drops"] = shortcut_drops(lab, pairing, panel, item["paragraph"])
                if not item["doubt"]:
                    item["next"] = onward(lab, pairing, panel, item["paragraph"], item["run"])
                    item["common_part"] = pairing.longest_part(item["run"]["words"], pairing.is_common)
                    item["typed_part"] = pairing.longest_part(item["run"]["words"], pairing.is_typed)
    write_json(folder / "passages.json", found)
    return found


PARTS = ("BB", "BH", "Ara", "Per", "mixed", "other")      # authors and catalogue languages


def crowned(lab, pairing, panel, folder, limits, profiles, raw=False):
    """Save the best second text of the panel, read to its full length, and the best score of each part."""
    best, parts = crown(lab, pairing, panel, limits, profiles), {}
    for name in PARTS:
        inside = {p for r in panel.records if name in (r[2], r[3]) for p in range(r[4], r[5])}
        top = crown(lab, pairing, panel, limits, profiles, inside)
        parts[name] = top["run"]["score"] if top else 0
    write_json(folder / "best-parts.json", parts)
    if best:
        p = best["paragraph"]
        with pairing.reading(panel, panel.family[panel.record[p]]):
            best["text"] = describe(lab, panel, p, best["run"], raw)
            best["shortcut_drops"] = shortcut_drops(lab, pairing, panel, p)
    write_json(folder / "best.json", best)


# ---------------------------------------------------------------- stages before the real shapes

def stage_prepare(run):
    if (run.out / "prepared.json").exists():
        return
    run.unit("reading the collection")
    summary = corpus.prepare(run.source(), run.out, run.log, run.plan["prayer"])
    for name, row in summary["searched"].items():
        run.log(f"searched {name}: " + ", ".join(f"{v:,} {k.replace('_', ' ')}" for k, v in row.items()))
    for name, row in summary["reserve"].items():
        run.log(f"reserve {name}, from the existing index: "
                + ", ".join(f"{v:,} {k.replace('_', ' ')}" for k, v in row.items()))
    run.log(f"the prayer in the old coordinates: {summary['prayer']}")


def stage_maps(run):
    """Choose the invented pairings from two figures, before anything is scored.

    FROZEN: for these figures a word is established if six searched families have it, which holds
    whichever family is being read. The share is of all words used. The average is over the words
    that have a lexical twin. If the real shapes lie outside the chosen pairings on either figure,
    5,000 shuffles without bands join the first 5,000 and the choice is made again from all.
    """
    folder = run.out / "maps"
    if (folder / "selected.json").exists():
        return
    lab = Lab(run)
    panel = lab.panels["searched"]
    tokens = [panel.offsets[w + 1] - panel.offsets[w] for w in range(len(panel.offsets) - 1)]
    letters = Counter()
    for w, n in enumerate(tokens):
        for c in lab.names[w]:
            letters[c] += n
    order = "".join(sorted(ALPHABET, key=lambda c: (-letters[c], c)))
    weights = [(w, tokens[w]) for w in lab.present]
    sure = [w for w in lab.known if lab.ref.families[w] > KNOWN]
    real = figures(lab.coder.keys(Shapes()), sure, lab.stems, lab.tails, weights)
    if not real[0]:
        raise SystemExit("No word of the searched part has a lexical twin")
    pool, seen, report = [], set(), dict(order=order, real=real, words=len(panel.words), pools=[])
    for name in ("bands", "no bands"):
        shapes, draws = shuffles(order, run.plan["pool"], rng("maps", name), seen, name == "bands")
        path = folder / f"figures-{name.replace(' ', '-')}.json"
        done = read_json(path) if path.exists() else []
        for i in range(len(done), len(shapes)):
            if i % 100 == 0:
                write_json(path, done)
                run.unit(f"figures of pairing {i + 1}")
                run.log(f"figures of the pairings, {name}: {i:,} of {len(shapes):,}")
            done.append(figures(lab.coder.keys(shapes[i]), sure, lab.stems, lab.tails, weights))
        write_json(path, done)
        for i, (s, (having, mean)) in enumerate(zip(shapes, done)):
            gap = log(having / real[0]) ** 2 + log(mean / real[1]) ** 2 if having else inf
            pool.append((gap, name, i, s, having, mean))
        report["pools"].append(dict(name=name, shuffles_drawn=draws, different_and_allowed=len(shapes)))
        pool.sort(key=lambda t: t[:3])
        chosen = pool[:run.plan["controls"]]
        inside = [min(c[k] for c in chosen) <= real[k - 4] <= max(c[k] for c in chosen) for k in (4, 5)]
        if all(inside):
            break
    report.update(inside=dict(share=inside[0], average=inside[1]), selected=[
        dict(gap=gap if gap < inf else None, pool=name, index=i, image="".join(s.image[x] for x in ALPHABET),
             groups=s.groups(), words_with_twin=having, average=mean)
        for gap, name, i, s, having, mean in chosen])
    table = twin_table(lab.coder.keys(Shapes()), sure, lab.stems, lab.tails, lab.present)
    report["words_with_twin"] = {}
    for r in panel.records:
        if r[4] < r[5]:
            n = sum(1 for w in panel.words[panel.start[r[4]]:panel.end[r[5] - 1]] if w in table and table[w][0])
            for name in ("all", r[2], r[3]):
                report["words_with_twin"][name] = report["words_with_twin"].get(name, 0) + n
    write_json(folder / "selected.json", report)
    run.log(f"real shapes: {real[0]:,} of {len(panel.words):,} words have a lexical twin, {real[1]:.3f} on average")
    run.log("words with a lexical twin: " + ", ".join(f"{k} {v:,}" for k, v in sorted(report["words_with_twin"].items())))
    run.log(f"{len(chosen)} pairings chosen, inside the range: {report['inside']}")


def pairings(run):
    return [Shapes(dict(zip(ALPHABET, s["image"]))) for s in read_json(run.out / "maps/selected.json")["selected"]]


MEASURES = ("limits.bin", "beside.json")       # for tests B and C, and for test D


def measure(run, lab, shapes, panel, folder, what, parts=MEASURES):
    """Limits and test D for one pairing. Returns quickly if what is asked for is already saved."""
    parts = [p for p in parts if not (folder / p).exists()]
    if not parts:
        return
    pairing = Pairing(lab, shapes)
    begun = time.monotonic()
    if "limits.bin" in parts:
        write_array(folder / "limits.bin", "q", scan(lab, pairing, panel))
    if "beside.json" in parts:
        write_json(folder / "beside.json", beside(lab, pairing, panel))
    run.log(f"{what}: {time.monotonic() - begun:.1f} s")


def control_folder(base, i):
    return base / "controls" / f"{i + 1:02d}"


def stage_controls(run, base=None, panel_name="searched", lab=None, parts=MEASURES):
    base = base or run.out
    all_shapes = pairings(run)
    todo = [i for i in range(len(all_shapes)) if not all((control_folder(base, i) / p).exists() for p in parts)]
    if not todo:
        return
    lab = lab or Lab(run)
    for i in todo:
        run.unit(f"pairing {i + 1}")
        measure(run, lab, all_shapes[i], lab.panels[panel_name], control_folder(base, i),
                f"pairing {i + 1} of {len(all_shapes)}", parts=parts)


def stage_threshold(run):
    """Find T from the invented pairings alone, then list their passages and best texts at T.

    FROZEN: levels are lowered by ½ from the top. T is the last one before the average number of
    different passages first exceeds five, and never less than ½.
    """
    if (run.out / "threshold.json").exists() and all(
            (control_folder(run.out, i) / "best.json").exists() for i in range(run.plan["controls"])):
        return
    lab = Lab(run)
    panel, all_shapes = lab.panels["searched"], pairings(run)
    many = len(all_shapes)
    limits = [read_array(control_folder(run.out, i) / "limits.bin", "q") for i in range(many)]

    def cover(i, low, pairing=None):
        """Settle every paragraph whose limit reaches `low` half points and count at each level."""
        folder = control_folder(run.out, i)
        state = read_json(folder / "levels.json") if (folder / "levels.json").exists() else dict(covered=None)
        if state["covered"] is not None and state["covered"] <= low:
            return state
        run.unit(f"levels of pairing {i + 1}")
        pairing = pairing or Pairing(lab, all_shapes[i])
        profiles = settle(lab, pairing, panel, [p for p, v in enumerate(limits[i]) if v >= low * HALF], low * HALF)
        highest = max([p["best"]["score"] for p in profiles.values() if p["best"]], default=0) // HALF
        counts = {str(k): counted(passages(pairing, panel, profiles, k * HALF)) for k in range(low, highest + 1)}
        write_json(folder / "profiles.json", profiles)
        state = dict(covered=low, counts=counts)
        write_json(folder / "levels.json", state)
        return state

    if not (run.out / "threshold.json").exists():
        # No level can hold more passages than limits, so T is not above this one.
        ordered = sorted((v for some in limits for v in some if v >= HALF), reverse=True)
        allowed = run.plan["average"] * many
        low = max(1, (ordered[allowed] // HALF + 1 if len(ordered) > allowed else 1) - 2)
        while True:
            states = [cover(i, low) for i in range(many)]
            top = max([int(k) for s in states for k in s["counts"]], default=low)
            average = {k: sum(s["counts"].get(str(k), 0) for s in states) / many for k in range(low, top + 1)}
            level = top + 1
            while level > low and average[level - 1] <= run.plan["average"]:
                level -= 1
            run.log(f"levels down to {low / 2:g}: average {average[low]:.2f} passages there")
            if level > low or low == 1:
                break
            low = max(1, low - 2)
        write_json(run.out / "threshold.json", dict(
            T=level / 2, average_at_T=average.get(level, 0.0),
            average_half_a_point_lower=average.get(level - 1),
            averages={f"{k / 2:g}": v for k, v in sorted(average.items())}))
        run.log(f"T = {level / 2:g}")
    level = int(2 * read_json(run.out / "threshold.json")["T"])
    for i in range(many):
        folder = control_folder(run.out, i)
        if (folder / "best.json").exists():
            continue
        run.unit(f"passages of pairing {i + 1}")
        pairing = Pairing(lab, all_shapes[i])
        cover(i, level, pairing)
        profiles = read_json(folder / "profiles.json")
        finish(lab, pairing, panel, folder, level * HALF, profiles)
        crowned(lab, pairing, panel, folder, limits[i], profiles)
    run.log("passages and best texts of every invented pairing are saved")


# ---------------------------------------------------------------- could it find a real one?

def genuine_stretch(lab, panel, f, length, r, spare=0):
    """A random run of words from the paragraphs of a family: paragraph and first word."""
    rooms = [(p, panel.end[p] - panel.start[p] - length - spare + 1) for p in panel.paragraphs(f)]
    rooms = [(p, n) for p, n in rooms if n > 0]
    if not rooms:
        return None
    k = r.randrange(sum(n for _, n in rooms))
    for p, n in rooms:
        if k < n:
            return p, k
        k -= n


def genuine(lab, level, length):
    """How often genuine prose of one length, standing in for a second text, reaches T.

    FROZEN: families come in SHA-256 order. A third of the established longer words, to the nearest
    whole number, stays. All the others count as lexical replacements by themselves.
    """
    panel, reached, tried = lab.panels["searched"], 0, 0
    for f in sorted(range(len(panel.labels)), key=lambda f: digest("genuine", length, panel.labels[f])):
        if tried == lab.plan["stretches"]:
            break
        r = rng("genuine", length, panel.labels[f])
        at = genuine_stretch(lab, panel, f, length, r)
        if at is None:
            continue
        tried += 1
        words = panel.text(at[0])[at[1]:at[1] + length]
        with lab.without(panel, f):
            places = [i for i, w in enumerate(words) if not lab.small[w] and lab.ref.families[w] >= KNOWN]
            r.shuffle(places)
            stay = set(places[:int(len(places) / 3 + 0.5)])
            choices = [(w, False, False, (w,), ()) if i in places and i not in stay
                       else (w, lab.small[w], True, (), ()) for i, w in enumerate(words)]
            best = profile(choices, lab.ref.s, lab.names)[1]
        reached += best is not None and best["score"] >= level
    return dict(stretches=tried, reached=reached, share=reached / tried if tried else 0.0)


class Garden:
    """Builds and hides the planted passages, one at a time.

    FROZEN: a planted second text follows step 5, so words may stay and grammatical twins may stand
    between lexical ones. Every twin in it is established in six searched families or more. Of the
    texts within reach the one with the most replaced words is taken, since a text made on purpose
    would change most of them. This checks the program. How often a real second text would be found
    is measured with genuine prose. Ten attempts are made for each passage. One that cannot be built
    is not found. A passage is found if the first text to reach T in the altered paragraph has at
    least half of its words inside the planted stretch.
    """
    WIDTH = 100

    def __init__(self, lab, pairing):
        self.lab, self.pairing, self.after = lab, pairing, {}
        for k, n in lab.ref.pairs.items():
            if n >= lab.plan["planted_families"]:
                self.after.setdefault(k >> 20, []).append(k & MASK)
        self.sure = lab.ref.families
        self.starts = [w for w in lab.present if pairing.twins[w]
                       and any(self.sure[v] > KNOWN for v in pairing.twins[w][0])]
        panel = lab.panels["searched"]
        self.hosts = [f for f in sorted(range(len(panel.labels)), key=lambda f: digest("planted", panel.labels[f]))
                      if any(panel.end[p] - panel.start[p] >= lab.plan["planted_words"] for p in panel.paragraphs(f))]
        self._then = {}

    def onward(self, state):
        """Every next pair of words whose two joins both occur often enough."""
        w, v, kept = state
        twins, shape, small = self.pairing.twins, self.pairing.shape, self.lab.small
        if v not in self._then:
            then = self._then[v] = {}
            for y in self.after.get(v, ()):
                then.setdefault(shape[y], []).append(y)
        then = self._then[v]
        for x in self.after.get(w, ()):
            for y in then.get(shape[x], ()):
                if x == y:
                    if kept + (not small[x]) < 3:
                        yield x, y, kept + (not small[x])
                elif self.sure[y] > KNOWN and twins[x] and (y in twins[x][0] or y in twins[x][1]):
                    yield x, y, 0

    def grow(self, r, size):
        """Two texts with the same shapes. At each step a hundred pairs of words are followed, half
        of them the ones with the most replaced words so far and half drawn from the rest."""
        twins = self.pairing.twins
        if not self.starts:
            return None
        layer = {}                                    # pair of words -> (replaced so far, pair before)
        for _ in range(self.WIDTH):
            w = r.choice(self.starts)
            layer[w, r.choice([v for v in twins[w][0] if self.sure[v] > KNOWN]), 0] = 1, None
        layers = [layer]
        for i in range(1, size):
            states = sorted(layers[-1])
            r.shuffle(states)
            states.sort(key=lambda s: -layers[-1][s][0])
            rest = states[self.WIDTH // 2:]
            r.shuffle(rest)
            new = {}
            for s in states[:self.WIDTH // 2] + rest[:self.WIDTH // 2]:
                so_far = layers[-1][s][0]
                for t in self.onward(s):
                    changed = t[0] != t[1]
                    if i + 1 < size or changed and t[1] in twins[t[0]][0]:
                        if t not in new or new[t][0] < so_far + changed:
                            new[t] = so_far + changed, s
            if not new:
                return None
            layers.append(new)
        ends = sorted(layers[-1])
        r.shuffle(ends)
        ends.sort(key=lambda s: -layers[-1][s][0])
        for state in ends:
            path = []
            for layer in reversed(layers):
                path.append(state)
                state = layer[state][1]
            path.reverse()
            if len({v for w, v, _ in path if w != v and v in twins[w][0]}) >= NEED:
                return [w for w, _, _ in path], [v for _, v, _ in path]
        return None

    def plant(self, k, level):
        """Passage k: built, set into a copy of a paragraph of the k-th family, and looked for."""
        lab, panel, plan, r = self.lab, self.lab.panels["searched"], self.lab.plan, rng("planted", k)
        both, attempts = None, 0
        while both is None and attempts < 10:
            attempts += 1
            both = self.grow(r, plan["planted_words"])
        if both is None or k >= len(self.hosts):
            return dict(built=False, found=False, attempts=attempts)
        f = self.hosts[k]
        text = panel.text(genuine_stretch(lab, panel, f, plan["planted_words"], r)[0])
        cut = r.randrange(len(text) + 1)
        words = text[:cut] + both[0] + text[cut:]
        with self.pairing.reading(panel, f):
            steps, best = profile(options(words, self.pairing.twins, lab.small), lab.ref.s, lab.names)
            own = sum(lab.ref.s(b, d) for a, b, c, d in zip(both[0], both[1], both[0][1:], both[1][1:])
                      if a != b or c != d)
        if own > (best["score"] if best else 0):
            raise AssertionError("The solver scored a planted text below its own sum")
        run = reach(steps, level)
        inside = sum(cut <= i < cut + len(both[0]) for i in range(run["start"], run["end"] + 1)) if run else 0
        agree = sum(best["start"] <= cut + i <= best["end"] and best["words"][cut + i - best["start"]] == v
                    for i, v in enumerate(both[1])) if best else 0
        return dict(
            built=True, attempts=attempts, family=panel.labels[f], score=int(own), best=best["score"] if best else 0,
            found=bool(run) and 2 * inside >= run["end"] - run["start"] + 1, planted_words_in_best=agree,
            replaced=sum(a != b for a, b in zip(*both)),
            first=" ".join(lab.names[w] for w in both[0]), second=" ".join(lab.names[w] for w in both[1]))


def stage_calibrate(run):
    path = run.out / "calibration.json"
    if path.exists():
        return
    lab = Lab(run)
    level = int(read_json(run.out / "threshold.json")["T"] * UNIT)
    prose, planted = run.out / "calibration/genuine.json", run.out / "calibration/planted.json"
    rows = read_json(prose) if prose.exists() else {}
    for length in run.plan["lengths"]:
        if str(length) not in rows:
            run.unit(f"genuine prose, {length} words")
            rows[str(length)] = genuine(lab, level, length)
            write_json(prose, rows)
    sown, garden = read_json(planted) if planted.exists() else [], None
    while len(sown) < run.plan["planted"]:
        run.unit(f"planted passage {len(sown) + 1}")
        garden = garden or Garden(lab, Pairing(lab, Shapes()))
        sown.append(garden.plant(len(sown), level))
        write_json(planted, sown)
    built, found = sum(p["built"] for p in sown), sum(p["found"] for p in sown)
    for length in run.plan["lengths"]:
        row = rows[str(length)]
        run.log(f"genuine prose, {length} words: {row['reached']} of {row['stretches']} reach T")
    run.log(f"planted passages: {built} of {len(sown)} built, {found} found")
    shortest = {f"{share:.0%}": next((n for n in run.plan["lengths"] if rows[str(n)]["share"] >= share), None)
                for share in (0.8, 0.95)}
    write_json(path, dict(genuine=rows, shortest_length_found=shortest, planted_built=built, planted_found=found))


# ---------------------------------------------------------------- the real shapes

def pieces_of(panel, n, first, last):
    """The used words of a record between two old word numbers, by paragraph, as index ranges."""
    out = []
    for p in range(panel.records[n][4], panel.records[n][5]):
        a = bisect_left(panel.old, first, panel.start[p], panel.end[p])
        b = bisect_right(panel.old, last, panel.start[p], panel.end[p])
        if a < b:
            out.append((a, b))
    return out


def best_of(lab, pairing, panel, ranges):
    """The best text that counts in some pieces of paragraphs, and the steps of every piece."""
    best, every = None, []
    for a, b in ranges:
        steps, run = profile(options(panel.words[a:b].tolist(), pairing.twins, lab.small), lab.ref.s, lab.names)
        every.append(steps)
        if run and (best is None or run["score"] > best["score"]) and not pairing.doubt(run["words"]):
            best = dict(run, at=a)
    return best, every


def prayer(run, lab, pairing, folder):
    """Test A in the old coordinates, before any conjunction was dropped.

    FROZEN: the other stretches are complete blocks of 320 words from the first word of each record.
    They come in SHA-256 order. A piece of a paragraph is read as it stands, however short. A piece
    whose best text is a set phrase or a copy scores nothing, there as in the prayer.
    """
    panel, plan = lab.panels["searched"], lab.plan
    pin, first, last = plan["prayer"]["pin"], plan["prayer"]["first"], plan["prayer"]["last"]
    size = last - first + 1
    where = next((n for n, r in enumerate(panel.records) if r[0] == pin), None)
    if where is None:
        return dict(missing="the prayer is not in the searched part")
    own = panel.records[where][1]
    blocks = [(digest("stretch", r[0], start), r[1], n, start) for n, r in enumerate(panel.records)
              if r[2] == "BB" and r[1] != own for start in range(1, r[6] - size + 2, size)]
    chosen, used = [], Counter()
    for _, label, n, start in sorted(blocks):
        if len(chosen) < plan["others"] and used[label] < plan["others_per_family"]:
            used[label] += 1
            chosen.append((panel.family[n], n, start))
    path = folder / "stretches.json"
    others = read_json(path) if path.exists() else []
    for k, (f, n, start) in enumerate(sorted(chosen)[len(others):], len(others)):
        if k % 100 == 0:
            write_json(path, others)
            run.unit(f"stretch {k + 1} of {len(chosen)} beside the prayer")
        with pairing.reading(panel, f):
            best, _ = best_of(lab, pairing, panel, pieces_of(panel, n, start, start + size - 1))
        others.append(dict(pin=panel.records[n][0], first=start, score=best["score"] if best else 0))
    write_json(path, others)
    scores = sorted((o["score"] for o in others), reverse=True)
    rare = [x for x in set(scores) if x > 0 and sum(y >= x for y in scores) <= plan["rare"] * len(scores)]
    level = min(rare) if rare else max(scores, default=0) + 1
    ranges = pieces_of(panel, where, first, last)
    result = dict(others=others, level=level, record=pin)
    with pairing.reading(panel, panel.family[where]):
        best, every = best_of(lab, pairing, panel, ranges)
        words = [panel.words[i] for a, b in ranges for i in range(a, b)]
        longer = [w for w in words if not lab.small[w]]
        result.update(
            best=best, words_read=len(words), longer_words=len(longer),
            with_any_twin=sum(pairing.twins[w] is not None for w in longer),
            with_lexical_twin=sum(bool(pairing.twins[w] and pairing.twins[w][0]) for w in longer))
        for (a, b), steps in zip(ranges, every):
            got = reach(steps, level)
            if got:
                p = bisect_right(panel.start, a) - 1
                shift = a - panel.start[p]
                moved = dict(got, start=got["start"] + shift, end=got["end"] + shift)
                result["passage"] = dict(paragraph=p, run=moved, doubt=pairing.doubt(got["words"]),
                                         text=describe(lab, panel, p, moved, raw=True),
                                         next=onward(lab, pairing, panel, p, moved))
                break
    score = best["score"] if best else 0
    result["score"] = score
    result["p"] = (1 + sum(y >= score for y in scores)) / (1 + len(scores)) if score else 1.0
    return result


def typed_copies(lab, pairing, panel, found):
    """Every typed place with four or more words in a row of the same shapes as a passage.

    Each is scored as typed: the words of the second text there, a join counting if either word
    differs from the typed one, with the family of that copy left out of the counts.
    """
    shape, by_family, rows = pairing.shape, {}, []
    for k, item in enumerate(found):
        text = item["run"]["words"]
        pattern, hits = [shape[w] for w in text], {}
        for j in range(len(text) - 3):
            for i, p in panel.find(pattern[j:j + 4], shape.__getitem__, pairing.members):
                hits.setdefault((p, i - j), []).append(j)
        for (p, base), js in hits.items():
            js.sort()
            runs = [[js[0], js[0]]]
            for j in js[1:]:
                if j == runs[-1][1] + 1:
                    runs[-1][1] = j
                else:
                    runs.append([j, j])
            for a, b in runs:
                by_family.setdefault(panel.family[panel.record[p]], []).append((k, base + a, a, b + 4))
    for f, places in sorted(by_family.items()):
        with lab.without(panel, f):
            for k, i, a, b in places:
                second = found[k]["run"]["words"][a:b]
                typed = panel.words[i:i + b - a].tolist()
                differ = [x != y for x, y in zip(typed, second)]
                score = sum(lab.ref.s(x, y) for x, y, c, d in zip(second, second[1:], differ, differ[1:]) if c or d)
                at = found[k]["text"]["first"]
                rows.append(dict(passage=k + 1, passage_at=f"{at['pin']} {at['paragraph']}.{at['word']}", words=b - a,
                                 first_word_of_passage=a + 1, score=int(score),
                                 typed=" ".join(lab.names[w] for w in typed), **panel.place(i)))
    return sorted(rows, key=lambda r: (r["passage"], -r["words"], r["pin"], r["record_word"]))


def stage_real(run, base=None, panel_name="searched", lab=None, want=("A", "B", "C", "D")):
    """Score the real shapes once. T and every invented pairing are already on disk."""
    folder = (base or run.out) / "real"
    if (folder / "best.json").exists():
        return
    level = int(read_json(run.out / "threshold.json")["T"] * UNIT)
    lab = lab or Lab(run)
    panel, parts = lab.panels[panel_name], MEASURES if "D" in want else MEASURES[:1]
    if not all((folder / p).exists() for p in parts):
        run.unit("the real shapes")
        measure(run, lab, Shapes(), panel, folder, "the real shapes", parts=parts[:1])
        if "D" in want and not (folder / parts[1]).exists():
            near = Counter()
            rows = beside(lab, Pairing(lab, Shapes()), panel, near)
            write_json(folder / "near.json", sorted(
                ([lab.names[u], lab.names[w], n] for (u, w), n in near.items()), key=lambda t: (-t[2], t)))
            write_json(folder / parts[1], rows)
    pairing = Pairing(lab, Shapes())
    if "A" in want and not (folder / "prayer.json").exists():
        write_json(folder / "prayer.json", prayer(run, lab, pairing, folder))
    limits = read_array(folder / "limits.bin", "q")
    profiles = settle_in_slices(run, lab, pairing, panel, folder, limits, level, "the real shapes")
    if not (folder / "passages.json").exists():
        run.unit("passages of the real shapes")
        finish(lab, pairing, panel, folder, level, profiles, raw=True)
    if not (folder / "copies.json").exists():
        run.unit("typed copies of the passages")
        kept = [f for f in read_json(folder / "passages.json") if not f["doubt"]]
        write_json(folder / "copies.json", typed_copies(lab, pairing, panel, kept))
    run.unit("the best text of the real shapes")
    crowned(lab, pairing, panel, folder, limits, profiles, raw=True)
    run.log("the real shapes are scored")


def stage_comparison(run):
    """‘Abdu’l-Bahá with the real shapes, the same T and the same counts."""
    folder = run.out / "comparison"
    if (folder / "best.json").exists():
        return
    if not (run.out / "panels/comparison/counts.json").exists():
        run.unit("reading the comparison author")
        corpus.prepare_other(run.source(), run.out, run.log, "comparison")
    lab = Lab(run, "comparison")
    panel, level = lab.panels["comparison"], int(read_json(run.out / "threshold.json")["T"] * UNIT)
    if not all((folder / p).exists() for p in MEASURES):
        run.unit("the comparison author")
        measure(run, lab, Shapes(), panel, folder, "the comparison author")
    pairing, limits = Pairing(lab, Shapes()), read_array(folder / "limits.bin", "q")
    profiles = settle_in_slices(run, lab, pairing, panel, folder, limits, level, "the comparison author")
    run.unit("passages of the comparison author")
    finish(lab, pairing, panel, folder, level, profiles)
    # FROZEN: whole records in SHA-256 order until they hold as many words as the searched part.
    wanted, words, allowed = len(lab.panels["searched"].words), 0, set()
    for n in sorted(range(len(panel.records)), key=lambda n: digest("comparison", panel.records[n][0])):
        if words >= wanted:
            break
        for p in range(panel.records[n][4], panel.records[n][5]):
            allowed.add(p)
            words += panel.end[p] - panel.start[p]
    best = crown(lab, pairing, panel, limits, profiles, allowed)
    write_json(folder / "best.json", dict(words=words, wanted=wanted, best=best))
    run.log("the comparison author is scored")


# ---------------------------------------------------------------- the four tests

def tail(k, n, p):
    """The chance of k or more successes in n tries. Logarithms keep large counts in range."""
    if k <= 0 or p >= 1:
        return 1.0
    return min(1.0, fsum(exp(lgamma(n + 1) - lgamma(i + 1) - lgamma(n - i + 1) + i * log(p) + (n - i) * log(1 - p))
                         for i in range(k, n + 1)))


def leaders(counts, many):
    return [name for name, n in sorted(counts.items(), key=lambda t: (-t[1], t[0]))[:many] if n]


def compare(run, base):
    """The real shapes beside the invented pairings: best text, number of passages, near and far."""
    plan, many = run.plan, len(pairings(run))
    real = base / "real"
    controls = [control_folder(base, i) for i in range(many)]
    out = {}
    if (real / "passages.json").exists():
        found, best = read_json(real / "passages.json"), read_json(real / "best.json")
        theirs = [read_json(c / "passages.json") for c in controls]
        crowns = [read_json(c / "best.json") for c in controls]
        score = best["run"]["score"] if best else 0
        scores = [c["run"]["score"] if c else 0 for c in crowns]
        out["B"] = dict(score=score, controls=scores, p=(1 + sum(s >= score for s in scores)) / (1 + many)
                        if score else 1.0)
        n = counted(found)
        counts = [counted(t) for t in theirs]
        families = Counter(f["family"] for f in found if not f["doubt"])
        without = leaders(families, plan["leave_out"])
        less, others = counted(found, without), [counted(t, without) for t in theirs]
        out["C"] = dict(count=n, controls=counts, p=(1 + sum(c >= n for c in counts)) / (1 + many),
                        without=without, count_without=less, beaten_without=sum(less > c for c in others))
        # What the last sentence of step 6 would leave if it were taken alone. It decides nothing.
        def literal(some):
            return counted([f for f in some if not f.get("shortcut_drops")])
        each = [literal(t) for t in theirs]
        out["C"]["with_the_shortcut"] = dict(count=literal(found), controls=each,
                                             controls_as_many=sum(c >= literal(found) for c in each))
        out["B"]["shortcut_drops"] = bool(best and best["shortcut_drops"])
        rises = [[i["next"].get("gain") for i in t if not i["doubt"]] for t in [found] + theirs]
        def tally(some):
            return dict(rises=sum(g is not None and g > 0 for g in some), falls_or_level=sum(
                g is not None and g <= 0 for g in some), missing=sum(g is None for g in some))
        out["continuation"] = dict(real=tally(rises[0]), invented=tally([g for t in rises[1:] for g in t]))
        out["reasons"] = dict(real=Counter(f["doubt"] or "counted" for f in found),
                              invented=Counter(f["doubt"] or "counted" for t in theirs for f in t))
        # Counted passages that hold four or more words of a set phrase, or four or more typed elsewhere.
        for name, part in (("with_set_phrase_inside", "common_part"), ("with_typed_part_inside", "typed_part")):
            out[name] = dict(real=sum(bool(f.get(part)) for f in found),
                             invented=sum(bool(f.get(part)) for t in theirs for f in t))
        mine, tops = read_json(real / "best-parts.json"), [read_json(c / "best-parts.json") for c in controls]
        out["parts"] = {}
        for name in PARTS:
            here, each = counted(found, name=name), [counted(t, name=name) for t in theirs]
            out["parts"][name] = dict(
                count=here, average_of_controls=sum(each) / many, controls_as_many=sum(c >= here for c in each),
                best=mine[name], best_of_controls=max(t[name] for t in tops),
                controls_as_good=sum(t[name] >= mine[name] for t in tops))
    if (real / "beside.json").exists():
        rows, theirs = read_json(real / "beside.json"), [read_json(c / "beside.json") for c in controls]
        mine, each = ratio(rows), [ratio(t) for t in theirs]
        without = leaders({label: found["all"][0] for label, found in rows}, plan["leave_out"])
        less, others = ratio(rows, without=without), [ratio(t, without=without) for t in theirs]
        out["D"] = dict(mine, controls=[e["ratio"] for e in each],
                        p=(1 + sum(e["ratio"] >= mine["ratio"] for e in each)) / (1 + many),
                        without=without, ratio_without=less["ratio"],
                        beaten_without=sum(less["ratio"] > e["ratio"] for e in others),
                        parts={name: dict(ratio(rows, name), controls_as_high=sum(
                            ratio(t, name)["ratio"] >= ratio(rows, name)["ratio"] for t in theirs)) for name in PARTS})
    return out


def stage_tests(run):
    path = run.out / "tests.json"
    if path.exists():
        return
    plan, out = run.plan, compare(run, run.out)
    maps, calibration = read_json(run.out / "maps/selected.json"), read_json(run.out / "calibration.json")
    prepared, a = read_json(run.out / "prepared.json"), read_json(run.out / "real/prayer.json")
    beside_, theirs = read_json(run.out / "comparison/beside.json"), read_json(run.out / "comparison/best.json")
    out["A"] = {k: v for k, v in a.items() if k not in ("others", "passage")}
    out["A"].update(stretches=len(a.get("others", ())), p=a.get("p", 1.0), boundaries=prepared["prayer"])
    if "words_read" in a and "separate_conjunctions" in prepared["prayer"]:
        # Step 1 uses paragraphs of eight words or more, so a very short paragraph of the prayer is not read.
        out["A"]["in_short_paragraphs"] = (prepared["prayer"]["body"] - a["words_read"]
                                           - prepared["prayer"]["separate_conjunctions"])
    adjusted = holm({k: out[k]["p"] for k in "ABCD"})

    # Conditions can only take a pass away.
    words = len(read_array(run.out / "panels/searched/words.bin", "i"))
    other_words = len(read_array(run.out / "panels/comparison/words.bin", "i"))
    other = counted(read_json(run.out / "comparison/passages.json"))
    top = theirs["best"]["run"]["score"] if theirs["best"] else 0
    n = out["C"]["count"]
    rate = tail(n, n + other, words / (words + other_words)) if n else 1.0
    out["comparison"] = dict(words=other_words, passages=other, best_in_available_words=top, words_for_best=theirs["words"],
                             words_requested=words,
                             D=ratio(beside_))
    need = plan["beat"]
    conditions = dict(
        A={},
        B={"beats the best of the comparison author": out["B"]["score"] > top},
        C={f"beats {need} pairings without its three leading families": out["C"]["beaten_without"] >= need,
           "beats the rate of the comparison author, p <= .05": rate <= 0.05},
        D={f"beats {need} pairings without its three leading families": out["D"]["beaten_without"] >= need})
    out["C"]["rate_p"] = rate

    # Reasons that leave a test open.
    decisive = calibration["genuine"][str(plan["decisive_length"])]["share"]
    weak = []
    if decisive < plan["decisive_share"]:
        weak.append(f"genuine prose of {plan['decisive_length']} words reaches T in only {decisive:.1%}")
    if calibration["planted_found"] < plan["planted_found"]:
        weak.append(f"{calibration['planted_found']} of {calibration['planted_built']} planted passages were found")
    apart = [] if all(maps["inside"].values()) else ["the real shapes lie outside the range of the pairings"]
    few = [] if out["A"]["stretches"] >= plan["others_least"] else ["too few other stretches"]
    if not prepared["prayer"]["agrees"]:
        few.append("the prayer does not have its 320 undotted words where they were counted before")
    thin = []
    if out["D"]["near"] < plan["near_pairs"]:
        thin.append(f"only {out['D']['near']} near pairs")
    if out["D"]["families"] < plan["near_families"]:
        thin.append(f"only {out['D']['families']} families with a near pair")
    # The comparison is a requirement of test B. Never pad with repeated records.
    shorter = [] if theirs["words"] >= words else ["comparison author has fewer words than required"]
    open_ = dict(A=weak + few, B=weak + apart + shorter, C=weak + apart, D=apart + thin)
    for k in "ABCD":
        passed = adjusted[k] <= 0.05 and all(conditions[k].values())
        out[k].update(adjusted=adjusted[k], conditions=conditions[k], open_because=open_[k],
                      verdict="inconclusive" if open_[k] else "passes" if passed else "misses")
    out["caution"] = ("The real shapes were not drawn from the invented pairings. The ranks compare them and are "
                      "not exact error rates, with or without Holm's correction.")
    write_json(path, out)
    for k in "ABCD":
        run.log(f"test {k}: p {out[k]['p']:.4f}, adjusted {adjusted[k]:.4f}, {out[k]['verdict']}")


def stage_packet(run):
    import packet
    packet.build(run)


# ---------------------------------------------------------------- the reserve, only on request

def reserve(run, words, tests, level):
    """Score the reserve once with the frozen program. Never called by `run`.

    Its texts are read against the counts, the vocabulary, the pairings and T of the searched part.
    With --tests D only the ratio is saved and no word is printed.
    """
    if words != OPEN:
        raise SystemExit(f'The reserve stays closed. To open it: --open-reserve "{OPEN}"')
    if not (run.out / "tests.json").exists():
        raise SystemExit("Finish the searched part first")
    base = run.out / "reserve"
    opened = base / "opened.json"
    if not opened.exists():
        write_json(opened, dict(tests=tests, level=level))
        run.log(f"THE RESERVE IS OPENED for {tests} at {level}")
    elif read_json(opened) != dict(tests=tests, level=level):
        raise SystemExit(f"The reserve was opened for {read_json(opened)}. It is scored once.")
    if not (run.out / "panels/reserve/counts.json").exists():
        run.unit("reading the reserve")
        corpus.prepare_other(run.source(), run.out, run.log, "reserve")
    lab = Lab(run, "reserve")
    panel = lab.panels["reserve"]
    all_shapes = pairings(run)
    if tests == "D":
        for i, shapes in enumerate(all_shapes + [Shapes()]):
            folder = control_folder(base, i) if i < len(all_shapes) else base / "real"
            if not (folder / "beside.json").exists():
                run.unit(f"pairing {i + 1}")
                write_json(folder / "beside.json", beside(lab, Pairing(lab, shapes), panel))
                run.log(f"reserve, pairing {i + 1}")
        got = compare(run, base)["D"]
        result = dict(D={k: got[k] for k in ("ratio", "p")}, passes=got["p"] <= level)
    else:
        stage_controls(run, base, "reserve", lab, MEASURES[:1])
        micro = int(read_json(run.out / "threshold.json")["T"] * UNIT)
        for i, shapes in enumerate(all_shapes):
            folder = control_folder(base, i)
            if not (folder / "best.json").exists():
                run.unit(f"passages of pairing {i + 1}")
                pairing, limits = Pairing(lab, shapes), read_array(folder / "limits.bin", "q")
                profiles = settle(lab, pairing, panel, [p for p, v in enumerate(limits) if v >= micro], micro)
                finish(lab, pairing, panel, folder, micro, profiles)
                crowned(lab, pairing, panel, folder, limits, profiles)
        stage_real(run, base, "reserve", lab, want=("B", "C"))
        got = compare(run, base)
        result = {k: dict(got[k], passes=got[k]["p"] <= level) for k in tests}
        import packet
        packet.build(run, base, "reserve", lab)
    write_json(base / "result.json", result)
    run.log("the reserve is scored: " + json.dumps(
        {k: v for k, v in result.items()} if tests == "D" else {k: result[k]["p"] for k in tests}))


# ---------------------------------------------------------------- commands

def status(run):
    done = dict(
        prepare=(run.out / "prepared.json").exists(), maps=(run.out / "maps/selected.json").exists(),
        controls=sum((control_folder(run.out, i) / "beside.json").exists() for i in range(run.plan["controls"])),
        threshold=(run.out / "threshold.json").exists(), calibrate=(run.out / "calibration.json").exists(),
        real=(run.out / "real/best.json").exists(), comparison=(run.out / "comparison/best.json").exists(),
        tests=(run.out / "tests.json").exists(), packet=(run.out / "packet/key/sets.json").exists(),
        reserve_opened=(run.out / "reserve/opened.json").exists())
    for name, value in done.items():
        print(f"{name:15} {value}")
    size = sum(p.stat().st_size for p in run.out.rglob("*") if p.is_file())
    print(f"{'on disk':15} {size / 1e6:.0f} MB")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("run", "status", "reserve") + STAGES)
    parser.add_argument("--out", type=Path, required=True, help="folder for every output, such as .work/run")
    parser.add_argument("--collection", type=Path, help="data/collection of the pinned inventory")
    parser.add_argument("--minutes", type=float, default=0, help="stop in good time and resume on the next call")
    parser.add_argument("--until", choices=STAGES, help="with run: the last stage to do")
    parser.add_argument("--settings", type=Path, help="for invented collections only")
    parser.add_argument("--open-reserve", default="", help="with reserve: the phrase that opens it")
    parser.add_argument("--tests", choices=("B", "C", "BC", "D"), default="BC", help="with reserve")
    parser.add_argument("--level", type=float, choices=(0.05, 0.025), default=0.05, help="with reserve")
    args = parser.parse_args(argv)
    run = Run(args.out, args.collection, args.minutes, args.settings)
    if args.command == "status":
        status(run)
        return 0
    run.freeze()
    try:
        if args.command == "reserve":
            reserve(run, args.open_reserve, args.tests, args.level)
            return 0
        wanted = STAGES if args.command == "run" else (args.command,)
        for name in wanted:
            place = STAGES.index(name)
            if args.command != "run" and place and not finished(run, STAGES[place - 1]):
                raise SystemExit(f"Stage {STAGES[place - 1]} comes first")
            done = finished(run, name)
            globals()[f"stage_{name}"](run)
            if not done:
                run.log(f"stage {name} is done; {memory():.0f} MB in use at most so far")
            if name == args.until:
                break
        run.log("finished " + (args.until or args.command))
    except Pause as p:
        run.log(f"PAUSED before {p}. Run the same command again to go on. {memory():.0f} MB in use at most.")
    return 0


def memory():
    """The most memory this process has held, in megabytes."""
    most = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return most / (1 << 20 if sys.platform == "darwin" else 1 << 10)


def finished(run, stage):
    if stage == "controls":
        return all((control_folder(run.out, i) / "beside.json").exists() for i in range(run.plan["controls"]))
    if stage == "threshold":
        return (run.out / "threshold.json").exists() and all(
            (control_folder(run.out, i) / "best.json").exists() for i in range(run.plan["controls"]))
    return (run.out / {"prepare": "prepared.json", "maps": "maps/selected.json", "calibrate": "calibration.json",
                       "real": "real/best.json", "comparison": "comparison/best.json", "tests": "tests.json",
                       "packet": "packet/key/sets.json"}[stage]).exists()


if __name__ == "__main__":
    sys.exit(main())
