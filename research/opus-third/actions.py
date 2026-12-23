"""Finite dictionary and forward test for actions-plan.md. Run with no args for tests."""
from collections import Counter, defaultdict, namedtuple
from itertools import permutations
import json
from pathlib import Path
import sys

import study as s
import span

sys.path.insert(0, str(Path(__file__).resolve().parent.parent/"all-records"))
import inclusion

# (record, paragraphs) defining the previously seen passages for the 8-word check.
# The paragraph boundaries are those of the pinned transcription.
SOURCE = {"BB00078": {4, 5, 6, 7}, "BH00004": {411}, "BH00033": {73}, "BH00074": {15}}
EXCLUDE = {inclusion.GROUPS[pin]["main"] for pin in (*SOURCE, "BH00217")}
LETTERS = "ABCDE"
CONTROLS = [LETTERS[i:]+LETTERS[:i] for i in range(5)] + [LETTERS[::-1]]
ORDERS = tuple(map("".join, permutations(LETTERS)))
SUFFIX = "ني ك ه ها نا كم هم".split()
TEMPLATES = {
    "past": "خلق رزق امات احيا بعث",
    "attribute": "خالق رازق مميت محيي مبعث",
    "second": "خلقت رزقت امت احييت بعثت",
}
Token = namedtuple("Token", "par word text norm")
Hit = namedtuple("Hit", "slot i last kind repeats")


def lexicon():
    words = defaultdict(list)
    for name, roots in TEMPLATES.items():
        for suf in SUFFIX:
            ending = "ي" if name == "attribute" and suf == "ني" else suf
            for slot, root in zip(LETTERS, roots.split()):
                words[root+ending].append((name, ending, slot, "plain"))
            if name == "past":
                words["ابعث"+ending].append((name, ending, "E", "alif"))
            if name == "attribute":
                words["باعث"+ending].append((name, ending, "E", "alternative"))
                if ending == "ي":
                    words["محيي"].append((name, ending, "D", "contraction"))
    return dict(words)


VOCAB = lexicon()


def pieces(paragraphs):
    """1-based paragraph and surface-word positions. Collapse detached wa/fa only."""
    seg, prefix = [], []
    for n, para in paragraphs:
        pos = 0
        for j, part in enumerate(s.OMISSION.split(para)):
            if j:
                if seg or prefix:
                    yield seg + prefix
                seg, prefix = [], []
            for chunk in part.split():
                for form in span.cached(chunk):
                    pos += 1
                    if form.normal == s.END:
                        if seg or prefix:
                            yield seg + prefix
                        seg, prefix = [], []
                        continue
                    t = Token(n, pos, form.written, form.normal)
                    if prefix:
                        a = prefix[0]
                        t = Token(a.par, a.word, a.text+" "+t.text, a.norm+t.norm)
                        prefix.clear()
                    if form.normal in ("و", "ف"):
                        prefix.append(t)
                        continue
                    seg.append(t)
    if seg or prefix:
        yield seg + prefix


def chains(seg, alternative=False):
    """Each stream uses one template and one suffix. No extra clitic stripping."""
    streams = defaultdict(list)
    for i, token in enumerate(seg):
        word = token.norm
        bare = word[1:] if word[0] in "وف" else word
        for name, suffix, letter, kind in VOCAB.get(bare, ()):
            if not alternative and kind == "alternative":
                continue
            if alternative and name != "attribute":
                continue
            stream = streams[name, suffix]
            if stream and stream[-1].slot == letter and i-stream[-1].last <= 4:
                old = stream.pop()
                stream.append(Hit(letter, old.i, i, old.kind, old.repeats+[(i, kind)]))
            else:
                stream.append(Hit(letter, i, i, kind, []))
    return streams


def runs(stream):
    """Split when nearest consecutive edges of adjacent predicates are >12 words apart."""
    a = 0
    for j in range(1, len(stream)):
        if stream[j].i-stream[j-1].last > 12:
            yield stream[a:j]
            a = j
    if stream:
        yield stream[a:]


def phrase(seg):
    return "".join(x.slot for x in seg)


def windows(seq, size):
    return (seq[i:i+size] for i in range(len(seq)-size+1))


def references(records):
    src = defaultdict(set)
    for pin, _, pars in records:
        if pin in SOURCE:
            for seg in pieces((n, p) for n, p in pars if n in SOURCE[pin]):
                for group in windows(seg, 8):
                    src[tuple(t.norm for t in group)].add(pin)
    assert set().union(*src.values()) == set(SOURCE)
    return src


def display(seg, hit):
    def form(i, kind):
        t = seg[i]
        return [i+1, t.par, t.word, t.text, t.norm, kind]
    return [hit.slot, form(hit.i, hit.kind), [form(i, k) for i, k in hit.repeats]]


def row(seg, run, sources):
    a, b = run[0].i, run[-1].last
    # Use only an 8-word match touching a predicate, not a free phrase from elsewhere.
    shared = set()
    for h in run:
        for at in [h.i]+[i for i, k in h.repeats]:
            for j in range(max(0, at-7), min(at+1, len(seg)-7)):
                shared.update(sources.get(tuple(t.norm for t in seg[j:j+8]), ()))
    return dict(order=phrase(run), start=a+1, end=b+1, shared8=sorted(shared),
                terms=[display(seg, x) for x in run],
                interval=" ".join(t.text for t in seg[a:b+1]),
                following=" ".join(t.text for t in seg[b+1:b+13]))


def events(seg, stream, sources):
    orders = []
    starts = []
    for run in runs(stream):
        for unit in windows(run, 5):
            if len(set(phrase(unit))) == 5:
                orders.append(row(seg, unit, sources))
        for i in range(len(run)-2):
            if phrase(run[i:i+3]) == "ABC":
                starts.append(row(seg, run[i:i+5], sources))
    return starts, orders


def paired(seg, stream, spans):
    # All ordered D-E and E-D comparisons within the 12-word radius,
    # omitting either endpoint inside a tested interval of this segment.
    for j, a in enumerate(stream):
        if a.slot not in "DE":
            continue
        for b in stream[j+1:]:
            if b.i-a.last > 12:
                break
            if {a.slot, b.slot} != {"D", "E"}:
                continue
            if not any(x <= a.last <= y or x <= b.i <= y or a.last < x <= y < b.i
                       for x, y in spans):
                yield {"order": a.slot+b.slot, "terms": [display(seg, a), display(seg, b)]}

def scan(panel, records, sources):
    out = dict(anchors=[], rotations=[], orders=[], outside=[], counts=Counter(), verses={})
    for pin, family, pars in records:
        source = pin[:2] if panel == "PI" else panel
        out["counts"][source] += 1
        if pin == "Q030":
            out["verses"][pin] = dict(pars)[40]
        for part, seg in enumerate(pieces(pars), 1):
            if not any(t.norm in VOCAB or t.norm[0] in "وف" and t.norm[1:] in VOCAB for t in seg):
                continue
            spans = []
            subset = []
            for other in (False, True):
                for (mode, suffix), stream in chains(seg, other).items():
                    meta = {"panel": source, "pin": pin, "family": family, "segment": part,
                            "excluded": source in ("BB", "BH") and family in EXCLUDE,
                            "template": mode, "suffix": suffix, "allow_baith": other}
                    abc, five = events(seg, stream, sources)
                    out["anchors"].extend({**meta, **r} for r in abc)
                    out["orders"].extend({**meta, **r} for r in five)
                    for run in runs(stream):
                        for i in range(len(run)-2):
                            if phrase(run[i:i+3]) in {o[:3] for o in CONTROLS[1:]}:
                                out["rotations"].append({**meta, **row(seg, run[i:i+5], sources)})
                    spans.extend((r["start"]-1, r["end"]-1) for r in abc)
                    subset.append((meta, stream))
            for meta, stream in subset:
                out["outside"].extend({**meta, **r} for r in paired(seg, stream, spans))
    return out


def primary(rows):
    by_family = {}
    for r in sorted(rows, key=lambda r:(r["pin"], r["segment"], r["start"], r["template"], r["suffix"])):
        if r["excluded"] or r["allow_baith"]:
            continue
        key = ("PI" if r["panel"] in ("BB", "BH") else r["panel"], r["family"])
        if key not in by_family:
            by_family[key] = r
    return list(by_family.values())


def report(bundle):
    pri = primary(bundle["anchors"])
    counts = {}
    for panel in sorted(bundle["counts"]):
        def for_panel(rows, alt=False):
            return (x for x in rows if x["panel"] == panel and x["allow_baith"] == alt)
        def by_order(rows, alt=False):
            return Counter(r["order"] for r in for_panel(rows, alt))
        five = by_order(bundle["orders"])
        counts[panel] = {
            "records": bundle["counts"][panel], "all_ABC": by_order(bundle["anchors"]),
            "attribute_including_baith": by_order(bundle["anchors"], True),
            "other_starts": by_order(bundle["rotations"]),
            "all_orders": {order: five[order] for order in ORDERS},
            "attribute_orders_including_baith": by_order(bundle["orders"], True),
            "unrelated_by_family": by_order(pri),
            "family_without_shared8": by_order([x for x in pri if not x["shared8"]]),
            "outside": by_order(bundle["outside"]),
            "outside_attributes_including_baith": by_order(bundle["outside"], True),
        }
    return counts


def analyze(folder, quran, prayers, dest):
    refs = references(inclusion.readings(folder))
    found = scan("PI", inclusion.readings(folder), refs)
    assert found["counts"] == {"BB":s.BAB, "BH":s.BAHA}
    outside = {"Abdu'l-Baha":"AB", "Qur'an":"Quran"}
    for name, reader in s.outside_texts(folder, quran):
        if name in outside:
            more = scan(outside[name], zip(reader.pins, reader.labels, reader.texts), refs)
            for k in found:
                if isinstance(found[k], dict):
                    found[k].update(more[k])
                else:
                    found[k].extend(more[k])
    more = scan("prayers", span.tables(prayers), refs)
    for k in found:
        if isinstance(found[k], dict):
            found[k].update(more[k])
        else:
            found[k].extend(more[k])
    assert found["counts"]["AB"] == 10908 and found["counts"]["Quran"] == 114
    assert found["counts"]["prayers"] == 10
    print(found["counts"])
    dest.mkdir(exist_ok=False)
    counts = report(found)
    for k in ("anchors", "rotations", "orders", "outside"):
        found[k].sort(key=lambda r:(r["panel"], r["pin"], r["segment"],
                                    r["terms"][0][1][0], r["allow_baith"], r["template"], r["suffix"]))
        s.save_json(dest/(k+".json"), found[k])
    s.save_json(dest/"vocabulary.json", VOCAB)
    s.save_json(dest/"first.json", primary(found["anchors"]))
    s.save_json(dest/"verse.json", found["verses"])
    s.save_json(dest/"counts.json", counts)
    for k,v in counts.items():
        print(k, dict(v["all_ABC"]), dict(v["unrelated_by_family"]),
              dict(v["family_without_shared8"]), dict(v["outside"]))
    opened = all(counts[k]["family_without_shared8"]["ABCDE"] >= 2 for k in ("BB", "BH"))
    print("Two additional families in each author with no shared eight words:", opened)


def check():
    def small(string, alt=False):
        start = []
        observed = []
        for tokens in pieces([(1,string)]):
            for seq in chains(tokens, alt).values():
                abc, five = events(tokens, seq, {})
                start.extend(x["order"] for x in abc)
                observed.extend(x["order"] for x in five)
        return start, observed
    one = ["ABCDE"]
    assert small("خَلقَك و رزقك وأمَاتَك ثم أحياك وابعثك") == (one, one)
    assert small("خالقِي ورازقي ثم مميتي محيي مبعثي") == (one, one)
    assert small("خالقي رازقي مميتي محييي باعثي") == (["ABCD"], [])
    assert small("خالقي رازقي مميتي محييي باعثي", True) == (one, one)
    assert small("خلقتني فرزقتني وامتني ثم احييتني بعثتني") == (one, one)
    assert small("خلقك ثم رزقك أماتكم أحياك أبْعثك") == ([], [])
    assert small("خلقك رزقك أماتك ابعثك أحياك") == (["ABCED"], ["ABCED"])
    assert small("خلقك و رزقك وامَاتك ثم احييتك ثم بعثك") == (["ABCE"], [])
    assert small("خلقك رزقك ... أماتك") == ([], [])
    assert small("خلقك رزقك انتهى أماتك") == ([], [])
    assert small("خلقك"+" ثم"*11+" رزقك أماتك") == (["ABC"], [])
    assert small("خلقك"+" ثم"*12+" رزقك أماتك") == ([], [])
    assert small("خلقك رزقك رزقك أماتك ثم أحياك و بعثك") == (one, one)
    assert small("خلقك رزقك و ثم ثم ثم ثم رزقك أماتك") == ([], [])
    assert small("خلقك ورزقك أماتك و و أحياك بعثك") == (["ABCE"], [])
    assert small("أماتك و أحياك و بعثك و خلقك و رزقك") == ([], ["CDEAB"])
    assert not small("خلقتني رزقتني امتني احييتني ابعثتني")[1]
    for order in ORDERS:
        seq = " ".join(TEMPLATES["past"].split()[LETTERS.index(k)]+"ها" for k in order)
        assert small(seq)[1] == [order]
    print("Examples and 120 permutations passed")


if __name__ == "__main__":
    check()
    if len(sys.argv) > 1:
        analyze(*map(Path,sys.argv[1:]))
