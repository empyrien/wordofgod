"""Paragraph-bounded preceding-formula and letter-insertion controls."""

from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import json
import sys

from positions import val
from partners import ab
from read_streams import family
from tha_windows import NAMES
from verbs import rows

FORMULAS = {(subject, "اسم") for subject in ("اسمه", "اسمي", "اسمك", "اسمها")}
FORMULAS.add(("اسمه", "عدد"))
AYAT = {"بايات", "وبايات", "ايات", "وايات", "الايات", "والايات", "بالايات", "وبالايات"}
BARE = {name[2:]: letter for name, letter in NAMES.items()}
SPELLINGS = {
    prefix + name: (kind, letter)
    for forms, label in ((NAMES, "definite"), (BARE, "bare"))
    for name, letter in forms.items()
    for prefix, kind in (("", label), ("و", "wa_" + label))
}


def names_at(words, start, allow_plain_bare=False):
    """Read consecutive name-shaped tokens and optional explicit markers."""
    while start < len(words):
        index = start
        marker = None
        if words[index] in {"و", "حرف", "وحرف", "ثم"}:
            marker = words[index]
            index += 1
        if index >= len(words):
            break
        word = words[index]
        match = SPELLINGS.get(word)
        if match is None or (match[0] == "bare" and not (allow_plain_bare or marker)):
            break
        yield dict(token=index + 1, word=word, letter=match[1], form=match[0], marker=marker)
        start = index + 1


@lru_cache(maxsize=100_000)
def scores(words):
    values = [val(word) for word in words]
    if min(values) < 0:
        return {"raw": None, "adjusted": None}
    raw = sum(values)
    return {"raw": raw, "adjusted": raw - sum(map(len, words))}


def errors(pair, named):
    return {method: value - named for method, value in scores(pair).items() if value is not None}


def article_shape(word):
    if not word:
        return "missing"
    if word.startswith("ال"):
        return "al"
    if word.startswith("وال"):
        return "wa_al"
    return "without_al"


def insertion(name, candidate):
    if len(candidate) != len(name) + 1:
        return ()
    return tuple(
        (i + 1, char)
        for i, char in enumerate(candidate)
        if candidate[:i] + candidate[i + 1 :] == name
    )


class Census:
    def __init__(self):
        self.counts = defaultdict(Counter)
        self.types = defaultdict(set)
        self.families = defaultdict(set)
        self.details = defaultdict(list)

    def count(self, key, stream, pin, words):
        self.counts[key][stream] += 1
        self.types[key].add(words)
        self.families[key].add(family(pin))

    def export(self):
        return {
            key: dict(
                occurrences=sum(stream.values()),
                streams={s: stream[s] for s in ("BB", "BH", "AB", "IT")},
                distinct_types=len(self.types[key]),
                families=len(self.families[key]),
            )
            for key, stream in self.counts.items()
        }


def run(paths):
    census = Census()
    previous = defaultdict(Counter)
    coverage = defaultdict(Counter)
    for _, pin, paragraph, words in rows(*paths):
        stream = pin[:2]
        coverage[stream].update(paragraphs=1, tokens=len(words))
        for i, word in enumerate(words):
            pair = words[i : i + 2]
            third = words[i + 2] if i + 2 < len(words) else ""
            loc = [pin, paragraph, i + 1]
            if pair in FORMULAS:
                key = "formula/" + " ".join(pair)
                census.count(key, stream, pin, pair)
                observed = (
                    list(names_at(words, i + 2, allow_plain_bare=True)) if third in NAMES else []
                )
                detail = dict(at=loc, formula=pair, next_word=third or None, names=observed)
                if observed:
                    # Flag additional conjunction/marker forms even if intervening
                    # words break the immediate sequence.
                    candidates = []
                    for j in range(i + 3, min(i + 15, len(words))):
                        form = SPELLINGS.get(words[j])
                        if (form and form[0].startswith("wa_")) or words[j] in {"حرف", "وحرف"}:
                            candidates.extend(names_at(words, j))
                    detail["subsequent_name_shapes"] = list(
                        {n["token"]: n for n in candidates}.values()
                    )
                    census.count(key + "/definite", stream, pin, pair + (third,))
                    census.count(key + "/definite/" + third, stream, pin, pair + (third,))
                    if len(observed) >= 2:
                        census.count(
                            key + "/second/" + observed[1]["form"],
                            stream,
                            pin,
                            pair + (third, observed[1]["word"]),
                        )
                    for scope, selected in (("closest", observed[:1]), ("two", observed[:2])):
                        if len(selected) != (1 if scope == "closest" else 2):
                            continue
                        target = sum(ab[name["letter"]] for name in selected)
                        detail[scope] = dict(target=target, errors=errors(pair, target))
                        for method, err in detail[scope]["errors"].items():
                            if abs(err) <= 1:
                                census.count(
                                    key + f"/{scope}/{method}/{err}",
                                    stream,
                                    pin,
                                    pair + tuple(n["word"] for n in selected),
                                )
                census.details["formula"].append(detail)
            if word == "اسمه":
                for gap in range(3):
                    j = i + 1 + gap
                    if j < len(words) and words[j] in {
                        "الراء",
                        "باء",
                        "الباء",
                        "والراء",
                        "وباء",
                        "والباء",
                    }:
                        short = words[i : j + 1]
                        census.count(f"اسمه/{gap}/{words[j]}", stream, pin, short)
                        census.details["name_near_اسمه"].append(
                            dict(at=loc, gap=gap, words=short)
                        )
            if word in AYAT:
                tail = words[i + 1] if i + 1 < len(words) else ""
                shape = article_shape(tail)
                prior = words[i - 1] if i else ""
                prior_type = SPELLINGS.get(prior, ("other" if i else "paragraph_start", None))[0]
                census.count(
                    f"ayat/{word}/{prior_type}/{shape}",
                    stream,
                    pin,
                    (word, tail) if tail else (word,),
                )
                if word == "بايات" and tail:
                    for method, err in errors((word, tail), 500).items():
                        if abs(err) <= 1:
                            short = (prior, word, tail) if prior else (word, tail)
                            census.count(
                                f"ayat/{word}/{prior_type}/{shape}/{method}/{err}",
                                stream,
                                pin,
                                (word, tail),
                            )
                            census.details["ayat_500_or_one_off"].append(
                                dict(
                                    at=[pin, paragraph, i + 1],
                                    words=short,
                                    first_form=prior_type,
                                    method=method,
                                    error=err,
                                )
                            )
                if i:
                    prior = words[i - 1]
                    prefix = (prior, word)
                    previous[word][prior] += 1
                    census.count(f"prefix/{word}", stream, pin, prefix)
                    if i + 1 < len(words):
                        eligible = (prior, word, tail)
                        census.count(f"prefix/{word}/{prior_type}/{shape}", stream, pin, eligible)
                        if prior_type != "other":
                            census.details["letter_before_ayat"].append(
                                dict(
                                    at=[pin, paragraph, i],
                                    words=eligible,
                                    first_form=prior_type,
                                    last_shape=shape,
                                )
                            )
            if word in NAMES and third:
                census.count("insertion/eligible", stream, pin, (word,))
                inserts = insertion(word, third)
                if inserts:
                    census.count("insertion/exact", stream, pin, (word, pair[1], third))
                    census.details["insertion"].append(
                        dict(at=loc, words=(*pair, third), insertions=inserts)
                    )
            if word in {"الثاء", "والثاء", "ثاء", "وثاء"} and len(pair) == 2 and pair[1] in AYAT:
                following = (pair[1], third) if third else ()
                detail = dict(
                    at=loc,
                    words=(*pair, third) if third else pair,
                    third_shape=article_shape(third),
                    following_scores=scores(following) if following else None,
                    three_word_scores=scores((*pair, third)) if third else None,
                    insertions=insertion(word, third),
                )
                label = "ثاء scope/" + " ".join(pair)
                census.count(label, stream, pin, pair)
                census.count(label + "/" + detail["third_shape"], stream, pin, pair)
                census.details["tha_scope"].append(detail)
    return dict(
        coverage=coverage,
        counts=census.export(),
        details=census.details,
        preceding_word_types=previous,
    )


if __name__ == "__main__":
    result = run(sys.argv[1:4])
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf8",
    )
