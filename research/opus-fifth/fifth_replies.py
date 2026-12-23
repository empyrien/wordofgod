"""Prompts for the readers and a strict check of what comes back.

One prompt file is one session. Its reply is a JSON file of the same name:
    {"session": "places-1", "items": [{"id": "K07", ...the fields named in the prompt...}, ...]}
A reader who cannot answer an item returns {"id": "K07", "answered": false} and nothing else for it. That is kept as
an absent answer and never left out of a denominator.

Every reply is stored as it came before it is checked. What was answered validly stands for good, field by field, so
that a missing reason cannot be used to change a "no". Fields that only make sense together, such as "known" and its
source, or the four numbers of a comparison, stand or fall together. If something is missing, doubled or of the wrong
kind, the stage stops and lists every problem. The same prompt may then be answered again in a fresh session, but
only what had no valid answer is taken from it. An item that nobody asked for is listed as a problem and ignored.
"""
from hashlib import sha256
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
    """One field of a reply: a choice, a whole number between limits, a list of choices, or text."""

    def __init__(self, name, choices=None, low=None, high=None, text=False, filled=False, many=None, length=None):
        self.name, self.choices, self.low, self.high = name, choices, low, high
        self.text, self.filled, self.many, self.length = text, filled, many, length
        self.names = (name,)

    def problems(self, item):
        if self.name not in item:
            return ["lacks '{}'".format(self.name)]
        problem = self._problem(item[self.name])
        return ["'{}' {}".format(self.name, problem)] if problem else []

    def _problem(self, value):
        if self.text:
            return "must be text" if not isinstance(value, str) else "may not be empty" if self.filled and not value.strip() else None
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


class Together:
    """Fields that stand or fall together."""

    def __init__(self, *names):
        self.names = names

    def problems(self, item):
        return []


class Needs:
    """If a field has a certain value, other text fields may not be empty. They stand or fall with it."""

    def __init__(self, name, value, *filled):
        self.name, self.value, self.filled, self.names = name, value, filled, (name,) + filled

    def problems(self, item):
        if item.get(self.name) != self.value:
            return []
        return ["'{}' may not be empty if '{}' is {}".format(f, self.name, self.value)
                for f in self.filled if not isinstance(item.get(f), str) or not item[f].strip()]


def units(fields):
    """The rules of an item, sorted into groups of fields that stand or fall together: [(names, rules)]."""
    out = []
    for rule in fields:
        names, rules = set(rule.names), [rule]
        for held in [x for x in out if x[0] & names]:
            out.remove(held)
            names, rules = names | held[0], held[1] + rules
        out.append((names, rules))
    return out


def complete(answer, fields):
    """Is an item absent, or are all its fields there?"""
    return answer is None or not lacking(answer, fields)


def lacking(answer, fields):
    return [f.name for f in fields if isinstance(f, Field) and f.name not in answer]


def _pairs(found):
    out = {}
    for key, value in found:
        if key in out:
            raise ValueError("the field '{}' stands twice".format(key))
        out[key] = value
    return out


def check(data, session, ids):
    """({id: its valid fields, or None if absent}, problems) of one reply. ids: {id: fields}."""
    try:
        reply = json.loads(data.decode("utf-8"), object_pairs_hook=_pairs)
    except ValueError as error:                          # also bytes that are no UTF-8
        return {}, ["not readable as JSON ({})".format(error)]
    if not isinstance(reply, dict) or reply.get("session") != session or not isinstance(reply.get("items"), list):
        return {}, ["must be an object with this session name and a list of items"]
    good, wrong, seen = {}, [], set()
    for n, item in enumerate(reply["items"], 1):
        name = item.get("id") if isinstance(item, dict) else None
        if not isinstance(name, str) or name not in ids:
            wrong.append("item {} has no known id ({!r})".format(n, name))
            continue
        if name in seen:
            wrong.append("{} is answered twice, so neither answer counts".format(name))
            good.pop(name, None)
            continue
        seen.add(name)
        if item.get("answered", True) is not True:
            if item["answered"] is False and set(item) == {"id", "answered"}:
                good[name] = None
            else:
                wrong.append("{} has an answer and \"answered\": false. Only one of them can stand".format(name))
            continue
        for names, rules in units(ids[name]):
            problems = [p for rule in rules for p in rule.problems(item)]
            wrong += ["{} {}".format(name, p) for p in problems]
            if not problems:
                good.setdefault(name, {}).update((k, item[k]) for k in sorted(names) if k in item)
    wrong += ["{} is missing. A reader without an answer writes \"answered\": false".format(name)
              for name in sorted(set(ids) - seen)]
    return good, wrong


def collect(run, stage, folder, expected):
    """Take the replies of a folder. expected: session -> {id: fields}.

    Returns (session -> {id: answer or None}, rows for an index of all attempts, {file name: bytes} of all attempts).
    Attempts are read in the order they came. A field that has a valid answer is not taken again. If a later attempt
    says that an unfinished item cannot be answered, the item is absent. Without any session no folder is needed.
    """
    if not expected:
        return {}, [], {}
    strange = []
    if folder is not None:
        if not Path(folder).is_dir():
            raise Stop("There is no such folder of replies.")
        for path in sorted(Path(folder).glob("*.json")):
            run.keep_reply(stage, path.stem, path.read_bytes())
            if path.stem not in expected:
                strange.append(path.name)
    elif not any(run.replies(stage, session) for session in expected):
        raise Stop("This stage needs the readers' replies (--replies).")
    answers, rows, raw, wrong = {}, [], {}, []
    for session in sorted(expected):
        ids, held, last = expected[session], {}, ["no reply file"]
        for n, data in run.replies(stage, session):
            good, last = check(data, session, ids)
            taken = 0
            for name in sorted(good):
                if name in held and complete(held[name], ids[name]):
                    continue
                if good[name] is None:
                    held[name] = None
                    taken += 1
                else:
                    mine = held.setdefault(name, {})
                    new = {k: v for k, v in good[name].items() if k not in mine}
                    mine.update(new)
                    taken += bool(new)
            rows.append((session, n, sha256(data).hexdigest(), len(ids), sum(complete(x, ids[i]) for i, x in good.items()),
                         taken, len(last)))
            raw["{}.{}.json".format(session, n)] = data
        answers[session] = held
        open_ = [name for name in sorted(ids) if name not in held or not complete(held[name], ids[name])]
        if open_:
            wrong += ["{}: {}".format(session, p) for p in last]
            wrong.append("{}: still open: {}".format(session, " ".join(
                name + ("" if name not in held else " ({})".format(", ".join(lacking(held[name], ids[name])))) for name in open_)))
    if strange:
        wrong.append("Files that belong to no session of this stage: " + ", ".join(strange))
    if wrong:
        raise Stop("The replies cannot be used yet. Valid answers are kept and stand.\n  " + "\n  ".join(wrong))
    return answers, rows, raw


def keep(out, rows, raw):
    """Seal every attempt as it came, rejected ones too, and a table of them."""
    for name in sorted(raw):
        out.raw("local/replies/" + name, raw[name])
    out.csv("index/replies.csv", ("session", "attempt", "sha256", "items", "faultless answers",
                                  "items for which something was taken", "problems"), rows)


def codes(n, *name):
    """n codes that say nothing: two letters without vowels and two figures, in an order set by hash."""
    letters, out, k = "BCDFGHJKLMNPQRSTVWXZ", {}, 0
    while len(out) < n:
        d = int(S.digest("code", k, *name)[:12], 16)
        out.setdefault(letters[d % 20] + letters[d // 20 % 20] + "{:02d}".format(d // 400 % 100), k)
        k += 1
    return list(out)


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
                     for f in fields if isinstance(f, Field))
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
        total = -(-len(r) // size)
        parts = [[] for _ in range(total)]
        k = 0
        for kind in sorted(kinds):
            for entry in kinds[kind]:
                parts[k % total].append(entry)
                k += 1
        for m, part in enumerate(parts):
            part.sort(key=lambda e: S.digest("seat", n, m, e[0]))
            out.append(part)
    return out
