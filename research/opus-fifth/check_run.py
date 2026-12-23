"""Checks of loading, seals, replies, the reading packet and the whole run, on invented text and invented answers."""
import argparse
from collections import Counter
import contextlib
import csv
import io
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
import types

from check_base import DIGESTS, ONE, SAID, YANI, new, same, stops, study, test, true
import fifth_invented as I
import fifth_rehearsal as A
import fifth_replies as Y
import fifth_seal as Z
import fifth_stats as S
import fifth_texts as X
import packet
import study as counting


# Loading

@test
def loader():
    """The way through the project's loader, with invented stand-ins for its modules and its two tables."""
    inclusion, commentary = types.ModuleType("inclusion"), types.ModuleType("commentary")
    inclusion.GROUPS = {pin: {"main": pin} for pin in X.ASIDE}
    inclusion.GROUPS["BH00005"] = {"main": "BB00060"}
    held = [("BB00060", "BB00060", [(1, "درس")]), ("BH00005", "BB00060", [(1, "درس"), (2, "صدر")]),
            ("BH00007", "BH00007", [(1, "عدد")]), ("BB00003", "BB00003", []), ("BH00009", "BH00007", [(1, "سطر")])]
    inclusion.readings = lambda folder: iter(held)
    files = {"original-0.tar": [("AB00001.txt", "درس\n\nصدر"), ("BH00007.txt", "عدد")], "original-1.tar": [("AB00002.txt", "سطر"), ("AB00009.txt", "x")]}
    commentary.SNAPSHOT = {"sha256": dict.fromkeys(["metadata.tar"] + sorted(files))}
    commentary.ab_catalog = lambda folder: {"AB00001": {"Language": "Per "}, "AB00002": {}}
    commentary.contents = lambda folder, name: iter(files[name])
    commentary.paragraphs = lambda raw: raw.split("\n\n")
    research, modules, path = X.RESEARCH, {n: sys.modules.get(n) for n in ("inclusion", "commentary")}, list(sys.path)
    # The loader puts these folders on the path, two of them in front. The rehearsal imports study and packet after that.
    same("no module there has the name of one of these programs", [p.name for name in (
        "all-records", "partial-inventory", "blind", "order-clues") for p in sorted((research / name).glob("*.py")) if (X.HERE / p.name).exists()], [])
    with tempfile.TemporaryDirectory() as folder:
        table = Path(folder) / "partial-inventory"
        table.mkdir()
        (table / "snapshot.json").write_text('{"sha256": {"original-0.tar": "00"}}')
        (table / "coverage.csv").write_text("pin,catalogue_language\n" + "".join("{},{}\n".format(p, l) for p, l in (
            ("BB00060", "Ara"), ("BH00005", "mixed"), ("BH00007", "Per"), ("BB00003", "Ara"), ("BH00009", ""))))
        try:
            X.RESEARCH = Path(folder)
            sys.modules.update(inclusion=inclusion, commentary=commentary)
            source = X.Source(collection="somewhere")
            same("kind", (source.identity["kind"], source.identity["snapshot"]["sha256"], source.data),
                 ("collection", {"original-0.tar": "00"}, None))
            same("families set aside", source.aside(), {"BB00003", "BB00015", "BH00002", "BB00060", "BH00012"})
            same("counted", list(source.records("counted")), [("BH00007", "BH00007", "Per", [(1, "عدد")]), ("BH00009", "BH00007", "other", [(1, "سطر")])])
            same("aside", [r[0] for r in source.records("aside")], ["BB00060", "BH00005", "BB00003"])
            same("third", list(source.records("third")), [("AB00001", "AB00001", "Per", [(1, "درس"), (2, "صدر")]), ("AB00002", "AB00002", "other", [(1, "سطر")])])
            same("an empty record is kept", X.Texts(source.records("aside")).records, 3)
            files["original-1.tar"].append(("AB00001.txt", "درس"))
            stops("one record twice", "Two original files for AB00001", list, source.records("third"))
            data, aside = types.SimpleNamespace(texts=X.Texts(source.records("counted"))), X.Texts(source.records("aside"))
            stops("not the whole collection", "not the one in the plan", counting.check_totals, source, data, aside)
            expect = X.EXPECT
            try:
                X.EXPECT = {"records": 5, "BB": 2, "BH": 3, "words": 5, "works": 3, "third": 2}
                stops("a family that is not set aside", "not set aside: BB00015 BH00002 BH00012", counting.check_totals, source, data, aside)
                held += [(pin, pin, []) for pin in ("BB00015", "BH00002", "BH00012")]
                X.EXPECT.update(records=8, BB=3, BH=5, works=6)
                (table / "coverage.csv").write_text((table / "coverage.csv").read_text() + "BB00015,Ara\nBH00002,Ara\nBH00012,Ara\n")
                same("all five", counting.check_totals(source, data, X.Texts(source.records("aside")))["records set aside"], 6)
            finally:
                X.EXPECT = expect
        finally:
            X.RESEARCH, sys.path[:] = research, path
            for name, module in modules.items():
                sys.modules.pop(name)
                if module is not None:
                    sys.modules[name] = module
    stops("no texts named", "either --collection or --fixture", X.Source)
    stops("both named", "either --collection or --fixture", X.Source, "a", "b")
    with tempfile.TemporaryDirectory() as folder:
        real = Path(folder) / "x.json"
        real.write_text('{"records": [], "third": [], "aside": []}')
        stops("a fixture that does not say so", "invented", X.Source, None, real)
        shown = io.StringIO()
        with contextlib.redirect_stderr(shown):
            same("a command without texts", counting.main(["debug", "--run", str(Path(folder) / "run")]), 2)
        true("says why", "either --collection or --fixture" in shown.getvalue() and not (Path(folder) / "run").exists())


# Seals

def tiny(folder, name="tiny.json", seed="tiny"):
    draw = S.Draw(seed)
    return I.write(Path(folder) / name, [I.record("BH00001", I.page(50, {}, draw)), I.record("BB00003", I.page(50, {}, draw))],
                   ("BB00003",), [I.record("AB00001", I.page(50, {}, draw))])


@test
def seals():
    """No stage can be skipped, repeated or half written, nothing may change afterwards, and no failure is lost."""
    with tempfile.TemporaryDirectory() as folder:
        source = X.Source(fixture=tiny(folder))
        run = Z.Run(Path(folder) / "run", quiet=True)

        def do(name, content="1", texts=source, r=run):
            with r.stage(name, texts) as out:
                out.text("index/x.txt", content)
                if name == "freeze":
                    out.json("index/program.json", Z.program())

        stops("skipping", "'debug' has not been sealed", do, "freeze")
        stops("skipping far", "'debug' has not been sealed", do, "score")
        do("debug")
        stops("skipping freeze", "'freeze' has not been sealed", do, "census")
        do("debug", "2")
        true("debug may be repeated and the old one stays", (run.folder / "01-debug.old-1").is_dir())
        do("freeze")
        stops("debug after freeze", "already sealed", do, "debug")
        stops("freeze twice", "already sealed", do, "freeze")
        other = X.Source(fixture=tiny(folder, "other.json", "other"))
        stops("other texts", "not the texts", do, "census", "1", other)
        # What a broken stage had found is not shown, but kept
        shown = io.StringIO()
        loud = Z.Run(run.folder)
        with contextlib.redirect_stdout(shown):
            try:
                with loud.stage("census", source) as out:
                    out.text("index/half.txt", "half")
                    loud.say("the result is 7")
                    raise RuntimeError("broken off at {}/x".format(folder))
            except RuntimeError:
                pass
        kept = run.folder / "failed" / "census-3"
        true("no output of the stage", not run.path("census").exists() and not list(run.folder.glob(".part*")))
        same("nothing was shown", shown.getvalue(), "")
        same("the half and the words are kept", ((kept / "index" / "half.txt").read_text(), (kept / "not_shown.txt").read_text()),
             ("half", "the result is 7\n"))
        why = (run.folder / "failed" / "census-3.txt").read_text()
        true("a reason without folders of this computer: {}".format(why), "broken off at <path>" in why and folder not in why
             and "check_run.py line" in why)
        with contextlib.redirect_stdout(shown):
            with loud.stage("census", source) as out:
                out.text("index/x.txt", "1")
                loud.say("the result is 7")
                same("still nothing", shown.getvalue(), "")
        same("shown once it is sealed", shown.getvalue(), "the result is 7\n")
        real = Z.program
        try:
            Z.program = lambda: dict(real(), **{"opus-fifth/study.py": "changed"})
            stops("changed program", "opus-fifth/study.py", do, "places")
        finally:
            Z.program = real
        (run.folder / ".part-places").mkdir()
        stops("left over", "did not end", do, "places")
        (run.folder / ".part-places").rmdir()
        path = run.path("census") / "index" / "x.txt"
        path.write_text("2")
        stops("changed file", "was changed after it was sealed", do, "places")
        path.write_text("1")
        (run.path("census") / "index" / "new.txt").write_text("")
        stops("added file", "added or missing", do, "places")
        (run.path("census") / "index" / "new.txt").unlink()
        seal = run.path("freeze") / "seal.json"
        text = seal.read_text()
        seal.write_text(text.replace('"stage"', '"Stage"'))
        stops("changed seal", "does not follow the seal", do, "places")
        seal.write_text(text)
        log = run.folder / "log.txt"
        lines = log.read_text()
        true("failures are in the log", "census failed" in lines)
        log.write_text(lines.replace("census failed", "nothing here"))
        stops("a failure wiped from the log", "log.txt was changed", do, "places")
        log.write_text(lines)
        do("places")
        try:
            with run.stage("plant", source) as out:
                out.text("elsewhere/x.txt", "")
        except ValueError:
            pass
        true("only known folders", not run.path("plant").exists())
        # Five seals, and every failure but the one whose line this check took out again with the tampered log
        same("every step is in the log", len(log.read_text().splitlines()), len(list((run.folder / "failed").glob("*.txt"))) + 5 - 1)
        missing = Z.HERE
        try:
            Z.HERE = Path(folder)
            stops("no plan", "plan.md is missing", Z.program)
        finally:
            Z.HERE = missing


# Replies

FIELDS = (Y.Field("answer", choices=("yes", "no")), Y.Field("rate", low=0, high=4), Y.Field("why", text=True),
          Y.Field("parts", many=("1", "2"), length=2), Y.Field("words", text=True, filled=True), Y.Needs("answer", "yes", "why"))


@test
def replies():
    """Missing, doubled, unknown, empty and malformed answers stop the stage. An absent answer is written out."""
    good = {"id": "AA01", "answer": "yes", "rate": 4, "why": "x", "parts": ["1", "1"], "words": "w"}
    other = dict(good, id="AA02")

    def read(*items, text=None, name="s-1", extra=None, session="s-1"):
        with tempfile.TemporaryDirectory() as folder:
            raw = json.dumps({"session": session, "items": list(items)}) if text is None else text
            (Path(folder) / "r").mkdir()
            if name:
                (Path(folder) / "r" / (name + ".json")).write_text(raw, encoding="utf-8")
            if extra:
                (Path(folder) / "r" / extra).write_text("{}")
            (Path(folder) / "run").mkdir()
            return Y.collect(Z.Run(Path(folder) / "run"), "stage", Path(folder) / "r", {"s-1": {"AA01": FIELDS, "AA02": FIELDS}})

    found, rows, raw = read(other, good)
    same("a full reply", (found["s-1"]["AA01"]["rate"], sorted(raw), rows[0][3:]), (4, ["s-1.1.json"], (2, 2, 2, 0)))
    found, _, _ = read(good, {"id": "AA02", "answered": False})
    same("an absent answer", found["s-1"]["AA02"], None)
    without = {k: v for k, v in good.items() if k != "rate"}
    twice = '{"session": "s-1", "items": [{"id": "AA01", "id": "AA02"}]}'
    for what, words, items, named in (
            ("no file", "no reply file", (), {"name": None}), ("an item missing", "AA02 is missing", (good,), {}),
            ("an item twice", "answered twice", (good, good, other), {}),
            ("an unknown item instead of a known one", "no known id", (good, dict(good, id="ZZ99")), {}),
            ("an item without id", "no known id", (good, {"answer": "yes"}), {}),
            ("a field missing", "lacks 'rate'", (other, without), {}),
            ("not a choice", "must be one of", (other, dict(good, answer="Yes")), {}),
            ("too high", "whole number from 0 to 4", (other, dict(good, rate=5)), {}),
            ("a decimal", "whole number", (other, dict(good, rate=3.0)), {}),
            ("true is no number", "whole number", (other, dict(good, rate=True)), {}),
            ("a number as text", "whole number", (other, dict(good, rate="3")), {}),
            ("no text", "must be text", (other, dict(good, why=None)), {}),
            ("a blank text", "'words' may not be empty", (other, dict(good, words=" \n")), {}),
            ("yes without a reason", "'why' may not be empty if 'answer' is yes", (other, dict(good, why="")), {}),
            ("a list too short", "must be a list of 2", (other, dict(good, parts=["1"])), {}),
            ("a list with something else", "may only hold", (other, dict(good, parts=["1", "3"])), {}),
            ("an answer and no answer", "Only one of them can stand", (other, dict(good, answered=False)), {}),
            ("answered: no", "Only one of them can stand", (other, {"id": "AA01", "answered": "no"}), {}),
            ("cut off", "not readable as JSON", (), {"text": '{"session": "s-1", "items": [{"id": "AA01"'}),
            ("a field twice", "stands twice", (), {"text": twice}), ("empty", "not readable", (), {"text": ""}),
            ("a list alone", "must be an object", (), {"text": "[]"}),
            ("another session", "this session name", (good, other), {"session": "s-2"}),
            ("a file too many", "belong to no session", (good, other), {"extra": "s-9.json"}),
            ("a wrong file name", "no reply file", (good, other), {"name": "s1"})):
        stops(what, words, read, *items, **named)
    same("no without a reason is fine", read(other, dict(good, answer="no", why=""))[0]["s-1"]["AA01"]["answer"], "no")
    # An invented item beside all that was asked for does no harm. It is listed as a problem and not returned.
    found, rows, _ = read(good, other, dict(good, id="ZZ99"))
    same("an unknown item more", (sorted(found["s-1"]), rows[0][3:]), (["AA01", "AA02"], (2, 2, 2, 1)))
    try:
        read(good, good, dict(good, id="ZZ99"))
    except X.Stop as error:
        true("all problems are told at once", all(w in str(error) for w in ("twice", "ZZ99", "AA02 is missing")))
    with tempfile.TemporaryDirectory() as folder:
        run = Z.Run(folder)
        stops("no folder", "needs the readers' replies", Y.collect, run, "stage", None, {"s-1": {"AA01": FIELDS}})
        stops("no such folder", "no such folder", Y.collect, run, "stage", Path(folder) / "none", {"s-1": {"AA01": FIELDS}})
        same("nothing asked, nothing needed", Y.collect(run, "stage", None, {}), ({}, [], {}))


@test
def first_answers_stand():
    """A rejected reply is kept, its valid answers cannot be changed, and only the faulty ones may be given again."""
    good = {"id": "AA01", "answer": "no", "rate": 1, "why": "first", "parts": ["1", "1"], "words": "w"}
    ids = {"s-1": {"AA01": FIELDS, "AA02": FIELDS}}
    with tempfile.TemporaryDirectory() as folder:
        run, box = Z.Run(Path(folder) / "run", quiet=True), Path(folder) / "box"
        run.folder.mkdir()
        box.mkdir()

        def send(*items):
            (box / "s-1.json").write_text(json.dumps({"session": "s-1", "items": list(items)}))

        send(good, dict(good, id="AA02", rate=9))
        stops("one fault", "still open: AA02 (rate)", Y.collect, run, "places", box, ids)
        same("the raw reply is stored although it was refused", [n for n, _ in run.replies("places", "s-1")], [1])
        stops("the same reply again is no new attempt", "whole number", Y.collect, run, "places", box, ids)
        same("still one", len(run.replies("places", "s-1")), 1)
        # The second attempt would turn both answers round. Only the missing number is taken from it.
        send(dict(good, answer="yes", why="second"), dict(good, id="AA02", answer="yes", why="second", rate=2))
        found, rows, raw = Y.collect(run, "places", box, ids)
        same("first valid answers", [tuple(found["s-1"][i][k] for k in ("answer", "why", "rate")) for i in ("AA01", "AA02")],
             [("no", "first", 1), ("no", "first", 2)])
        same("table of attempts", [r[1:2] + r[3:] for r in rows], [(1, 2, 1, 2, 1), (2, 2, 2, 1, 0)])
        same("both are sealed", sorted(raw), ["s-1.1.json", "s-1.2.json"])
        send(dict(good, answer="yes"), dict(good, id="AA02", answer="yes"))
        same("a third reply changes nothing", Y.collect(run, "places", box, ids)[0], found)
        true("every attempt is in the log", (run.folder / "log.txt").read_text().count("reply s-1 attempt") == 3)
        # An item answered twice in one reply has no valid answer there.
        same("twice", Y.check(json.dumps({"session": "s", "items": [good, dict(good, answer="yes", why="x")]}).encode(), "s", {"AA01": FIELDS})[0], {})

        # What only makes sense together is asked again together: a "yes" without its reason, and the numbers of a comparison.
        def again(name, fields, *attempts):
            for item in attempts:
                (box / "s-1.json").write_text(json.dumps({"session": "s-1", "items": [dict(item, id="AA01")]}))
                try:
                    out = Y.collect(run, name, box, {"s-1": {"AA01": fields}})[0]["s-1"]["AA01"]
                except X.Stop:
                    out = "open"
            return out

        same("yes without a source", again("known", packet.SOURCE_FIELDS, {"known": "yes", "source": "", "words": ""},
                                           {"known": "no", "source": "", "words": ""}), {"known": "no", "source": "", "words": ""})
        same("numbers of two readers are not mixed", again("numbers", packet.COMPARE_FIELDS, {"A": 1, "B": 1, "C": 2, "D": 7, "assertion": "x"},
                                                           {"A": 3, "B": 3, "C": 1, "D": 1, "assertion": "y"}),
             {"A": 3, "B": 3, "C": 1, "D": 1, "assertion": "x"})
        same("a later non-answer closes an open item", again("closed", FIELDS, dict(good, rate=9), {"answered": False}), None)
        same("but not a finished one", again("finished", FIELDS, good, {"answered": False})["why"], "first")


@test
def prompts():
    for text in ("a control group", "from the Báb", "by Bahá’u’lláh", "genuine", "the KEY", "BH00012", "is it unknown?"):
        stops(text, "too much", Y.prompt, text, "")
    stops("a catalogue number in the body", "too much", Y.prompt, "Read this.", "BB00012")
    true("an absent answer may be explained", Y.prompt('Write "answered": false.', "متن").endswith("متن\n"))
    names = Y.codes(480, "test")
    same("codes differ and repeat themselves", (len(set(names)), names), (480, Y.codes(480, "test")))
    true("and say nothing", all(re.fullmatch("[B-DF-HJ-NP-TV-XZ]{2}[0-9]{2}", n) for n in names))
    true("words are asked for, not pieces", "at least four of the words" in packet.SOURCES_TEXT
         and "four of the pieces" not in packet.SOURCES_TEXT)


@test
def batching():
    """Eight displays in a session at most, never an item twice, all kinds mixed, every display once."""
    for n in (1, 2, 24, 25, 40):
        shown = [(k + str(i), k, d) for k in ("u", "g", "f") for i in range(n) for d in ("own", "own", "rival", "rival")]
        out = Y.sessions(shown)
        same("every display, n = {}".format(n), Counter((i, d) for x in out for i, _, d in x), Counter((i, d) for i, _, d in shown))
        true("size", max(map(len, out)) <= 8 and len(out) == 4 * -(-3 * n // 8))
        true("no item twice", all(len({i for i, _, _ in x}) == len(x) for x in out))
        for x in out:
            kinds = Counter(k for _, k, _ in x)
            true("kinds mixed: {}".format(kinds), len(kinds) == min(3, len(x)) and max(kinds.values()) - min(kinds.values()) <= 1
                 or n < 3)
    same("nothing to read", Y.sessions([]), [])


# The reading packet

def invented(*library):
    """A Source of invented texts. It reads its file at once, so the file need not stay."""
    with tempfile.TemporaryDirectory() as folder:
        return X.Source(fixture=I.write(Path(folder) / "texts.json", *library))


@test
def rival():
    """The rival is another order of the same pieces, with the neighbours that are best attested in other works."""
    w = new(4)
    draw = S.Draw("rival")
    records = [I.record("BH00001", I.page(90, {10: w[2], 14: w[0], 40: w[0], 45: w[1]}, draw)),
               I.record("BH00002", I.page(90, {10: w[2], 14: w[0], 60: w[0], 71: w[3]}, draw)),
               I.record("BH00003", I.page(90, {10: w[0], 20: w[1]}, draw)), I.record("BH00004", w),
               I.record("BH00005", I.page(8, {}, draw) + w[3:]), I.record("BH00006", w[1:2] + I.page(8, {}, draw))]
    s = study(*records)
    at = {x: i for i, x in enumerate(s.cuts)}
    spots = {at[x]: [i for i, c in enumerate(s.cut) if c == at[x]] for x in w}
    joins = packet.neighbours(s.t, spots, [[at[x]] for x in w], {3})     # work 3 is the item's own
    same("ten words apart count, eleven do not, nor does the next record", {k: n for k, n in joins.items() if n},
         {(2, 0): 2, (0, 1): 2})
    same("two attested neighbours", packet.rival_order(3, joins, "x"), (2, 0, 1))
    none = dict.fromkeys(joins, 0)
    for name in range(20):
        order = packet.rival_order(3, none, name)
        true("without any evidence it is still another order", sorted(order) == [0, 1, 2] and order != (0, 1, 2))
    same("two pieces", packet.rival_order(2, none, "x"), (1, 0))


@test
def false_beside_unknown():
    sequences = {i: {"pieces": [0] * n} for i, n in (("U1", 5), ("U2", 7), ("U3", 5), ("F1", 7), ("F2", 4), ("F3", 5), ("F4", 6))}
    same("same number of pieces, else the nearest, none twice",
         packet.twins(["U1", "U2", "U3"], ["F1", "F2", "F3", "F4"], sequences), ["F3", "F1", "F2"])
    same("too few", packet.twins(["U1", "U2"], ["F2"], sequences), ["F2"])


@test
def genuine():
    """Sentences of one work alone, cut to the same number and length. No work twice, none that gave a sequence."""
    source = invented(*I.library())
    data = counting.Texts(source)
    pool = packet.sentences(source, data)
    t = data.texts
    for (author, language), rows in pool.items():
        for _, r, first, last in rows:
            same("author and language", (t.author[r], t.language[r]), (author, language))
            true("inside the record", t.start[r] <= first and last < t.start[r + 1])
    r = data.at["BB05003"]
    same("a full stop and a paragraph end a sentence", sorted((a - t.start[r], b - t.start[r]) for _, x, a, b in pool["BB", "Ara"] if x == r),
         [(0, 69), (70, 89), (90, 149)])
    avoid = {t.work[r]}
    wanted = [("S{:04d}".format(k), "BB", "Ara", [1, 2, 1, 3]) for k in range(5)]
    for gaps in ([], [4] * 12):
        found = packet.genuine_items(data, pool, wanted, gaps, avoid)
        works = [t.work[r] for r, _ in found]
        true("another work each time", len(set(works)) == 5 and not avoid & set(works))
        for r, places in found:
            same("lengths", [b - a + 1 for a, b in places], [1, 2, 1, 3])
            true("distance", all(1 <= b[0] - a[1] - 1 <= (6 if gaps else 7) for a, b in zip(places, places[1:])))
            true("a telling word in each", all(any(data.study.telling["BB"][c] for c in data.study.cut[a:b + 1]) for a, b in places))
            true("one work alone has it", not any(data.runs.touched[places[0][0]:places[-1][1] + 1]))
    everyone = {t.work[r] for _, r, _, _ in pool["BB", "Ara"]}
    same("nothing left", packet.genuine_items(data, pool, [("S0001", "BB", "Ara", [1, 1])], [], everyone), [None])
    same("no such language", packet.genuine_items(data, pool, [("S0001", "BB", "none", [1, 1])], [], ()), [None])


@test
def wrong_pieces():
    """As long as the right piece, from the same passages, and with none of its words while there is a choice."""
    draw, w, own = S.Draw("wrong"), new(4), new(60, 8000)
    for rich in (True, False):                           # rare words in between, or nothing but the item's own word
        pages = [I.page(100, {}, draw) for _ in range(2)]
        for page in pages:
            for i in range(0, 100, 3):
                page[i] = own.pop() if rich and own else w[3]
            page[20], page[21], page[50] = w[0], w[1], w[2]
            if not rich:
                page[:] = [w[3] if i not in (20, 21, 50) else x for i, x in enumerate(page)]
        s = study(I.record("BH00001", pages[0]), I.record("BH00002", pages[1]), I.glossary(w + new(60, 8000)))
        data = types.SimpleNamespace(study=s, texts=s.t, pin=lambda r: s.t.pins[r], offset=lambda i: i - s.t.start[s.t.record(i)] + 1)
        at = {x: i for i, x in enumerate(s.cuts)}
        taken = [(20, 21), (50, 50), (120, 121), (150, 150)]
        found = packet.wrong_pieces(data, [(0, 99), (100, 199)], taken, [at[x] for x in w], (20, 21), "x")
        same("two words each", [b - a for a, b in found], [1, 1, 1])
        same("one from each passage", (found[0][1] < 100, found[1][0] >= 100), (True, True))
        spans = sorted(found + taken)
        true("nothing overlaps", all(a[1] < b[0] for a, b in zip(spans, spans[1:])))
        if rich:
            true("none of the item's words, but one of its own", all(
                not {at[x] for x in w} & set(s.cut[a:b + 1]) and any(s.telling["BH"][c] for c in s.cut[a:b + 1]) for a, b in found))


@test
def outside_texts():
    ids = {"S0001", "S0002"}
    with tempfile.TemporaryDirectory() as folder:
        def read(data):
            path = Path(folder) / "o.json"
            path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
            return packet.read_outside(path, ids)[0]
        good = {"searched": [{"name": "Qur’an"}], "found": [{"id": "S0002", "where": "2:255"}]}
        same("good", read(good), {"S0002": "2:255"})
        for what, words, data in (
                ("nothing searched", "'searched'", dict(good, searched=[])), ("no list", "'searched'", []),
                ("no JSON", "cannot be read", "{"), ("no found", "'found'", {"searched": ["x"]}),
                ("unknown id", "entry 1", dict(good, found=[{"id": "S0009", "where": "x"}])),
                ("an id that is a list", "entry 1", dict(good, found=[{"id": ["S0001"], "where": "x"}])),
                ("twice", "entry 2", dict(good, found=good["found"] * 2)),
                ("no place", "entry 1", dict(good, found=[{"id": "S0001", "where": " "}])),
                ("not an entry", "entry 1", dict(good, found=["S0001"]))):
            stops(what, words, read, data)
        stops("no file named", "needs the file", packet.read_outside, None, ids)
        stops("no such file", "cannot be read", packet.read_outside, Path(folder) / "none.json", ids)


@test
def further_reader():
    letters = {"A": "rival", "B": "own", "C": "rival", "D": "own"}
    for numbers_, wanted in (((2, 1, 3, 1), True), ((0, 1, 0, 1), True), ((2, 1, 2, 1), True), ((1, 1, 2, 1), False),
                             ((2, 1, 1, 1), False), ((2, 1, 3, 4), False), ((2, 0, 3, 0), False)):
        same(numbers_, packet.agrees(dict(zip("ABCD", numbers_)), letters), wanted)
    same("no answer", packet.agrees(None, letters), False)


def judged_rows(**read):
    """Items by kind: (number, how many read, how many more might have read)."""
    return [{"kind": k, "id": "{}{}".format(k[0], i), "reads": i < x, "might_read": i < x + m, "passes": k == "unknown" and i < x,
             **dict.fromkeys(packet.FLAGS, False)} for k, (n, x, m) in read.items() for i in range(n)]


@test
def counting_the_reading():
    a = packet.count(judged_rows(unknown=(24, 9, 0), genuine=(24, 12, 0), false=(24, 1, 0)))
    same("genuine and unknown read more often", (a["valid"], a["unknown against false"]["more"], a["enough"]), (True, True, True))
    a = packet.count(judged_rows(unknown=(23, 23, 0), genuine=(23, 1, 0), false=(23, 1, 0)))
    same("23 are not enough", (a["valid"], a["enough"]), (False, False))
    a = packet.count(judged_rows(unknown=(3, 1, 0)))
    same("nothing to compare with", (a["genuine against false"]["p"], a["valid"]), (None, False))
    same("nothing at all", packet.count([])["enough"], False)
    a = packet.count(judged_rows(unknown=(3, 3, 0), genuine=(3, 3, 0), false=(3, 0, 0)))
    same("exactly .05", (a["valid"], a["unknown against false"]["p"]), (True, ONE // 20))


@test
def table_of_the_plan():
    """Every line of the plan's table, and every case it leaves open."""
    full = {packet.ALL: packet.count(judged_rows(unknown=(30, 12, 0), genuine=(30, 20, 0), false=(30, 1, 0)))}

    def changed(**read):
        return {packet.ALL: packet.count(judged_rows(**{**dict(unknown=(30, 12, 0), genuine=(30, 20, 0), false=(30, 1, 0)), **read}))}

    ok = ("support", "support", "support")
    for tests_, readings, known, wanted in (
            (("against", "support", "support"), full, False, "against"), (("inconclusive", "support", "support"), full, False, "inconclusive"),
            (("support", "against", "against"), full, False, "against"), (("support", "support", "inconclusive"), full, False, "inconclusive"),
            (ok, full, False, "supported"), (("support", "against", "support"), full, False, "supported"),
            (("support", "inconclusive", "support"), changed(unknown=(30, 0, 0)), False, "ordinary"),
            (ok, changed(unknown=(0, 0, 0)), True, "ordinary"),              # every sequence was identified
            (ok, changed(unknown=(0, 0, 0)), False, "no verdict"),           # nothing left, but not because it was known
            (ok, changed(unknown=(23, 12, 0)), False, "no verdict"),
            (ok, changed(genuine=(30, 1, 0)), False, "inconclusive"),
            (ok, changed(unknown=(30, 0, 0), genuine=(30, 1, 0)), False, "inconclusive"),
            (ok, changed(unknown=(30, 3, 0)), False, "inconclusive"),
            (ok, {packet.ALL: dict(full[packet.ALL], passed=[])}, False, "inconclusive"),
            (ok, {**full, packet.STRICT: changed(unknown=(23, 12, 0))[packet.ALL]}, False, "inconclusive"),
            (ok, {**changed(unknown=(23, 12, 0)), packet.STRICT: full[packet.ALL]}, False, "no verdict")):
        same((tests_, known, wanted), packet.conclude(*tests_, readings, known)[0], wanted)
    for word in ("against", "inconclusive", "support"):
        said = " ".join(packet.conclude("support", word, "support", full)[1])
        true("test 2 is told", {"against": "does not read on", "inconclusive": "not decided", "support": "also read on"}[word] in said)


@test
def copies():
    """Other typed copies of a passage: found by half of its runs, and scored as they are typed."""
    draw, w = S.Draw("copies"), new(5)
    page = I.page(400, {60 + 40 * i: x for i, x in enumerate(w)}, draw)
    turned = list(page)
    turned[60], turned[180] = page[180], page[60]
    changed = list(page)
    changed[100] = "درد"
    half = page[50:160] + I.page(200, {}, draw)          # 104 of the 234 runs, less than half
    records = [I.record("BH00001", page), I.record("BH00002", I.page(30, {}, draw) + page, work="BH00001"),
               I.record("BH00003", turned), I.record("BH00004", changed), I.record("BH00005", half),
               I.record("BB00003", I.page(9, {}, draw) + page), I.glossary(w)]
    source = invented(records, ["BB00003"])
    data = counting.Texts(source)
    found = packet.typed_copies(source, data, {"S1a": (0, 50, [60, 100, 140, 180, 220])})
    same("copies", [(c["record"], c["part"], c["found"], c["in step"], c["places"]) for c in found],
         [("BH00002", "counted", 5, True, [91, 131, 171, 211, 251]), ("BH00003", "counted", 3, True, [None, 101, 141, None, 221]),
          ("BH00004", "counted", 4, True, [61, None, 141, 181, 221]), ("BB00003", "aside", 5, True, [70, 110, 150, 190, 230])])


# Everything from beginning to end

class Trial:
    """One run of all stages through the real commands, with invented answers. They stand for no reader."""

    def __init__(self, folder, fixture):
        self.folder, self.run = Path(folder), Z.Run(Path(folder) / "run", quiet=True)
        self.fixture = str(I.write(self.folder / "texts.json", *fixture))

    def go(self, program, stage, *more, code=0):
        shown = io.StringIO()
        with contextlib.redirect_stdout(shown), contextlib.redirect_stderr(shown):
            found = program.main([stage, "--run", str(self.run.folder), "--fixture", self.fixture] + [str(x) for x in more])
        true("{} ended with {}: {}".format(stage, found, shown.getvalue()[-600:]), found == code)
        return shown.getvalue()

    def reply(self, stage, make):
        return A.reply(self.run, stage, self.folder / ("replies-" + stage), make)

    def digests(self):
        """SHA-256 of every file but those that name the time or the fixture."""
        out = {}
        for path in sorted(self.run.folder.rglob("*")):
            if path.is_file() and path.name not in ("seal.json", "source.json", "inputs.json", "log.txt"):
                out[path.relative_to(self.run.folder).as_posix()] = Z.file_digest(path)
        return out


def full_trial(trial, spoil=True):
    """All sixteen stages. Returns the trial and what the invented answers were meant to bring about.

    Items in their own order are answered as good statements, false ones and rivals as nonsense. With `spoil`,
    three sequences are recognized or left unanswered and five unknown items go wrong, each in its own way.
    """
    run = trial.run
    for stage in ("debug", "freeze", "census"):
        trial.go(counting, stage)
    if spoil:
        refused = trial.go(counting, "places", code=2)
        true("no replies, no stage", "needs the readers' replies" in refused and not run.path("places").exists())
    trial.go(counting, "places", "--replies", trial.reply("census", A.place))
    for stage in ("plant", "lines", "score", "sets", "lookup", "third"):
        trial.go(counting, stage)
    trial.go(packet, "sources")
    sequences = {s["id"]: s for s in run.load("sets", "local/sequences.json")}
    unknown = sorted(i for i in {e["item"] for x in run.load("sources", "key/sources.json").values() for e in x.values()}
                     if sequences[i]["class"] == "in step")
    # The first is named by the session, the second gets no answer, the third stands in an outside text.
    named, silent, elsewhere = unknown[:3] if spoil else (None, None, None)
    replies_ = trial.reply("sources", lambda e: None if e["item"] == silent else dict(
        A.source(e), known="yes", source="a book", words="some words") if e["item"] == named else A.source(e))
    text, words = trial.folder / "verses.txt", sequences[elsewhere]["words"] if spoil else ["درس"]
    text.write_text("\n".join(["درس", " ".join(words[:2]), "صدر " + " ".join(words[2:])]), encoding="utf-8")
    trial.go(packet, "search", "--texts", text, "--to", trial.folder / "outside.json")
    if spoil:
        trial.go(packet, "search", "--texts", text, "--to", trial.folder / "outside.json", code=2)
        trial.go(packet, "items", "--replies", replies_, code=2)
    trial.go(packet, "items", "--replies", replies_, "--outside", trial.folder / "outside.json")
    rows = run.load("items", "local/items.json")
    kinds = {k: sorted(i for i, x in rows.items() if x["kind"] == k) for k in packet.KINDS}
    u = [i for i in kinds["unknown"] if not rows[i]["unanswered"]]
    if spoil:
        true("enough items to spoil: {}".format({k: len(v) for k, v in kinds.items()}), len(u) >= 7
             and len(kinds["genuine"]) >= 5 and len(kinds["false"]) >= 2)
    absent, weak, wrong, repeated, story = u[1:6] if spoil else [None] * 5
    turn = Counter()

    def read(e):
        item, display = e["item"], e["display"]
        good = A.read(e, rows[item]["kind"])
        if "right" in e:
            return dict(good, answer="A") if item == wrong and display == "without" else good
        turn[item, display] += 1
        if turn[item, display] == 1 and display == "own":
            if item == absent:
                return None
            if item == weak:
                return dict(good, thought=2)
        return dict(good, translation=good["translation"] + "\n{}".format(turn[item, display]))

    trial.go(packet, "compare", "--replies", trial.reply("items", read))
    trial.go(packet, "stories", "--replies", trial.reply("compare", lambda e: dict(
        A.compare(e), **{x: 1 for x in e["letters"] if e["item"] == repeated})))
    trial.go(packet, "evaluate", "--replies", trial.reply("stories", lambda e: dict(
        A.passage(e), stretches=["other"] * e["stretches"]) if e["item"] == story and e["display"] == "b" else A.passage(e)))
    trial.go(packet, "report")
    return trial, {"kinds": kinds, "unknown": unknown, "spoilt": (absent, weak, wrong, repeated, story)}


@test
def from_beginning_to_end():
    """All sixteen stages twice, the second time with the records in another order. Every file must be the same."""
    records, aside, third = I.library()
    draw = S.Draw("shuffled")
    with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
        trial, meant = full_trial(Trial(one, (records, aside, third)))
        other, _ = full_trial(Trial(two, (draw.shuffle(list(records)), aside, draw.shuffle(list(third)))))
        first, second = trial.digests(), other.digests()
        same("files", sorted(first), sorted(second))
        same("files that differ", [n for n in first if first[n] != second[n]], [])
        DIGESTS.update({"end/" + n: d for n, d in first.items()})
        run = trial.run

        def table(stage, name):
            with (run.path(stage) / name).open(encoding="utf-8", newline="") as f:
                return list(csv.DictReader(f))

        same("the rehearsal on the works set aside went through all stages",
             run.load("debug", "index/summary.json")["stages rehearsed"], list(Z.ORDER[1:]))
        # The census counts what the library was made of and tells nothing about any order.
        counts = run.load("census", "index/counts.json")
        same("totals", (counts["totals"]["records"], counts["totals"]["works"]), (len(records), len({r[1] for r in records})))
        told = " ".join(p.read_text(encoding="utf-8") for p in (run.path("census") / "index").iterdir())
        true("no order in the census", not re.search("in step|mirrored|habit", told))
        for sets in run.load("census", "held/sets.json").values():
            for kind in sets.values():
                true("words of a set are listed by spelling, without places", all(
                    s["words"] == sorted(s["words"]) and set(s) <= {"a", "b", "start_a", "start_b", "words", "works", "aside"}
                    for s in kind["sets"] + kind.get("before", [])))
        # Known sequences are found where the library hid them.
        looked = {r["record"] for r in table("lookup", "index/lookup.csv") if r["known"] == "yes"}
        true("found in a third work and among the works set aside: {}".format(looked), {"BH00090", "BB00003"} <= looked)
        # What became of the unknown ones. A question without an answer names no source.
        fate = {r["id"]: r["what became of it"] for r in table("items", "index/fate.csv")}
        same("fates", [fate[i] for i in meant["unknown"][:4]], ["named by the session", "read", "found outside", "read"])
        # The prompts give nothing away.
        codes = Counter()
        kinds_seen = 0
        for stage in Z.ORDER[1:]:
            for path in sorted((run.path(stage) / "prompts").glob("*.txt")):
                text = path.read_text(encoding="utf-8")
                body = text.replace(Y.NO_ANSWER, "")
                true("{} tells something".format(path.name), not re.search(
                    r"(?:BB|BH|AB)\d{5}|\b[SGI]\d{3,4}\b|\b(?:genuine|unknown|false|rival|own order|key|plain|stor(?:y|ies)-)\b", body))
                seen = re.findall(r"^([A-Z]{2}\d{2})$", text, re.M)
                codes.update((stage, path.name.split("-")[0], c) for c in seen if stage != "census")
                true("eight items at most", len(seen) <= 8 or stage in ("census", "sources"))
                same("no name of a session gives an answer away", path.name.startswith("stor"), False)
                kinds_seen += 1
        true("every code once", max(codes.values()) == 1 and kinds_seen > 10)
        same("sixty places and twenty plain ones", Counter(e["kind"] for e in run.load("census", "key/places.json")["places-1"].values()),
             {"explained": 60, "plain": 20})
        # Each display holds what the plan says.
        rows = run.load("items", "local/items.json")
        shown = {}
        for path in sorted((run.path("items") / "prompts").glob("*.txt")):
            parts = re.split(r"^([A-Z]{2}\d{2})$", path.read_text(encoding="utf-8"), flags=re.M)
            for code, text in zip(parts[1::2], parts[2::2]):
                shown[path.stem, code] = text.split("\n{")[0].strip()
        for name in ("read", "next"):
            for session, entries in run.load("items", "key/{}.json".format(name)).items():
                same("no item twice", len({e["item"] for e in entries.values()}), len(entries))
                for code, e in entries.items():
                    x, text = rows[e["item"]], shown[session, code]
                    own = packet.row_of(x["pieces"][:-1])
                    if name == "read":
                        rival_ = packet.row_of([x["pieces"][k] for k in x["rival"]])
                        same("own and rival order", text, own if e["display"] == "own" else rival_)
                        true("they differ", own != rival_ or len(set(x["pieces"][:-1])) < len(x["pieces"]) - 1)
                    else:
                        menu = dict(re.findall(r"^  ([ABC])\. (.*)$", text, re.M))
                        same("the row", text.split("\n")[0], own)
                        same("right piece", e["right"] if e["display"] == "without" else menu[e["right"]],
                             "none" if e["display"] == "without" else x["pieces"][-1])
                        true("not on offer", e["display"] == "with" or x["pieces"][-1] not in menu.values())
                        same("same length", {len(m.split()) for m in menu.values()}, {len(x["pieces"][-1].split())})
        gave = {w for s in run.load("sets", "local/sequences.json") for w in (s["a"], s["b"])}
        true("no genuine sentence from a work that gave a sequence", not gave & {
            r["record"] for r in table("items", "index/items.csv") if r["kind"] == "genuine"})
        # The answers have the meant effect.
        read = {r["item"]: r for r in table("evaluate", "index/readings.csv")}
        absent, weak, wrong, repeated, story = meant["spoilt"]
        same("no answer", (read[absent]["own order, first"] == "none given" or read[absent]["own order, second"] == "none given",
                           read[absent]["reads"], read[absent]["further reader"]), (True, "no", "not asked"))
        same("weak", (read[weak]["reads"], read[weak]["further reader"]), ("no", "not asked"))
        same("wrong piece", (read[wrong]["reads"], read[wrong]["goes on"], read[wrong]["passes"]), ("yes", "no", "no"))
        same("same assertion in the rival", (read[repeated]["further reader"], read[repeated]["reads"]), ("does not agree", "no"))
        same("a story", (read[story]["reads"], read[story]["goes on"], read[story]["passes"]), ("yes", "yes", "no"))
        good = [i for i in meant["kinds"]["unknown"] if i not in meant["spoilt"]]
        same("the others pass", {read[i]["passes"] for i in good}, {"yes"})
        same("only unknown items can pass", {r["kind"] for r in read.values() if r["passes"] == "yes"}, {"unknown"})
        same("the unanswered question is flagged", [r["id"] for r in read.values() if r["unanswered"]], [meant["unknown"][1]])
        result = run.load("evaluate", "index/result.json")
        same("denominators keep the absent", result["counts"][packet.ALL]["unknown"]["items"], len(meant["kinds"]["unknown"]))
        same("and are counted again without the flagged", result["counts"][packet.STRICT]["unknown"]["items"], len(meant["kinds"]["unknown"]) - 1)
        same("false ones", result["kinds"]["false"]["read"], 0)
        same("report", run.load("report", "index/result.json")["result"], "inconclusive")    # fewer than 150 works
        true("every passed sequence is named", all(i in (run.path("report") / "index" / "report.md").read_text(encoding="utf-8")
                                                   for i in result["passed"]))
        # A last stage with finds made afterwards, on a copy of the run. Any item may be found, passed or not.
        shutil.copytree(run.folder, Path(one) / "again")
        shutil.rmtree(Path(one) / "again" / "16-report")
        again = Trial(Path(one), (records, aside, third))
        again.run = Z.Run(Path(one) / "again", quiet=True)
        late = result["passed"] + [rows[meant["kinds"]["false"][0]]["id"], rows[weak]["id"]]
        (Path(one) / "later.json").write_text(json.dumps({"searched": ["x"], "found": [{"id": i, "where": "x 1"} for i in late]}))
        again.go(packet, "report", "--outside", Path(one) / "later.json")
        told = again.run.load("report", "index/result.json")
        same("found afterwards", (told["passed"], told["found outside afterwards"]), ([], sorted(late)))
        after = told["counts"][packet.ALL + packet.AFTER]
        same("counted again, both numbers and items", [after[k]["items"] for k in packet.KINDS], [
            len(meant["kinds"]["unknown"]) - len(result["passed"]) - 1, len(meant["kinds"]["genuine"]), len(meant["kinds"]["false"]) - 1])
        same("the first count stays", told["counts"][packet.ALL], result["counts"][packet.ALL])
        # Other texts than those of the run are refused, by stages and by the helper.
        strange = Trial(Path(two), (records[:-1], aside, third))
        strange.run = again.run
        for name in ("16-report", "15-evaluate", "14-stories"):
            shutil.rmtree(Path(one) / "again" / name)
        for stage, more in (("stories", ()), ("search", ("--texts", Path(one) / "later.json", "--to", Path(one) / "new.json"))):
            true("other texts", "not the texts that the run began with" in strange.go(packet, stage, *more, code=2))
        # Nothing with running text among the files for publication, and no folder of this computer in a failure
        allowed = {"ان", "آن", "ش", "شان"}               # words in the names of some counts
        for stage in Z.ORDER[1:]:
            for path in (run.path(stage) / "index").glob("*") if (run.path(stage) / "index").exists() else ():
                found = set(re.findall("[؀-ۿ]+", path.read_text(encoding="utf-8"))) - allowed
                true("{} holds text: {}".format(path.name, found), not found or path.name == "limits.json")
        for path in (run.folder / "failed").glob("*.txt"):
            true("a path in {}".format(path.name), one not in path.read_text(encoding="utf-8"))


@test
def test_two_rows():
    """A row of test 2 comes back from its file as it was, also if it ends with its record or too near to the end.

    The last case was found by the rehearsal at full size: 30 words after the quotation, so that word 61 would lie
    in the next record."""
    draw, sentence = S.Draw("near the end"), new(14, 6000)
    short = [I.record("BH00001", I.page(40, {}, draw) + [SAID] + sentence + I.page(30, {}, draw)),
             I.record("BH00002", I.page(60, {}, draw) + sentence + I.page(60, {}, draw))]
    seen = Counter()
    for library in (I.library(), (short, ())):
        data = counting.Texts(invented(*library))
        reading = counting.T.ReadingOn(data.study, data.runs)
        for row in reading.rows(data.quotes):
            packed = json.loads(json.dumps(counting.packed_line(data, row)))
            same("there and back", counting.unpacked_line(data, packed), row)
            last = data.texts.start[row["record"] + 1] - 1
            seen["ends with the record"] += row["to"] is not None and row["to"] == last
            if row["from"] is not None and row["from"] > last:
                seen["beyond the end"] += 1
                same("numbered in its own record", packed["from"], packed["end"] + 61)
    true("both cases were met: {}".format(dict(seen)), min(seen["ends with the record"], seen["beyond the end"]) > 0)


@test
def empty_groups():
    """A library without any shared sentence. All stages must still run and end without a verdict."""
    draw = S.Draw("empty")
    records = [I.record("{}{:05d}".format("BB" if k % 2 else "BH", 100 + k), I.page(700, {300: YANI} if k < 4 else {}, draw))
               for k in range(8)] + [I.record("BB00003", I.page(300, {}, draw))]
    with tempfile.TemporaryDirectory() as folder:
        trial = Trial(folder, (records, ("BB00003",), [I.record("AB00001", I.page(300, {}, draw))]))
        for stage in ("debug", "freeze", "census"):
            trial.go(counting, stage)
        trial.go(counting, "places", "--replies", trial.reply("census", lambda e: None))
        same("no reader answered", trial.run.load("places", "index/result.json")["accepted"], {"places-1": "0 of 4", "places-2": "0 of 4"})
        for stage in ("plant", "lines", "score", "sets", "lookup", "third"):
            trial.go(counting, stage)
        trial.go(packet, "sources")
        (Path(folder) / "outside.json").write_text('{"searched": ["none"], "found": []}')
        trial.go(packet, "items", "--outside", Path(folder) / "outside.json")
        for stage in ("compare", "stories", "evaluate", "report"):
            trial.go(packet, stage)
        same("no verdict on anything", [trial.run.load("report", "index/result.json")[x] for x in ("result", "test 1", "test 2")],
             ["inconclusive"] * 3)


@test
def yes_to_everything():
    """The check of places cannot be passed by a reader who accepts every place."""
    with tempfile.TemporaryDirectory() as folder:
        trial = Trial(folder, I.library())
        for stage in ("debug", "freeze", "census"):
            trial.go(counting, stage)
        shutil.copytree(trial.run.folder, Path(folder) / "copy")
        for n, (make, wanted) in enumerate((
                (lambda e: dict(A.place(e), answer="yes"), False),
                (lambda e: dict(A.place(e), answer="yes" if e["kind"] == "explained" or e["first"] % 2 else "no"), True))):
            if n:
                trial.run = Z.Run(Path(folder) / "copy", quiet=True)
            answers = A.reply(trial.run, "census", Path(folder) / "answers-{}".format(n), make)
            trial.go(counting, "places", "--replies", answers)
            result = trial.run.load("places", "index/result.json")
            same("sixty yes, plain places {}".format(result["plain places accepted"]), (result["enough accepted"], result["passed"]), (True, wanted))


@test
def other_books():
    """Test 1 on plain-text files. It needs a run whose tests are scored, and leaves its result there."""
    words, draw = new(6), S.Draw("books")
    with tempfile.TemporaryDirectory() as folder:
        files = []
        for k in range(12):
            page = I.page(3000, {**{80 + 3 * i: w for i, w in enumerate(words[:4])}, 100: YANI,
                                 **{120 + 70 * i: w for i, w in enumerate(words[:4])}, 900: words[k % 4], 2000: words[4]}, draw)
            files.append(Path(folder) / "part-{:02d}.txt".format(k))
            files[-1].write_text("\n".join(" ".join(page[i:i + 100]) for i in range(0, 3000, 100)), encoding="utf-8")
        run = Z.Run(Path(folder) / "run", quiet=True)
        shown = io.StringIO()

        def book():
            with contextlib.redirect_stdout(shown), contextlib.redirect_stderr(shown):
                return counting.main(["book", "--run", str(run.folder), "--texts"] + [str(f) for f in files])

        run.folder.mkdir()
        same("not before the tests are scored", book(), 2)
        source = X.Source(fixture=tiny(folder))
        for stage in Z.ORDER[:Z.ORDER.index("score") + 1]:
            with run.stage(stage, source) as out:
                out.json("index/program.json", Z.program()) if stage == "freeze" else out.text("index/x.txt", "")
        same("ends well", book(), 0)
        result = json.loads((run.folder / "books" / "1.json").read_text(encoding="utf-8"))
        same("words and files", (result["words"], len(result["files"])), (36000, 12))
        same("twelve explained places", result["places"]["OT Ara explained taken"], 12)
        true("it is in the log", "book 1 scored" in (run.folder / "log.txt").read_text())


# Longer runs, not part of the checks above

def large():
    """Three libraries of 480 works, large enough for every gate of the plan.

    1. All effects are there. Everything passes.
    2. Every order is left to chance, and explained texts hold one word of each line. Test 1 says against. Test 2 has
       nothing to find, but its planted check fails in the second way: a quarter of the next-line words already stand
       there, so a chance of ten in 100 for the others brings 7.5, found in 77 of 100 trials. It stays undecided.
    3. The artificial run that prompted the review of the planted check. Explained texts hold three of four next-line
       words, so the votes scatter so much after the kinds are dealt out again that ten words in 100 are lost among
       them. The planted check fails in both ways and test 2 stays undecided, however small its p.
    """
    for name, named, wanted, ways in (
            ("all effects", {}, ("supported", "support", "support", "support"), (True, True)),
            ("no effect", {"ordered": False}, ("against", "against", "inconclusive", None), (True, False)),
            ("reading on too strongly", {"carried": 3}, (None, "support", "inconclusive", "support"), (False, False))):
        start = time.time()
        with tempfile.TemporaryDirectory() as folder:
            run = full_trial(Trial(folder, I.library(480, 120, **named)), spoil=not named)[0].run
            result, planted = run.load("report", "index/result.json"), run.load("plant", "index/result.json")
            score = run.load("score", "index/result.json")["test 2"]
            told = (run.path("report") / "index" / "report.md").read_text(encoding="utf-8").splitlines()
            log = (run.folder / "log.txt").read_text(encoding="utf-8").splitlines()
        print("==== {} ====".format(name))
        print("\n".join(x for x in told if re.match(r"\*\*|\| (Test|Planted|The same|Places|Sets|BB|BH|All items|Without)", x)))
        for way in ("added", "tried"):
            print("planted, {}: {}".format(way, counting.shown_result(planted["test 2"][way])["of every line word"]["10"]),
                  counting.shown_result(planted["test 2"][way])["mean result"]["10"])
        print(log[-1])
        same("planted checks at the real limits", {k: x["passed"] for k, x in planted.items()},
             {"test 1": True, "test 2": all(ways), "test 3": True})
        same("the two ways of test 2", tuple(planted["test 2"][way]["passed"] for way in ("added", "tried")), ways)
        for key, x in zip(("result", "test 1", "test 2", "test 3"), wanted):
            if x:
                same(key, result[key], x)
        if not named:
            same("forty unknown items, five spoilt, one without an answer about its source", (
                len(result["counts"][packet.ALL]["passed"]), len(result["counts"][packet.STRICT]["passed"])), (35, 34))
        if not all(ways):
            same("why test 2 is undecided", score["because"], "the planted check failed")
        if "carried" in named:
            same("although its p is as small as it can be", score["hits"], 1)
        print("ok     {} ({:.0f} s)\n".format(name, time.time() - start), flush=True)


def show(items=1):
    """What readers and the coordinator would see: the first item of one prompt of each kind, and the results."""
    with tempfile.TemporaryDirectory() as folder:
        run = full_trial(Trial(folder, I.library()))[0].run
        for stage, name in (("census", "places-1"), ("sources", "sources-01"), ("items", "read-01"), ("items", "next-01"),
                            ("compare", "compare-01"), ("stories", "passages-01")):
            parts = re.split(r"^([A-Z]{2}\d{2})$", (run.path(stage) / "prompts" / (name + ".txt")).read_text(encoding="utf-8"), flags=re.M)
            print("==== {} ====\n{}\n[...]\n{}".format(name, "".join(parts[:1 + 2 * items]).rstrip(), "{" + parts[-1].split("\n{", 1)[-1]))
        for stage, name in (("census", "counts.json"), ("items", "result.json"), ("compare", "replies.csv"), ("report", "report.md")):
            print("==== {}, {} ====\n{}".format(stage, name, (run.path(stage) / "index" / name).read_text(encoding="utf-8")))
        print("==== log ====\n{}".format((run.folder / "log.txt").read_text(encoding="utf-8")))


class FullSize:
    """Stands in for the archives: as many records and words of all three authors, all of them invented."""
    data, identity = {}, {"kind": "invented text of the full size"}

    def records(self, part):
        if part == "third":
            return I.full_size(6, (("AB", 10908, 2104844),))
        return (r for r in I.full_size() if (r[0] in X.ASIDE) == (part == "aside"))


class Rehearsal(Trial):
    """All stages at the full size. They are called directly, since no fixture file is that large."""

    def __init__(self, folder):
        self.folder, self.run, self.begin = Path(folder), Z.Run(Path(folder) / "run", quiet=True), time.time()

    def go(self, program, stage, *more, code=0):
        given = dict(zip(more[::2], more[1::2]))
        getattr(program, stage)(self.run, FullSize(), argparse.Namespace(
            replies=given.get("--replies"), outside=given.get("--outside"), texts=[given.get("--texts")], to=given.get("--to")))
        log = (self.run.folder / "log.txt").read_text(encoding="utf-8").splitlines()[-1]
        print("{:5.0f} s in all | {} |{}".format(time.time() - self.begin, stage, log.split("|", 2)[-1]), flush=True)


def timing():
    """Time and highest memory of every stage on invented text of the full size, all in one process."""
    with tempfile.TemporaryDirectory() as folder:
        trial, meant = full_trial(Rehearsal(folder), spoil=False)
        counts = trial.run.load("census", "index/counts.json")
        size = sum(p.stat().st_size for p in trial.run.folder.glob("*/index/*")) / 1e6
        print("totals {}\nsize of the work {}\nsets {}\nitems {}\nindex files {:.1f} MB".format(
            counts["totals"], counts["size of the work"], counts["sets"], {k: len(v) for k, v in meant["kinds"].items()}, size))
