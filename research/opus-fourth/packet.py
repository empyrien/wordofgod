"""Packets for masked readers, and the scoring of their answers. See commands.md for the order.

    cuts           two readers judge the cutting, two others say what kind of pair each free pair is
    cuts-score     the gate for each language, and the kinds
    sorting        braces from 96 passages and 24 folded texts, and the check on memory
    sorting-score  the reader's columns in place of the counts, against the same shuffles

Prompts and keys go to different folders. Only the prompts may reach a reader. Every sheet asks
for one JSON object, saved under the same name with .json in the answers folder. All packets
belong to the primary run.
"""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shuffle import Shuffles, balanced, generator, pools, tally, upper  # noqa: E402
import study as st  # noqa: E402
from wording import REACH, gap, lifted, neighbours, stretches, written  # noqa: E402

TEXTS = HERE / "prompts"
CUTTERS, KINDERS, SORTERS, RECALLERS = ([f"{job}-{i}" for i in (1, 2)] for job in ("cutter", "kind", "sorter", "recaller"))
ROUND = 10  # sets on one sheet for a sorter
PLACES = 40  # passages on one sheet for a recaller
ASKED = 3  # pairs of one passage asked for memory at most, on different sheets
KINDS = 1200  # free pairs whose kind is asked, the ones in most combinations first
LETTERS = str.maketrans("أإٱیىکۀہەھۃ", "اااييكههههة")  # one letter for what typists write in several ways


def ranked(items, *label, key=str):
    """Items in the order of a hash, the only shuffle used in a packet."""
    return sorted(items, key=lambda x: sha256("/".join(("opus-fourth", *map(str, label), key(x))).encode()).hexdigest())


def flip(*label):
    return int(sha256("/".join(("opus-fourth", *map(str, label))).encode()).hexdigest(), 16) & 1


# What a reader sees


def plain(form):
    """A typed word without vowel signs, stretching or typists' letter forms."""
    return "".join(c for c in form if not unicodedata.category(c).startswith("M") and c not in "ـ‌‍").translate(LETTERS)


class Pages:
    """Chosen stretches as they stand on the page, aligned with the words of the count."""

    def __init__(self, study, positions):
        text = self.text = study.text
        self.study, self.lines, self.pairs, wanted = study, {}, defaultdict(list), {text.where[p] for p in positions}
        starts = defaultdict(dict)
        for n in wanted:
            para = text.paras[n]
            starts[text.records[para.record][0], para.number][para.base] = n
        for p in text.pairs:
            if p.para in wanted:
                self.pairs[p.para].append(p)
        pins = {pin for pin, _ in starts}
        for pin, _, _, _, paragraphs in study.source.records("searched"):
            for number, raw in enumerate(paragraphs, 1) if pin in pins else ():
                base = 0
                for page, _, _ in stretches(raw, written, study.rules.guarded) if (pin, number) in starts else ():
                    line = text.line([study.toks[f] for f, _ in page])
                    if line.key and base in starts[pin, number]:
                        self.lines[starts[pin, number][base]] = [w for _, w in page], line
                    base += len(line.key)

    def at(self, pos):
        """The page, the line and the number of this word in it."""
        n = self.text.where[pos]
        return (*self.lines[n], pos - self.text.paras[n].start)

    def member(self, pos, size):
        """A member as readers see it in a brace, and as it stands on the page.

        Without joined و, the first preposition and vowel signs. In Persian the ی that joins the
        next word goes too, since it stands on the second member only. Real and folded words are
        treated alike.
        """
        page, line, i = self.at(pos)
        shown = []
        for j in range(i, i + size):
            form = plain(page[line.at[j]])[line.typed[j] :]
            if j == i and line.prep[j]:
                form = lifted(form)
            if line.tag[j] and form[-1:] == "ي" and form[-2:-1] in "اوه" and self.study.cutter.known(st.spell(form[:-1])):
                form = form[:-1]
            shown.append(form)
        return " ".join(shown), " ".join(page[line.at[j]] for j in range(i, i + size))

    def around(self, pos, size, reach=12):
        """The place with both members marked, never beyond an explicit gap."""
        page, line, a = self.at(pos)
        out, para = list(page), self.text.paras[self.text.where[pos]]
        for lo, hi in ((a, a + size), (a + size, a + 2 * size)):
            first, last = line.at[lo], line.at[hi - 1]
            out[first] = ("و⟦" + _after_letter(out[first])) if line.typed[lo] else "⟦" + out[first]
            out[last] += "⟧"
        lo, hi = max(0, line.at[a] - reach), min(len(page), line.at[a + 2 * size - 1] + reach + 1)
        head = "⋯" if lo else "[…]" if para.before.omits else ""
        tail = "⋯" if hi < len(page) else "[…]" if para.after.omits else ""
        return " ".join(w for w in (head, *out[lo:hi], tail) if w)

    def hidden(self, group):
        """The words between and around the braces, which a sorter does not see."""
        _, line, first = self.at(group[0].pos)
        words, start = whole_words(self.study, line), group[0].pos - first
        for p in group:
            words[p.pos - start : p.pos - start + 2 * p.size] = ["|"] * (2 * p.size)
        return " ".join(words[max(0, first - 12) : group[-1].pos - start + 2 * group[-1].size + 12])

    def blanked(self, group, target, one, two):
        """The passage with one brace. Whatever else و joins is blank, taken for a pair or not."""
        page, line, first = self.at(group[0].pos)
        start = group[0].pos - first
        hide = {j for i in range(1, len(line.key)) if line.join[i] for j in (i - 1, i) if not line.part[j]}
        for p in self.pairs[group[0].para]:
            hide.update(range(p.pos - start, p.pos - start + 2 * p.size))
        brace = range(target.pos - start, target.pos - start + 2 * target.size)
        end = group[-1].pos - start + 2 * group[-1].size - 1
        lo, hi = max(0, line.at[first] - 10), min(len(page), line.at[end] + 11)
        word = {t: i for i, t in enumerate(line.at)}
        out = []
        for t in range(lo, hi):
            i = word.get(t)
            if i in brace or i in hide:
                new = f"{{ 1 {one} | 2 {two} }}" if i in brace else "[…]"
                out += [new] if out[-1:] != [new] else []
            elif i is not None or plain(page[t]) != "و":  # a lone و joins only what is blank
                out.append(page[t])
        return " ".join(out)


def _after_letter(form):
    """Drop the first letter with its marks."""
    i = 1
    while i < len(form) and st.tokens(form[i]) == []:
        i += 1
    return form[i:]


def whole_words(study, line):
    """The words of a line without و, spelled one way but with article and pronoun."""
    return [st.spell(study.toks.words[t]) for t in line.rest]


# Sheets and replies


def sittings(prompts, reader, name, head, items, size):
    """Write (id, text) items on sheets, each with the full instructions. Return who asked what."""
    folder, sheets = prompts / reader, {}
    folder.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(items), size):
        path = folder / f"{name}-{i // size + 1:02}.md"
        path.write_text(head.strip() + "\n\n" + "\n".join(text for _, text in items[i : i + size]).rstrip() + "\n", encoding="utf8")
        sheets[f"{reader}/{path.name}"] = [code for code, _ in items[i : i + size]]
    return sheets


def text_of(name):
    return (TEXTS / name).read_text(encoding="utf8")


def folders(args):
    for path in (args.prompts, args.key):
        if Path(path).exists():
            sys.exit(f"{path} exists. Choose a new destination.")
    return st.fresh(args.prompts), st.fresh(args.key)


def close(prompts, key, stage, sheets, *before):
    """Seal the key, and with it the digest of every prompt."""
    st.write(key / "prompts.json", {name: st.digest(prompts / name) for name in sheets})
    st.seal(key, stage, "primary", *before)
    print(f"prompts: {prompts} ({len(sheets)} sheets)")


def sent(prompts, key):
    """The prompts must still be the ones that the key was made with."""
    for name, value in st.load(key / "prompts.json").items():
        path = Path(prompts) / name
        if not path.exists() or st.digest(path) != value:
            sys.exit(f"{path} is not the prompt that was written with this key.")


TWICE = object()


def _once(items):
    out = {}
    for name, value in items:
        out[name] = TWICE if name in out and out[name] != value else value
    return out


def answers(folder, sheets, valid):
    """Read the first object of the reply to every sheet.

    An answer counts only on the sheet that asked for it. Whatever cannot be used is missing and
    logged, never repaired. valid(id, value) returns the value to use, or None.
    """
    got, log, read = defaultdict(dict), [], {}
    for name, codes in sheets.items():
        def note(code, problem):
            log.append({"sheet": name, "id": code, "problem": problem})

        path, data = Path(folder) / Path(name).with_suffix(".json"), None
        try:
            raw = path.read_bytes()
            read[name], text = sha256(raw).hexdigest(), raw.decode("utf8")
            data, end = json.JSONDecoder(object_pairs_hook=_once).raw_decode(text, text.index("{"))
            if "{" in text[end:]:
                note("", "more than one object, the first counts")
        except OSError:
            note("", "no reply")
        except ValueError:
            note("", "no JSON object")
        for code in data or ():
            if code not in codes:
                note(code, "asked on another sheet" if any(code in c for c in sheets.values()) else "never asked")
        for code in codes:
            value = None
            if data is not None and code not in data:
                note(code, "no answer")
            elif data is not None and data[code] is TWICE:
                note(code, "answered twice")
            elif data is not None:
                value = valid(code, data[code])
                if value is None:
                    note(code, "not a valid answer")
            if value is not None:
                got[name.split("/")[0]][code] = value
    return got, log, read


def one_of(*choices):
    """Accept exactly these words, whatever their case, with or without a full stop."""
    return lambda _, value: next((c for c in choices if isinstance(value, (str, int)) and str(value).strip().rstrip(".").lower() == c.lower()), None)


# Cutting and kinds


def cuts(args):
    before = st.opened("primary", (args.census, "census"))
    prompts, key = folders(args)
    study = st.Study.of(args)
    chosen, rows = st.matched(study, before)
    text, places = study.text, study.places.all
    voting = {n for v in chosen for n in (v.a, v.b)}
    items, use = [], Counter()
    for v, r in zip(chosen, rows):
        if study.neutral(r) and r["clear"] >= 0:
            use.update(study.title(places[n].type) for n in (v.a, v.b) if places[n].type in study.free)
    free = sorted(use, key=lambda t: (-use[t], t))[:KINDS]
    for tag in (0, 1):
        types = set()
        for n in sorted(voting, key=lambda n: places[n].mark):
            if places[n].tag == tag and places[n].type not in types and len(types) < 100:
                types.add(places[n].type)
                p = text.pairs[places[n].pair]
                items.append((st.PASSAGE[tag], "pair", p.pos, p.size))
    items += rejected(study, 50, [size for _, _, _, size in items] or [1])
    pages, sheets, record = Pages(study, [pos for _, _, pos, _ in items]), {}, {}
    for code, (language, sort, pos, size) in enumerate(ranked(items, "cuts", key=lambda x: str(x[2])), 1):
        record[f"C{code:03}"] = {"language": language, "sort": sort, "at": text.address(pos), "size": size, "text": pages.around(pos, size)}
    names = {f"K{i:04}": t for i, t in enumerate(ranked(free, "kinds"), 1)}
    for reader in CUTTERS:
        sheets.update(sittings(prompts, reader, "cuts", text_of("cuts.md"), [(c, f"{c}. {record[c]['text']}\n") for c in ranked(record, reader)], 50))
    for reader in KINDERS:
        lines = []
        for c in ranked(names, reader):
            two = names[c].split(" / ")
            lines.append((c, f"{c}. {' / '.join(two[::-1] if flip(reader, c) else two)}"))
        sheets.update(sittings(prompts, reader, "kinds", text_of("kinds.md"), lines, 100))
    st.write(key / "cuts-key.json", {"sheets": sheets, "cuts": record, "kinds": names})
    close(prompts, key, "cuts-key", sheets, before)


def rejected(study, n, sizes):
    """Some places of و where no pair was taken, marked as long as the pairs that were."""
    text, out, left = study.text, [], {0: n, 1: n}
    taken = {p.pos + p.size for p in text.pairs}
    numbers = ranked(range(len(text.paras)), "rejected")[: 40 * n]
    pages = Pages(study, [text.paras[para].start for para in numbers])
    for para in numbers:
        _, line, _ = pages.at(text.paras[para].start)
        for i in range(1, len(line.key)):
            tag, start = line.tag[i], text.paras[para].start
            if line.join[i] and start + i not in taken and not line.part[i] and not line.part[i - 1] and left[tag]:
                size = sizes[int(sha256(f"size/{text.address(start + i)}".encode()).hexdigest(), 16) % len(sizes)]
                while size > 1 and (i < size or i + size > len(line.key) or any(line.join[i - size + 1 : i]) or any(line.join[i + 1 : i + size])):
                    size -= 1
                left[tag] -= 1
                out.append((st.PASSAGE[tag], "no pair", start + i - size, size))
                break
    return out


def cuts_score(args):
    """Each reader alone must accept 85 pairs in a hundred, as the plan says.

    That is less than agreeing on the same 85, which is counted apart and decides nothing.
    """
    key = st.opened("primary", (args.key, "cuts-key"))
    sent(args.prompts, key)
    note, yes_no, kind = st.load(key / "cuts-key.json"), one_of("yes", "no"), one_of("O", "R", "E", "N")
    got, log, read = answers(args.answers, note["sheets"], lambda c, v: (yes_no if c[0] == "C" else kind)(c, v))
    out, tables, passed, outcome = st.fresh(args.out), {}, {}, {}
    for language in st.PASSAGE:
        for sort in ("pair", "no pair"):
            codes = [c for c, r in note["cuts"].items() if r["language"] == language and r["sort"] == sort]
            said = [[got[r].get(c) for c in codes] for r in CUTTERS]
            tables[f"{language}, {sort}"] = {
                "shown": len(codes), "accepted_by_each": [s.count("yes") for s in said], "missing_by_each": [s.count(None) for s in said],
                "accepted_by_both": sum(a == b == "yes" for a, b in zip(*said)), "same_answer": sum(a == b is not None for a, b in zip(*said)),
            }
        t = tables[f"{language}, pair"]
        passed[language] = t["shown"] >= 30 and all(100 * y >= 85 * t["shown"] for y in t["accepted_by_each"])
        t["both_accept_the_same_85_in_100"] = t["shown"] >= 30 and 100 * t["accepted_by_both"] >= 85 * t["shown"]
        outcome[language] = "passes" if passed[language] else "too few shown" if t["shown"] < 30 else "fails"
    # Persian is left out of the count if it does not pass. Without Arabic the count is
    # inconclusive in any case, so Arabic stays in and the sorting can still be done.
    kinds = {title: [got[r].get(code, "?") for r in KINDERS] for code, title in note["kinds"].items()}
    told = {
        "outcome": outcome, "passed": passed, "languages": {"Arabic": True, "Persian": passed["Persian"]}, "tables": tables,
        "agreement_on_kinds": Counter("".join(sorted(k)) for k in kinds.values()), "problems": len(log),
    }
    st.write(out / "cuts.json", {**told, "answers": read, "kinds": kinds})
    st.table(out / "problems.csv", log)
    st.seal(out, "cuts", "primary", key)
    print(json.dumps(told, ensure_ascii=False, indent=1))


# Sorting


def passages(study, rows, chosen, facts, most=96):
    """Passages with the most clear neighbours, chosen without regard to any written order."""
    text, places, of = study.text, study.places.all, study.places.of
    clear = {}
    for v, r in zip(chosen, rows):
        clear[frozenset((places[v.a].type, places[v.b].type))] = r["clear"] >= facts["cut_off"] and study.neutral(r)
    pool = []
    for chain in neighbours(text):
        best = None
        for lo in range(chain.start, max(chain.start, chain.stop - 7) + 1):
            group = [text.pairs[i] for i in range(lo, min(lo + 7, chain.stop))]
            nodes = [of[i] for i in range(lo, lo + len(group))]
            if len(group) < 4 or min(nodes) < 0 or any(places[n].order is None for n in nodes):
                continue
            keys = [k for p in group for m in study.types.words[p.type] for k in m]
            tag = st.PASSAGE[max(text.tag[p.pos] for p in group)]
            if len(set(keys)) < len(keys) or sum(p.type in study.free for p in group) < 2 or not facts["cuts"]["languages"][tag]:
                continue
            edges = [(i, j) for i in range(len(group)) for j in range(i + 1, len(group)) if gap(group[i], group[j]) < REACH]
            score = sum(clear.get(frozenset((group[i].type, group[j].type)), False) for i, j in edges)
            if score and (best is None or score > best[0]):
                best = score, lo, nodes, edges
        if best:
            pool.append(best)
    pool = ranked(pool, "passage", key=lambda b: places[b[2][0]].mark)
    pool.sort(key=lambda b: -b[0])
    used, homes, out = set(), set(), {"BB": [], "BH": []}
    for best in pool:
        _, home, author, _ = text.record(text.pairs[best[1]].pos)
        if home in homes or used & set(best[2]) or len(out[author]) >= most:
            continue
        homes.add(home), used.update(best[2]), out[author].append(best)
    few = min(out, key=lambda a: len(out[a]))
    first = out[few][: most // 2]
    return first + out["BH" if few == "BB" else "BB"][: most - len(first)]


def folded_passages(study, rows, n):
    """Sets made from two genuine texts, in which the right sorting is known."""
    folds, rng, text, out, homes = st.Folds(study, rows), generator("folded sets"), study.text, [], set()
    for _ in range(20000):
        if len(out) == n:
            break
        author, tag, _ = folds.cases[int(rng.random() * len(folds.cases))]
        lo, hi, home = folds.stretch(rng, author, tag, size=100)
        steps = [folds.cases[int(rng.random() * len(folds.cases))][2] for _ in range(3 + int(rng.random() * 4))]
        one = folds.walk(rng, lo, hi, steps)
        if not one or home in homes:
            continue
        other = folds.similar(rng, author, tag, home, lo, hi, size=100)
        two = folds.walk(rng, *other[:2], steps, [text.form[p] for p in one])
        if two and other[2] not in homes and len({text.key[p] for p in one + two}) == 2 * len(one):
            homes |= {home, other[2]}
            out.append((one, two))
    return out


def sorting(args):
    before, folded = st.opened("primary", (args.census, "census"), (args.fold, "fold"))
    prompts, key = folders(args)
    study, facts = st.Study.of(args), st.load(folded / "fold.json")
    chosen, rows = st.matched(study, before)
    text, places = study.text, study.places.all
    real = passages(study, rows, chosen, facts, args.passages)
    made = folded_passages(study, st.scorable(study, rows, facts["cuts"]), args.folded)
    positions = [p.pos for _, lo, nodes, _ in real for p in text.pairs[lo : lo + len(nodes)]] + [p for one, two in made for p in one + two]
    pages, usual, votes, typed = Pages(study, positions), study.places.usual(), set(), defaultdict(list)
    for p, n in zip(text.pairs, study.places.of):
        typed[n].append(text.address(p.pos))
    sets, groups = [], {}
    for score, lo, nodes, edges in real:
        group = text.pairs[lo : lo + len(nodes)]
        kept = []
        for i, j in edges:
            p, q = group[i], group[j]
            both = frozenset((p.type, q.type))
            if both & study.free and both not in votes and study.neutral(study.sound(text, p.type, q.type, p.pos, q.pos)):
                votes.add(both)
                kept.append((i, j))
        members = [[pages.member(p.pos + side * p.size, p.size) for side in ((1, 0) if p.order else (0, 1))] for p in group]
        pin, number, _ = text.address(group[0].pos)
        sets.append({
            "sort": "passage", "record": pin, "paragraph": number, "words": [text.address(p.pos)[2] for p in group], "nodes": nodes,
            "edges": kept, "members": [[shown for shown, _ in m] for m in members], "written": [[w for _, w in m] for m in members],
            "clear": score, "pairs": [study.title(p.type) for p in group], "free": [int(p.type in study.free) for p in group],
            "marks": [places[n].mark[:12] for n in nodes], "orders": [p.order for p in group], "usual": [usual[n] for n in nodes],
            "copies": [[at for at in typed[n] if at != text.address(p.pos)] for p, n in zip(group, nodes)],
            "hidden": pages.hidden(group), "next": later(study, lo + len(nodes), group),
        })
        groups[len(sets) - 1] = group
    for one, two in made:
        members = [[pages.member(p, 1) for p in pair] for pair in zip(one, two)]
        sets.append({
            "sort": "folded", "members": [[shown for shown, _ in m] for m in members], "written": [[w for _, w in m] for m in members],
            "sources": [text.address(one[0]), text.address(two[0])],
        })
    order = ranked(range(len(sets)), "sets", key=lambda n: json.dumps(sets[n]["members"], ensure_ascii=False))
    record = {f"S{i:03}": sets[n] for i, n in enumerate(order, 1)}
    sheets, shown = {}, {}
    for reader in SORTERS:
        lines = []
        for code in ranked(record, reader):
            turns = shown[f"{reader}/{code}"] = [flip(reader, code, i) for i in range(len(record[code]["members"]))]
            braces = [f"{i}. {{ 1 {m[t]} | 2 {m[1 - t]} }}" for i, (m, t) in enumerate(zip(record[code]["members"], turns), 1)]
            lines.append((code, f"### {code}\n\n" + "\n".join(braces) + "\n"))
        sheets.update(sittings(prompts, reader, "sorting", text_of("sorting.md"), lines, ROUND))
    asked, rounds = to_recall(study, chosen, rows, facts, record)
    group_of = {code: groups.get(n) for code, n in zip(record, order)}
    for reader in RECALLERS:
        for r, codes in enumerate(rounds, 1):
            lines = []
            for code in ranked(codes, reader):
                name, i = asked[code]
                turn = shown[f"{reader}/{code}"] = flip(reader, code)
                m = record[name]["members"][i]
                lines.append((code, f"### {code}\n\n{pages.blanked(group_of[name], group_of[name][i], m[turn], m[1 - turn])}\n"))
            sheets.update(sittings(prompts, reader, f"memory-{r}", text_of("memory.md"), lines, PLACES))
    signs = cues(study, [s for s in record.values() if s["sort"] == "folded"])
    fair = all(v < 0.65 for v in signs["shown"].values())
    st.write(key / "sorting-key.json", {
        "sheets": sheets, "sets": record, "shown": shown, "asked": asked, "cues": signs, "fair": fair,
        "step_2": [c for c in ranked(record, "columns") if for_columns(record[c])][:24],
    })
    st.table(key / "display.csv", [
        {"set": c, "brace": i, "shown": a, "written": b}
        for c, s in record.items() for i, (m, w) in enumerate(zip(s["members"], s["written"]), 1) for a, b in zip(m, w) if a != b
    ])
    close(prompts, key, "sorting-key", sheets, before, folded)
    print(f"{len(real)} passages with {sum(len(s.get('edges', ())) for s in sets)} neighbours to score, {len(made)} folded sets")
    print(f"{len(asked)} places to ask for memory" + ("" if len(asked) >= st.ENOUGH else f". Fewer than {st.ENOUGH}: the sorting cannot pass."))
    print(f"Folded neighbours sorted rightly by signs that need no understanding: {json.dumps(signs, ensure_ascii=False)}")
    print("" if fair else "DO NOT SEND. A mere sign sorts 65 in 100 folded neighbours, so they cannot show that a reader understands.")


def to_recall(study, chosen, rows, facts, record):
    """Places to ask for memory, chosen before anyone answers: only those the shuffle can turn.

    Three to a passage at most, one in each round, so that no sheet shows a passage twice.
    """
    used = {n for v, r in zip(chosen, rows) if r["clear"] >= facts["cut_off"] and study.neutral(r) and facts["cuts"]["languages"][r["passage"]] for n in (v.a, v.b)}
    used |= {n for s in record.values() if s["sort"] == "passage" for n in s["nodes"]}
    movable = {n for _, pool in pools(study.places.all, used, study.free, study.title) for n in pool}
    asked, rounds = {}, [[] for _ in range(ASKED)]
    for code, s in record.items():
        some = [i for i, n in enumerate(s["nodes"]) if n in movable] if s["sort"] == "passage" else []
        for r, i in enumerate(ranked(some, "memory", code)[:ASKED]):
            rounds[r].append((code, i))
    for r, places in enumerate(rounds):
        rounds[r] = [f"M{len(asked) + k:03}" for k in range(1, len(places) + 1)]
        asked.update(zip(rounds[r], places))
    return asked, [codes for codes in rounds if codes]


def cues(study, folded):
    """How well do signs that need no understanding sort the folded sets? One half is chance.

    A sign puts the word with more of it in column A. Those on the page only are hidden by the
    plain display. They are listed to show what it removes.
    """
    def marked(word):
        return any(unicodedata.category(c).startswith("M") for c in word)

    tests = {
        "shown": {
            "length": lambda shown, page: len(shown), "alphabet": lambda shown, page: shown,
            "commonness": lambda shown, page: study.vocab.get(st.spell(shown), 0), "پ چ ژ گ": lambda shown, page: any(c in "پچژگ" for c in shown),
            "ء ؤ ئ آ": lambda shown, page: any(c in "ءؤئآ" for c in shown),
        },
        "on the page only": {
            "vowel signs": lambda shown, page: marked(page), "ی or ک": lambda shown, page: any(c in "یکۀ" for c in page),
            "joined و or a preposition": lambda shown, page: len(plain(page)) - len(shown),
        },
    }
    out = {}
    for where, signs in tests.items():
        out[where] = {}
        for name, sign in signs.items():
            right = []
            for s in folded:
                lead = [(sign(m[0], w[0]) > sign(m[1], w[1])) - (sign(m[0], w[0]) < sign(m[1], w[1])) for m, w in zip(s["members"], s["written"])]
                right += [0.5 if not a or not b else float(a == b) for a, b in zip(lead, lead[1:])]
            out[where][name] = round(math.fsum(right) / len(right), 3) if right else 0.5
    return out


def for_columns(s):
    """Can the written columns be told from those of custom? The passages of step 2 are chosen now."""
    kept = [o == u for o, u in zip(s.get("orders", ()), s.get("usual", ())) if u is not None]
    return len(s["members"]) >= 5 and sum(kept) >= 2 and len(kept) - sum(kept) >= 2


def later(study, i, group):
    """The next four pairs of the record, fixed now for the third reading step.

    Nothing is taken from beyond an explicit gap, after which the text need not go on.
    """
    text, out = study.text, []
    n, used = group[0].para, {k for p in group for m in study.types.words[p.type] for k in m}
    while i < len(text.pairs) and len(out) < 4:
        p, place = text.pairs[i], study.places.of[i]
        if text.paras[p.para].record != text.paras[n].record or any(text.paras[m].after for m in range(n, p.para)):
            break
        keys = {k for m in study.types.words[p.type] for k in m}
        if place >= 0 and study.places.all[place].order is not None and not keys & used:
            used |= keys
            _, number, word = text.address(p.pos)
            out.append({"paragraph": number, "word": word, "node": place, "pair": study.title(p.type), "free": int(p.type in study.free)})
        i += 1
    return out


def recalled(study, source, hidden):
    """Three hidden words in a row, given by a reader who claims to know the passage."""
    said = whole_words(study, study.text.line([study.toks[t] for t in st.tokens(source)]))
    kept = hidden.split()
    runs = {tuple(kept[i : i + 3]) for i in range(len(kept) - 2) if "|" not in kept[i : i + 3]}
    return any(tuple(said[i : i + 3]) in runs for i in range(len(said) - 2))


def sorted_as(sets):
    """What a reply to a sorting or memory sheet must hold."""
    side = one_of("1", "2")

    def valid(code, value):
        if code[0] == "M":
            return side(code, value)
        if not isinstance(value, dict):
            return None
        letters = value.get("A")
        letters = "".join(map(str, letters)) if isinstance(letters, list) else letters
        letters = "".join(letters.split()) if isinstance(letters, str) else ""
        if len(letters) != len(sets[code]["members"]) or set(letters) - set("12"):
            return None
        same, source = value.get("same"), value.get("source")
        same = [n for n in same if isinstance(n, int)] if isinstance(same, list) else []
        return {"A": [int(c) - 1 for c in letters], "same": same, "source": source if isinstance(source, str) else ""}

    return valid


def sorting_score(args):
    """The count again, with each sorter's columns in place of the four counts."""
    before, folded, key = st.opened("primary", (args.census, "census"), (args.fold, "fold"), (args.key, "sorting-key"))
    sent(args.prompts, key)
    note, kinds = st.load(key / "sorting-key.json"), st.load(folded / "fold.json")["cuts"]["kinds"]
    got, log, read = answers(args.answers, note["sheets"], sorted_as(note["sets"]))
    out, study = st.fresh(args.out), st.Study.of(args)
    places, usual, sets = study.places.all, study.places.usual(), note["sets"]
    real = {c: s for c, s in sorted(sets.items()) if s["sort"] == "passage"}
    if any(s["marks"] != [places[n].mark[:12] for n in s["nodes"]] for s in real.values()):
        sys.exit("The key does not match the places rebuilt from the collection.")
    ids = {r["id"] for r in st.rows_of(folded / "scored.csv")}
    used = {n for v, r in zip(*st.matched(study, before)) if r["id"] in ids for n in (v.a, v.b)}
    shuffles = Shuffles(places, used | {n for s in real.values() for n in s["nodes"]}, study.free, study.title)
    # Fixed by the key, whatever comes back.
    planned = [(c, i, j) for c, s in real.items() for i, j in s["edges"] if shuffles.moves((s["nodes"][i], s["nodes"][j], 0))]
    result = {"run": "primary", "denominator": len(planned), "problems": len(log), "readers": {}}
    both, plainly, able, picks = [], [], True, {}
    folds = [c for c in sets if c not in real]
    for reader in SORTERS:
        # 0 if the reference member of a brace went to column A, 1 if the other did
        mine = {c: [a ^ t for a, t in zip(got[reader][c]["A"], note["shown"][f"{reader}/{c}"])] for c in sets if c in got[reader]}
        known = [c for c in real if c in mine and recalled(study, got[reader][c]["source"], real[c]["hidden"])]
        picks[reader] = {c: mine[c] for c in real if c in mine and c not in known}
        edges = []
        for c, i, j in planned:
            if c in picks[reader]:
                s = real[c]
                edges.append((s["nodes"][i], s["nodes"][j], mine[c][i] ^ mine[c][j]))
                if all(kinds.get(s["pairs"][k]) == ["N", "N"] for k in (i, j) if s["free"][k]):
                    plainly.append(edges[-1])
        some, missing = shuffles.compare(edges), len(sets) - len(mine)
        shown = sum(len(sets[c]["members"]) - 1 for c in folds)
        right = sum(a == b for c in folds if c in mine for a, b in zip(mine[c], mine[c][1:]))
        fit = shown > 0 and right >= 0.65 * shown and missing <= 0.1 * len(sets)
        able, both = able and fit, both + edges
        result["readers"][reader] = {
            "folded_right": right / max(1, shown), "able": fit, "missing_sets": missing, "known_passages": known,
            "answered": len(edges), "p": some.get("p"),
            "gain": some.get("gain", 0) * len(edges) / max(1, len(planned)),  # no answer counts as no gain
            "same_marked": sum(len(got[reader][c]["same"]) for c in mine),
        }
    result["both"] = shuffles.compare(both)
    result["balanced over custom"] = custom = balanced(shuffles, both, usual).told(list(map(shuffles.seen, both)))
    result["neither opposites, ranked nor echoes"] = shuffles.compare(plainly)
    result["memory"] = recall = memory(note, got, sets, places, shuffles)
    result["leads"] = leads(real, places, shuffles, *picks.values())
    result["cues"] = note["cues"]
    if recall["p"] <= 0.05:
        name = "void: others placed single pairs better than custom from the words around, so the texts are known"
    elif not recall["examined"]:
        name = "no result: memory could not be examined"
    elif not note["fair"]:
        name = "no result: a mere sign sorts the folded sets"
    elif not able:
        name = "no result: a sorter fell short on folded sets or left more than one set in ten"
    elif result["both"].get("p", 1) > 0.05 or min(r["gain"] for r in result["readers"].values()) <= 0:
        name = "no support"
    elif len(custom["n"]) < 2 or min(custom["n"].values()) < st.ENOUGH or custom["p"] > 0.05:
        name = "passes as planned, but custom kept together may explain it"
    else:
        name = "passes"
    result["verdict"] = name
    st.write(out / "result.json", {**result, "answers": read})
    st.table(out / "problems.csv", log)
    st.seal(out, "sorting", "primary", before, folded, key)
    print(json.dumps(result, ensure_ascii=False, indent=1))


def memory(note, got, sets, places, shuffles):
    """Do others place a pair better than its usual order, with every other pair blank?

    The places were fixed with the key. Unless a hundred were asked and nine in ten answered by
    each, nothing is known, and the sorting cannot pass. Even a clean check does not prove that
    a reader has never learned the text.
    """
    rows, seen, chance, missing = [], 0, [], []
    for reader in RECALLERS:
        missing.append(sum(code not in got[reader] for code in note["asked"]))
        for code, (name, i) in note["asked"].items():
            if code in got[reader]:
                node = sets[name]["nodes"][i]
                guess = (int(got[reader][code]) - 1) ^ note["shown"][f"{reader}/{code}"]  # the order the reader believes
                rows.append(shuffles.rows[node] if guess else shuffles.rows[node] ^ shuffles.full)
                seen += places[node].order == guess
                chance.append(shuffles.chance[node] if guess else 1 - shuffles.chance[node])
    asked = len(note["asked"])
    return {
        "asked_of_each": asked, "missing_by_each": missing, "examined": asked >= st.ENOUGH and max(missing) <= 0.1 * asked,
        "right": seen, "expected": math.fsum(chance), "p": upper(seen, tally(rows, shuffles.rounds)) if rows else 1.0,
    }


def leads(real, places, shuffles, one, two):
    """Passages that both sorters divide exactly as written, and how many the shuffles would give."""
    out, expected = [], 0.0
    for c, s in real.items():
        if c in one and c in two and len({a ^ b for a, b in zip(one[c], two[c])}) == 1:
            every, some = shuffles.full, 0
            for n, side in zip(s["nodes"], one[c]):
                row = shuffles.rows[n] ^ (shuffles.full if side else 0)
                every, some = every & row, some | row
            share = bin(every | some ^ shuffles.full).count("1") / shuffles.rounds
            expected += share
            if len({places[n].order ^ side for n, side in zip(s["nodes"], one[c])}) == 1:
                out.append({"set": c, "record": s["record"], "paragraph": s["paragraph"], "words": s["words"], "share_of_shuffles": share})
    return {"passages": out, "expected": expected}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--changed", metavar="REASON", help="go on although a program changed, and log why")
    stages = parser.add_subparsers(dest="stage", required=True)
    needs = {
        "cuts": ("collection", "census", "prompts", "key"), "cuts-score": ("prompts", "key", "answers", "out"),
        "sorting": ("collection", "census", "fold", "prompts", "key"),
        "sorting-score": ("collection", "census", "fold", "prompts", "key", "answers", "out"),
    }
    for name, inputs in needs.items():
        stage = stages.add_parser(name)
        for i in inputs:
            stage.add_argument(i)
        if name == "sorting":
            stage.add_argument("--passages", type=int, default=96)
            stage.add_argument("--folded", type=int, default=24)
    args = parser.parse_args()
    args.rules = st.GUARDED
    if args.changed:
        st.CHANGED.append(args.changed)
    {"cuts": cuts, "cuts-score": cuts_score, "sorting": sorting, "sorting-score": sorting_score}[args.stage](args)


if __name__ == "__main__":
    main()
