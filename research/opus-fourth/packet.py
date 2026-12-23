"""Packets for masked readers, and the scoring of their answers. See commands.md for the order.

    cuts           are the two members joined as equals? what kind of pair is each free pair?
    cuts-score     the gate for each language, and the kinds
    sorting        braces from 96 passages and 24 folded texts, and the check on memory
    sorting-score  the reader's columns in place of the counts, against the same shuffles

Prompts and keys go to different folders. Only the prompts may reach a reader. Every session
file asks for one JSON object, saved under the same name with .json in the answers folder.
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
from shuffle import Shuffles, balanced, generator, tally, upper  # noqa: E402
import study as st  # noqa: E402
from wording import REACH, gap, neighbours, written  # noqa: E402

TEXTS = HERE / "prompts"
CUTTERS, SORTERS, RECALLERS = ([f"{job}-{i}" for i in (1, 2)] for job in ("cutter", "sorter", "recaller"))
ROUND = 10  # sets in one sitting
KINDS = 1200  # free pairs whose kind is asked, the ones in most combinations first


def ranked(items, *label, key=str):
    """Items in the order of a hash, the only shuffle used in a packet."""
    return sorted(items, key=lambda x: sha256("/".join(("opus-fourth", *map(str, label), key(x))).encode()).hexdigest())


def flip(*label):
    return int(sha256("/".join(("opus-fourth", *map(str, label))).encode()).hexdigest(), 16) & 1


class Pages:
    """The written form of chosen paragraphs, aligned with the words of the count."""

    def __init__(self, study, wanted):
        self.study, self.lines = study, {}
        by_pin = defaultdict(set)
        for pin, number in wanted:
            by_pin[pin].add(number)
        for pin, _, _, _, paragraphs in study.source.records("searched"):
            for number in by_pin.get(pin, ()):
                page = written(paragraphs[number - 1])
                line = study.text.line([study.toks[f] for f, _ in page])
                self.lines[pin, number] = [w for _, w in page], line

    def words(self, pos, size):
        """A member for a brace, without joined و, first preposition and vowel signs.

        A sign left over from للعباد could tell which member stood first.
        """
        pin, number, word = self.study.text.address(pos)
        page, line = self.lines[pin, number]
        out = []
        for i in range(word - 1, word - 1 + size):
            form = page[line.at[i]]
            if line.typed[i]:
                form = _after_letter(form)
            if i == word - 1 and line.prep[i]:
                form = _after_letter(form)
                form = "ا" + form if line.prep[i] == ord("ل") - 0x600 and line.form[i] == 1 else form
            out.append("".join(c for c in form if not unicodedata.category(c).startswith("M")))
        return " ".join(out)

    def around(self, pos, size, reach=12):
        """The passage with both members marked."""
        pin, number, word = self.study.text.address(pos)
        page, line = self.lines[pin, number]
        a, mid, end = word - 1, word - 1 + size, word - 1 + 2 * size
        out = list(page)
        for lo, hi in ((a, mid), (mid, end)):
            first, last = line.at[lo], line.at[hi - 1]
            joined = line.typed[lo]
            out[first] = ("و⟦" + _after_letter(out[first])) if joined else "⟦" + out[first]
            out[last] += "⟧"
        return " ".join(out[max(0, line.at[a] - reach) : line.at[end - 1] + reach + 1])


def _after_letter(form):
    """Drop the first letter with its marks."""
    i = 1
    while i < len(form) and st.tokens(form[i]) == []:
        i += 1
    return form[i:]


def sittings(prompts, reader, name, head, items, size):
    """Write the items in files of a fixed size, each with the full instructions."""
    folder = prompts / reader
    folder.mkdir(parents=True, exist_ok=True)
    files = []
    for i in range(0, len(items), size):
        path = folder / f"{name}-{i // size + 1:02}.md"
        path.write_text(head.strip() + "\n\n" + "\n".join(items[i : i + size]).rstrip() + "\n", encoding="utf8")
        files.append(f"{reader}/{path.name}")
    return files


def close(prompts, key, stage, files, *before):
    """Seal the key, and with it the digest of every prompt."""
    st.write(key / "prompts.json", {f: st.digest(prompts / f) for f in files})
    st.seal(key, stage, *before)
    print(f"prompts: {prompts} ({len(files)} files)")


def answers(folder, files):
    """Read what came back. A missing or broken file leaves its items without an answer."""
    out, broken = defaultdict(dict), []
    for name in files:
        path = Path(folder) / Path(name).with_suffix(".json")
        try:
            text = path.read_text(encoding="utf8")
            data = json.loads(text[text.index("{") : text.rindex("}") + 1])
        except (OSError, ValueError):
            data = None
        if isinstance(data, dict):
            out[name.split("/")[0]].update(data)
        else:
            broken.append(name)
    return out, broken


def folders(args):
    for path in (args.prompts, args.key):
        if Path(path).exists():
            sys.exit(f"{path} exists. Choose a new destination.")
    return st.fresh(args.prompts), st.fresh(args.key)


# Cutting and kinds


def cuts(args):
    before = st.opened((args.census, "census"))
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
    items += rejected(study, 50)
    wanted = {text.address(pos)[:2] for _, _, pos, _ in items}
    pages, files, record = Pages(study, wanted), [], {}
    for code, (language, sort, pos, size) in enumerate(ranked(items, "cuts", key=lambda x: str(x[2])), 1):
        record[f"C{code:03}"] = {
            "language": language, "sort": sort, "at": text.address(pos), "size": size, "text": pages.around(pos, size),
        }
    names = {f"K{i:04}": t for i, t in enumerate(ranked(free, "kinds"), 1)}
    for reader in CUTTERS:
        lines = [f"{c}. {record[c]['text']}\n" for c in ranked(record, reader)]
        files += sittings(prompts, reader, "cuts", (TEXTS / "cuts.md").read_text(encoding="utf8"), lines, 50)
        lines = []
        for c in ranked(names, reader):
            two = names[c].split(" / ")
            lines.append(f"{c}. {' / '.join(two[::-1] if flip(reader, c) else two)}")
        files += sittings(prompts, reader, "kinds", (TEXTS / "kinds.md").read_text(encoding="utf8"), lines, 100)
    st.write(key / "cuts-key.json", {"files": files, "cuts": record, "kinds": names})
    close(prompts, key, "cuts-key", files, before)


def rejected(study, n):
    """Some places of و where no pair was found, to see what the rule misses."""
    text, out, left = study.text, [], {0: n, 1: n}
    taken = {p.pos + p.size for p in text.pairs}
    numbers = ranked(range(len(text.paras)), "rejected")[: 40 * n]
    where, lines = defaultdict(dict), {}
    for para in numbers:
        r, number, _, _ = text.paras[para]
        where[text.records[r][0]][number] = para
    for pin, _, _, _, paragraphs in study.source.records("searched"):
        for number, para in where.get(pin, {}).items():
            lines[para] = text.line([study.toks[t] for t in st.tokens(paragraphs[number - 1])])
    for para in numbers:
        line, start = lines[para], text.paras[para][2]
        for i in range(1, len(line.key)):
            tag = line.tag[i]
            if line.join[i] and start + i not in taken and not line.part[i] and not line.part[i - 1] and left[tag]:
                left[tag] -= 1
                out.append((st.PASSAGE[tag], "no pair", start + i - 1, 1))
                break
    return out


def cuts_score(args):
    key = st.opened((args.key, "cuts-key"))
    note = st.load(key / "cuts-key.json")
    got, broken = answers(args.answers, note["files"])
    out, tables, passed = st.fresh(args.out), {}, {}
    for language in st.PASSAGE:
        for sort in ("pair", "no pair"):
            codes = [c for c, r in note["cuts"].items() if r["language"] == language and r["sort"] == sort]
            yes = {r: sum(str(got[r].get(c, "")).strip().lower() == "yes" for c in codes) for r in CUTTERS}
            tables[f"{language}, {sort}"] = {"shown": len(codes), "yes": yes}
        shown = tables[f"{language}, pair"]
        passed[language] = shown["shown"] >= 30 and all(100 * y >= 85 * shown["shown"] for y in shown["yes"].values())
    # Persian is left out of the count if it fails. Without Arabic the count is inconclusive in
    # any case, so Arabic stays in and the sorting can still be done.
    languages = {"Arabic": True, "Persian": passed["Persian"]}
    kinds = {}
    for code, title in note["kinds"].items():
        kinds[title] = [str(got[r].get(code, "?")).strip().upper()[:1] or "?" for r in CUTTERS]
    both = Counter("".join(sorted(k)) for k in kinds.values())
    told = {"passed": passed, "languages": languages, "tables": tables, "broken_files": broken, "agreement_on_kinds": both}
    st.write(out / "cuts.json", {**told, "kinds": kinds})
    st.seal(out, "cuts", key)
    print(json.dumps(told, ensure_ascii=False, indent=1))


# Sorting


def passages(study, rows, chosen, facts, most=96):
    """Passages with the most clear neighbours, chosen without regard to any written order."""
    text, places, of = study.text, study.places.all, study.places.of
    clear = {}
    for v, r in zip(chosen, rows):
        both = frozenset((places[v.a].type, places[v.b].type))
        clear[both] = r["clear"] >= facts["cut_off"] and study.neutral(r)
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
        pin, home, author, _ = text.record(text.pairs[best[1]].pos)
        if home in homes or used & set(best[2]) or len(out[author]) >= most:
            continue
        homes.add(home), used.update(best[2]), out[author].append(best)
    half = most // 2
    few = min(out, key=lambda a: len(out[a]))
    other = "BH" if few == "BB" else "BB"
    first = out[few][:half]
    return first + out[other][: most - len(first)]


def folded_passages(study, rows, n):
    """Sets made from two genuine texts, in which the right sorting is known."""
    folds, rng, text, out, homes = st.Folds(study, rows), generator("folded sets"), study.text, [], set()
    gaps = [r["word_b"] - r["word_a"] for r in rows]
    for _ in range(20000):
        if len(out) == n:
            break
        author, tag, _ = folds.cases[int(rng.random() * len(folds.cases))]
        lo, hi, home = folds.stretch(rng, author, tag, size=100)
        size = 4 + int(rng.random() * 4)
        steps = [gaps[int(rng.random() * len(gaps))] for _ in range(size - 1)]
        one = folds.walk(rng, lo, hi, steps)
        if not one or home in homes:
            continue
        other = folds.similar(rng, author, tag, home, lo, hi, size=100)
        two = folds.walk(rng, *other[:2], steps, [text.form[p] for p in one])
        if two and other[2] not in homes and len({text.key[p] for p in one + two}) == 2 * size:
            homes |= {home, other[2]}
            out.append((one, two))
    return out


def sorting(args):
    before, folded = st.opened((args.census, "census"), (args.fold, "fold"))
    prompts, key = folders(args)
    study, facts = st.Study.of(args), st.load(folded / "fold.json")
    chosen, rows = st.matched(study, before)
    text, places = study.text, study.places.all
    real = passages(study, rows, chosen, facts, args.passages)
    made = folded_passages(study, st.scorable(study, rows, facts["cuts"]), args.folded)
    positions = [p.pos for _, lo, nodes, _ in real for p in text.pairs[lo : lo + len(nodes)]] + [p for one, two in made for p in one + two]
    pages = Pages(study, {text.address(p)[:2] for p in positions})
    sets, votes, typed, seen = [], set(), defaultdict(list), defaultdict(Counter)
    for p, n in zip(text.pairs, study.places.of):
        typed[n].append(text.address(p.pos))
    for p in places:
        seen[p.type][p.order] += 1
    for score, lo, nodes, edges in real:
        group = text.pairs[lo : lo + len(nodes)]
        kept = []
        for i, j in edges:
            p, q = group[i], group[j]
            both, sound = frozenset((p.type, q.type)), study.sound(text, p.type, q.type, p.pos, q.pos)
            if both & study.free and both not in votes and study.neutral(sound):
                votes.add(both)
                kept.append((i, j))
        members = []
        for p in group:
            left, right = pages.words(p.pos, p.size), pages.words(p.pos + p.size, p.size)
            members.append([right, left] if p.order else [left, right])  # the reference member first
        pin, number, first = text.address(group[0].pos)
        sets.append({
            "sort": "passage", "record": pin, "paragraph": number, "words": [text.address(p.pos)[2] for p in group], "nodes": nodes,
            "edges": kept, "members": members, "clear": score, "pairs": [study.title(p.type) for p in group],
            "free": [int(p.type in study.free) for p in group], "marks": [places[n].mark[:12] for n in nodes],
            "orders": [p.order for p in group],
            "usual": [None if seen[p.type][0] == seen[p.type][1] else int(seen[p.type][1] > seen[p.type][0]) for p in group],
            "copies": [[at for at in typed[n] if at != text.address(p.pos)] for p, n in zip(group, nodes)],
            "hidden": hidden(study, pages, group), "next": later(study, lo + len(nodes), group),
        })
    for one, two in made:
        sets.append({
            "sort": "folded", "members": [[pages.words(a, 1), pages.words(b, 1)] for a, b in zip(one, two)],
            "sources": [text.address(one[0]), text.address(two[0])],
        })
    record = {f"S{i:03}": s for i, s in enumerate(ranked(sets, "sets", key=lambda s: json.dumps(s["members"], ensure_ascii=False)), 1)}
    files, shown = [], {}
    for reader in SORTERS:
        lines = []
        for code in ranked(record, reader):
            turns = [flip(reader, code, i) for i in range(len(record[code]["members"]))]
            shown[f"{reader}/{code}"] = turns
            braces = [f"{i}. {{ 1 {m[t]} | 2 {m[1 - t]} }}" for i, (m, t) in enumerate(zip(record[code]["members"], turns), 1)]
            lines.append(f"### {code}\n\n" + "\n".join(braces) + "\n")
        files += sittings(prompts, reader, "sorting", (TEXTS / "sorting.md").read_text(encoding="utf8"), lines, ROUND)
    asked = {}
    for code, s in record.items():
        if s["sort"] == "passage":
            i = ranked([i for i, f in enumerate(s["free"]) if f], "memory", code)[0]
            asked[code] = i
    for reader in RECALLERS:
        lines = []
        for code in ranked(asked, reader):
            s, i = record[code], asked[code]
            t = flip(reader, code)
            shown[f"{reader}/{code}"] = t
            a, b = s["members"][i][t], s["members"][i][1 - t]
            lines.append(f"### {code}\n\n{blanked(study, pages, s, i, a, b)}\n")
        files += sittings(prompts, reader, "memory", (TEXTS / "memory.md").read_text(encoding="utf8"), lines, 2 * ROUND)
    st.write(key / "sorting-key.json", {
        "files": files, "sets": record, "shown": shown, "asked": asked, "step_2": [c for c in ranked(asked, "columns") if for_columns(record[c])][:24],
    })
    close(prompts, key, "sorting-key", files, before, folded)
    print(f"{len(real)} passages with {sum(len(s.get('edges', ())) for s in sets)} neighbours to score, {len(made)} folded sets")
    print(f"{sum(for_columns(record[c]) for c in asked)} passages would suit reading step 2, which takes 24.")


def for_columns(s):
    """Can the written columns be told from those of custom? The passages of step 2 are chosen now."""
    kept = [o == u for o, u in zip(s["orders"], s["usual"]) if u is not None]
    return len(s["orders"]) >= 5 and sum(kept) >= 2 and len(kept) - sum(kept) >= 2


def whole_words(study, line):
    """The words of a line without و, spelled one way but with article and pronoun."""
    return [st.spell(study.toks.words[t]) for t in line.rest]


def hidden(study, pages, group):
    """The words between and around the pairs, which a sorter does not see."""
    pin, number, first = study.text.address(group[0].pos)
    words, start = whole_words(study, pages.lines[pin, number][1]), group[0].pos - first + 1
    for p in group:
        words[p.pos - start : p.pos - start + 2 * p.size] = ["|"] * (2 * p.size)
    return " ".join(words[max(0, first - 13) : group[-1].pos - start + 2 * group[-1].size + 12])


def later(study, i, group):
    """The next four pairs of the record, fixed now for the third reading step."""
    text, out = study.text, []
    record = text.paras[group[0].para][0]
    used = {k for p in group for m in study.types.words[p.type] for k in m}
    while i < len(text.pairs) and text.paras[text.pairs[i].para][0] == record and len(out) < 4:
        p, n = text.pairs[i], study.places.of[i]
        keys = {k for m in study.types.words[p.type] for k in m}
        if n >= 0 and study.places.all[n].order is not None and not keys & used:
            used |= keys
            _, number, word = text.address(p.pos)
            out.append({"paragraph": number, "word": word, "node": n, "pair": study.title(p.type), "free": int(p.type in study.free)})
        i += 1
    return out


def blanked(study, pages, s, i, a, b):
    """The passage with one brace. Every other pair is blank, so that no neighbour can help."""
    page, line = pages.lines[s["record"], s["paragraph"]]
    out = list(page)
    for j, (word, pair) in enumerate(zip(s["words"], s["pairs"])):
        size = len(pair.split(" / ")[0].split())
        lo, hi = line.at[word - 1], line.at[word - 2 + 2 * size]
        out[lo] = f"{{ 1 {a} | 2 {b} }}" if j == i else "[…]"
        out[lo + 1 : hi + 1] = [""] * (hi - lo)
    size = len(s["pairs"][-1].split(" / ")[0].split())
    lo, hi = line.at[s["words"][0] - 1], line.at[s["words"][-1] - 2 + 2 * size]
    return " ".join(w for w in out[max(0, lo - 10) : hi + 11] if w)


def columns(answer, turns):
    """For each brace, 0 if the reference member went to column A, 1 if the other did."""
    letters = str(answer.get("A", "")) if isinstance(answer, dict) else ""
    letters = "".join(c for c in letters if c not in " ,;[]'\"")
    if len(letters) != len(turns) or set(letters) - set("12"):
        return None
    return [(int(c) - 1) ^ t for c, t in zip(letters, turns)]


def recalled(study, answer, text):
    """Three hidden words in a row, given by a reader who claims to know the passage."""
    source = str(answer.get("source") or "") if isinstance(answer, dict) else ""
    said = whole_words(study, study.text.line([study.toks[t] for t in st.tokens(source)]))
    kept = text.split()
    runs = {tuple(kept[i : i + 3]) for i in range(len(kept) - 2) if "|" not in kept[i : i + 3]}
    return any(tuple(said[i : i + 3]) in runs for i in range(len(said) - 2))


def sorting_score(args):
    """The count again, with each sorter's columns in place of the four counts."""
    before, folded, key = st.opened((args.census, "census"), (args.fold, "fold"), (args.key, "sorting-key"))
    note, kinds = st.load(key / "sorting-key.json"), st.load(folded / "fold.json")["cuts"]["kinds"]
    got, broken = answers(args.answers, note["files"])
    out, study = st.fresh(args.out), st.Study.of(args)
    places, sets = study.places.all, note["sets"]
    real = {c: s for c, s in sorted(sets.items()) if s["sort"] == "passage"}
    if any(s["marks"] != [places[n].mark[:12] for n in s["nodes"]] for s in real.values()):
        sys.exit("The key does not match the places rebuilt from the collection.")
    ids = {r["id"] for r in st.rows_of(folded / "scored.csv")}
    used = {n for v, r in zip(*st.matched(study, before)) if r["id"] in ids for n in (v.a, v.b)}
    shuffles = Shuffles(places, used | {n for s in real.values() for n in s["nodes"]}, study.free, study.title)
    # Fixed by the key, whatever comes back.
    planned = [(c, i, j) for c, s in real.items() for i, j in s["edges"] if shuffles.moves((s["nodes"][i], s["nodes"][j], 0))]
    result = {"denominator": len(planned), "broken_files": broken, "readers": {}}
    both, plain, ready, picks = [], [], True, {}
    for reader in SORTERS:
        mine = {c: columns(got[reader].get(c), note["shown"][f"{reader}/{c}"]) for c in sets}
        known = [c for c, s in real.items() if recalled(study, got[reader].get(c), s["hidden"])]
        picks[reader] = {c: mine[c] for c in real if mine[c] and c not in known}
        edges = []
        for c, i, j in planned:
            if c in picks[reader]:
                s = real[c]
                edges.append((s["nodes"][i], s["nodes"][j], mine[c][i] ^ mine[c][j]))
                if all(kinds.get(s["pairs"][k]) == ["N", "N"] for k in (i, j) if s["free"][k]):
                    plain.append(edges[-1])
        some, folds = shuffles.compare(edges), [c for c in sets if c not in real]
        shown = sum(len(sets[c]["members"]) - 1 for c in folds)
        right = sum(a == b for c in folds if mine[c] for a, b in zip(mine[c], mine[c][1:]))
        missing = sum(m is None for m in mine.values())
        able = shown > 0 and right >= 0.65 * shown
        ready = ready and able and missing <= 0.1 * len(sets)
        both += edges
        result["readers"][reader] = {
            "folded_right": right / max(1, shown), "able": able, "missing_sets": missing, "known_passages": known,
            "answered": len(edges), "p": some.get("p"),
            "gain": some.get("gain", 0) * len(edges) / max(1, len(planned)),  # no answer counts as no gain
            "same_marked": sum(len(a.get("same") or []) for a in got[reader].values() if isinstance(a, dict)),
        }
    result["both"] = shuffles.compare(both)
    result["balanced over custom"] = balanced(shuffles, both).told(list(map(shuffles.seen, both)))
    result["neither opposites, ranked nor echoes"] = shuffles.compare(plain)
    result["memory"] = memory(note, got, sets, places, shuffles)
    result["leads"] = leads(real, places, shuffles, *picks.values())
    if result["memory"]["p"] <= 0.05:
        name = "void: others placed single pairs better than custom from the words around, so the texts are known"
    elif not ready or result["memory"]["missing"] > 0.1 * len(RECALLERS) * len(real):
        name = "no result: a sorter fell short on folded sets, or more than one answer in ten is missing"
    elif result["both"].get("p", 1) > 0.05 or min(r["gain"] for r in result["readers"].values()) <= 0:
        name = "no support"
    elif result["balanced over custom"]["p"] > 0.05:
        name = "passes as planned, but custom kept together may explain it"
    else:
        name = "passes"
    result["verdict"] = name
    st.write(out / "result.json", result)
    st.seal(out, "sorting", before, folded, key)
    print(json.dumps(result, ensure_ascii=False, indent=1))


def memory(note, got, sets, places, shuffles):
    """Do others place one pair better than its usual order, with every other pair blanked?"""
    rows, seen, missing, chance = [], 0, 0, []
    for reader in RECALLERS:
        for code, i in note["asked"].items():
            answer, node = str(got[reader].get(code, "")).strip()[:1], sets[code]["nodes"][i]
            if answer not in ("1", "2"):
                missing += 1
            elif 0 < shuffles.chance[node] < 1:
                guess = (int(answer) - 1) ^ note["shown"][f"{reader}/{code}"]  # the order the reader believes
                rows.append(shuffles.rows[node] if guess else shuffles.rows[node] ^ shuffles.full)
                seen += places[node].order == guess
                chance.append(shuffles.chance[node] if guess else 1 - shuffles.chance[node])
    p = upper(seen, tally(rows, shuffles.rounds)) if rows else 1.0
    return {"asked": len(rows), "missing": missing, "right": seen, "expected": math.fsum(chance), "p": p}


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
        "cuts": ("collection", "census", "prompts", "key"), "cuts-score": ("key", "answers", "out"),
        "sorting": ("collection", "census", "fold", "prompts", "key"),
        "sorting-score": ("collection", "census", "fold", "key", "answers", "out"),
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
