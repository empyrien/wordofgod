"""Prompts for the readers and a strict check of what comes back.

One prompt file is one session. Its reply is a JSON file of the same name:
    {"session": "places-1", "items": [{"id": "K07", ...the fields named in the prompt...}, ...]}
A reader who cannot answer an item returns {"id": "K07", "answered": false}. That counts against the item and is
never left out of a denominator. Anything else that is missing, doubled, unknown or of the wrong kind stops the
stage. Every problem is listed, and nothing is scored until the replies are complete.
"""
import json
from pathlib import Path
import re

import fifth_stats as S
from fifth_texts import Stop

# Words that would tell a reader what the study is about, where a text is from, or what an item is.
FORBIDDEN = re.compile(r"\b(?:B[aá]b|Bah[aá].?u.?ll[aá]h|Bah[aá].?[ií]|genuine|false|unknown|mirrored|in step|rival|"
                       r"own order|other order|reordered|control|sequence|hypothesis|theory|study|plan\.md|opus|planted|"
                       r"key|window|catalogue|inventory)\b", re.I)
NUMBER = re.compile(r"(?:BB|BH|AB)\d{5}")
NO_ANSWER = '"answered": false'


class Field:
    """One field of a reply: a choice, a whole number between limits, a list of choices, or free text."""

    def __init__(self, name, choices=None, low=None, high=None, text=False, many=None, length=None, optional=False):
        self.name, self.choices, self.low, self.high = name, choices, low, high
        self.text, self.many, self.length, self.optional = text, many, length, optional

    def problem(self, value):
        if self.text:
            return None if isinstance(value, str) else "must be text"
        if self.choices is not None:
            return None if isinstance(value, str) and value in self.choices else "must be one of " + ", ".join(self.choices)
        if self.many is not None:
            if not isinstance(value, list) or self.length is not None and len(value) != self.length:
                return "must be a list" + ("" if self.length is None else " of {}".format(self.length))
            if any(not isinstance(v, str) or v not in self.many for v in value):
                return "may only hold " + ", ".join(self.many)
            return None
        if isinstance(value, bool) or not isinstance(value, int) or not self.low <= value <= self.high:
            return "must be a whole number from {} to {}".format(self.low, self.high)
        return None


def _pairs(found):
    out = {}
    for key, value in found:
        if key in out:
            raise ValueError("the field '{}' stands twice".format(key))
        out[key] = value
    return out


def read(folder, expected, fields, folder_name="--replies"):
    """expected: session -> its item ids, or -> {id: fields} where items differ.

    Returns (session -> {id: answers or None}, session -> raw text). Without any session no folder is needed.
    """
    if not expected:
        return {}, {}
    if folder is None:
        raise Stop("This stage needs the readers' replies ({}).".format(folder_name))
    folder, out, raw, wrong = Path(folder), {}, {}, []
    for session in sorted(expected):
        path = folder / (session + ".json")
        if not path.is_file():
            wrong.append("{}: no reply file".format(session))
            continue
        try:
            raw[session] = path.read_text(encoding="utf-8")
            data = json.loads(raw[session], object_pairs_hook=_pairs)
        except (ValueError, UnicodeDecodeError) as error:
            wrong.append("{}: not readable as JSON ({})".format(session, error))
            continue
        if not isinstance(data, dict) or data.get("session") != session or not isinstance(data.get("items"), list):
            wrong.append("{}: must be an object with this session name and a list of items".format(session))
            continue
        ids, seen = expected[session], {}
        for n, item in enumerate(data["items"], 1):
            name = item.get("id") if isinstance(item, dict) else None
            if not isinstance(name, str) or name not in ids:
                wrong.append("{}: item {} has no known id ({!r})".format(session, n, name))
            elif name in seen:
                wrong.append("{}: {} is answered twice".format(session, name))
            elif item.get("answered") is False:
                seen[name] = None
            else:
                seen[name] = item
                for field in (ids[name] if isinstance(ids, dict) else fields):
                    if field.name not in item:
                        if not field.optional:
                            wrong.append("{}: {} lacks '{}'".format(session, name, field.name))
                    else:
                        problem = field.problem(item[field.name])
                        if problem:
                            wrong.append("{}: {} '{}' {}".format(session, name, field.name, problem))
        for name in sorted(set(ids) - set(seen)):
            wrong.append("{}: {} is missing. A reader without an answer writes \"answered\": false".format(session, name))
        out[session] = seen
    extra = sorted(p.name for p in folder.glob("*.json") if p.stem not in expected) if folder.is_dir() else []
    if extra:
        wrong.append("Files that belong to no session of this stage: " + ", ".join(extra))
    if wrong:
        raise Stop("The replies cannot be used:\n  " + "\n  ".join(wrong))
    return out, raw


def keep(stage, raw):
    """Seal the replies exactly as they came."""
    for session in sorted(raw):
        stage.text("local/replies/{}.json".format(session), raw[session])


def codes(n, *name):
    """n codes that say nothing: two letters without vowels and two figures, in an order set by hash."""
    letters, out, k = "BCDFGHJKLMNPQRSTVWXZ", [], 0
    while len(out) < n:
        d = int(S.digest("code", k, *name)[:12], 16)
        code = letters[d % 20] + letters[d // 20 % 20] + "{:02d}".format(d // 400 % 100)
        if code not in out:
            out.append(code)
        k += 1
    return out


def prompt(instructions, body):
    """Join instructions and items. Refuse instructions that name a source, a kind of item or the study.

    The body holds only Arabic-script text, codes, or what earlier readers wrote. It may not hold a catalogue number.
    """
    found = FORBIDDEN.search(instructions.replace(NO_ANSWER, "")) or NUMBER.search(instructions + body)
    if found:
        raise Stop("A prompt would tell the reader too much: '{}'".format(found.group()))
    return instructions.rstrip() + "\n\n" + body.rstrip() + "\n"


def example(session, name, fields):
    """The shape of a reply, with the name of the session and one real code."""
    line = ", ".join('"{}": {}'.format(f.name, "[...]" if f.many else "..." if f.low is not None else '"..."')
                     for f in fields)
    return '{{\n  "session": "{}",\n  "items": [\n    {{"id": "{}", {}}},\n    ...\n  ]\n}}'.format(session, name, line)


def sessions(displays, size=8):
    """Deal displays into sessions.

    displays: [(item, kind, display)], each display named as often as it must be read. No session has the same
    item twice, none is longer than `size`, and the kinds are spread as evenly as the numbers allow.
    Works round by round: a round has every item at most once.
    """
    rounds = []
    for item, kind, display in displays:
        for r in rounds:
            if item not in r:
                r[item] = (kind, display)
                break
        else:
            rounds.append({item: (kind, display)})
    out = []
    for n, r in enumerate(rounds):
        kinds = {}
        for item in sorted(r, key=lambda i: S.digest("round", n, i)):
            kinds.setdefault(r[item][0], []).append((item,) + r[item])
        count = -(-len(r) // size)
        parts = [[] for _ in range(count)]
        k = 0
        for kind in sorted(kinds):
            for entry in kinds[kind]:
                parts[k % count].append(entry)
                k += 1
        for m, part in enumerate(parts):
            part.sort(key=lambda e: S.digest("seat", n, m, e[0]))
            out.append(part)
    return out
