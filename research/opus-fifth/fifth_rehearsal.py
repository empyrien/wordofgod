"""A rehearsal of all stages with made-up answers in place of the readers'.

`study.py debug` rehearses on the five families that count in no test, so that every program meets typed text before
the freeze. The checks rehearse on invented text. The answers are written from the keys. They stand for no reader
and show nothing but that the programs run.
"""
import argparse
import json
from pathlib import Path

import fifth_seal as Z


def reply(run, stage, folder, make):
    """Answer every item of a stage's keys. make(what the key says) gives the fields, or None for no answer."""
    folder = Path(folder)
    folder.mkdir(parents=True)
    for path in sorted((run.path(stage) / "key").glob("*.json")):
        for session, entries in json.loads(path.read_text(encoding="utf-8")).items():
            rows = []
            for code, entry in entries.items():
                found = make(entry)
                rows.append({"id": code, "answered": False} if found is None else dict(found, id=code))
            (folder / (session + ".json")).write_text(
                json.dumps({"session": session, "items": rows}, ensure_ascii=False), encoding="utf-8")
    return folder


def place(entry):
    return {"answer": "yes" if entry["kind"] == "explained" else "no", "reason": "made up"}


def source(entry):
    return {"known": "no", "source": "", "words": ""}


def reading(whole, thought, text):
    return {"translation": text, "joins": "", "loose": "", "whole": whole, "familiar": "no", "familiar_from": "",
            "thought": thought}


def read(entry, kind):
    """A row in its own order is a good statement. False ones and rivals are nonsense. The last piece is always found."""
    if "right" in entry:
        return {"answer": entry["right"], "reason": "made up"}
    if entry["display"] == "rival" or kind == "false":
        return reading("nothing", 1, "made up, no sense")
    return reading("statement", 4, "made up, a statement")


def compare(entry):
    return dict({x: 1 if kind == "own" else 2 for x, kind in entry["letters"].items()}, assertion="made up")


def passage(entry):
    return {"stretches": ["explains"] * entry["stretches"], "reason": "made up"}


class Five:
    """The five families as a small collection of their own. The family with fewest words is set aside from it, and
    its records also stand in for those of the third author."""

    def __init__(self, texts):
        self.data, self.identity = {}, {"kind": "rehearsal", "of": texts.identity}
        self.rows = [list(r) for r in texts.records("aside")]
        words = {}
        for _, work, _, paragraphs in self.rows:
            words[work] = words.get(work, 0) + sum(len(text) for _, text in paragraphs)
        if len(words) < 2:                               # one family alone: its records count as works
            for r in self.rows:
                r[1] = r[0]
            words = {r[0]: sum(len(text) for _, text in r[3]) for r in self.rows}
        self.small = min(sorted(words), key=lambda w: words[w]) if len(words) > 1 else None

    def records(self, part):
        for pin, work, language, paragraphs in self.rows:
            if part == "third":
                if work == self.small:
                    yield "AB" + pin[2:], "AB" + pin[2:], language, paragraphs
            elif (work == self.small) == (part == "aside"):
                yield pin, work, language, paragraphs


def rehearse(texts, folder):
    """Run all stages after debug on the five families. Returns the names of the stages."""
    import packet
    import study
    run, small = Z.Run(Path(folder) / "run", quiet=True), Five(texts)

    def go(program, stage, **named):
        args = dict(replies=None, outside=None, texts=None, to=None, language="Ara")
        args.update(named)
        getattr(program, stage)(run, small, argparse.Namespace(**args))
        done.append(stage)

    done = []
    with run.stage("debug", small) as out:
        out.text("index/note.txt", "a rehearsal inside a rehearsal is not needed\n")
    for stage in ("freeze", "census"):
        go(study, stage)
    go(study, "places", replies=reply(run, "census", Path(folder) / "places", place))
    for stage in ("plant", "lines", "score", "sets", "lookup", "third"):
        go(study, stage)
    go(packet, "sources")
    outside = Path(folder) / "outside.json"
    outside.write_text('{"searched": [{"name": "nothing, a rehearsal"}], "found": []}', encoding="utf-8")
    go(packet, "items", replies=reply(run, "sources", Path(folder) / "sources", source), outside=outside)
    kinds = {i: x["kind"] for i, x in run.load("items", "local/items.json").items()}
    go(packet, "compare", replies=reply(run, "items", Path(folder) / "items", lambda e: read(e, kinds[e["item"]])))
    go(packet, "stories", replies=reply(run, "compare", Path(folder) / "compare", compare))
    go(packet, "evaluate", replies=reply(run, "stories", Path(folder) / "stories", passage))
    go(packet, "report")
    return done
