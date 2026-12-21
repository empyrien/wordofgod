"""Check the five forecast verbs and the two endings in all six panels."""

from collections import Counter
from pathlib import Path
import sys
from stage_scan import paragraphs, HERE
from turns import c, save  # noqa: E402
from passages import value  # noqa: E402

HEAD = "مشية ارادة قدر قضاء اذن اجل كتاب".split()
VERB = "شاء اراد قدر قضي اذن اجل نزل".split()
OLDER = "سمع بصر كلمات ظهورات شئونات بينات مقامات".split()
POSSESSIVE = "مشيته ارادته قدره قضائه اذنه".split()
YOU = "مشيتك ارادتك قدرك قضائك اذنك".split()
EXAMPLES = [("BB00082", 3), ("BB00298", 8)]
PAIRS = {
    "second": "ولا اجل الا ما قد اجلت ولا كتاب الا ما نزلت",
    "bare": "ولا من اجل الا ما قد اجل ولا من كتاب الا ما قد نزل",
}
PARTS = {
    "second-6": "اجل الا ما قد اجلت",
    "second-7": "كتاب الا ما نزلت",
    "bare-6": "اجل الا ما قد اجل",
    "bare-7": "كتاب الا ما قد نزل",
}


def total(phrase):
    return sum(value(t) for t in phrase.split())


def join(words):
    out = []
    for word in words:
        if word == "لا" and out and out[-1] == "و":
            out[-1] = "ولا"
        else:
            out.append(word)
    return out


def actions(first, other):
    start = other.index("مشية")
    i = start
    result = []
    for j, expected in enumerate(HEAD):
        frame = other[i : i + 5]
        assert len(frame) == 5
        noun, link, ma, qad, verb = frame
        if j:
            assert other[i - 2 : i] == ["ولا", "من"]
        else:
            assert other[i - 1] == "من"
        assert [ma, qad] == ["ما", "قد"]
        expected_frame = "الا ما قد"
        segment = " ".join(other[i - 2 if j else i - 1 : i + 5])
        alt = POSSESSIVE[j] if j < 5 else ""
        result.append(
            dict(
                stage=j + 1,
                held="forecast" if j < 5 else "known",
                noun_at=i + 1,
                action_at=i + 5,
                head_expected=expected,
                head=noun,
                head_hit=int(noun == expected),
                expected=VERB[j],
                actual=verb,
                verb_hit=int(verb == VERB[j]),
                after_ma_qad=int([ma, qad] == ["ما", "قد"] and verb == VERB[j]),
                pi_particle=link,
                exact_frame=int(
                    " ".join(frame[1:4]) == expected_frame and verb == VERB[j]
                ),
                alternative=alt,
                alternative_hit=int(alt == frame[2]) if alt else "",
                PI_clause=segment,
            )
        )
        i += 7
    assert not (set(OLDER) & set(other[:start]))
    assert first[first.index("سمع") : first.index("مشية") : 5] == OLDER
    j0 = first.index("مشية")
    assert first[j0 : j0 + 25 : 5] == HEAD[:5]
    assert first[j0 + 2 : j0 + 25 : 5] == YOU
    return result


def last_clauses():
    data = []
    for rank, word in zip([6, 7], VERB[-2:], strict=True):
        a = PAIRS["bare"].split(" ولا ")[rank - 6]
        b = PAIRS["second"].split(" ولا ")[rank - 6]
        if rank == 7:
            a, b = "ولا " + a, "ولا " + b
        assert a.endswith(" " + word) and b.endswith(" " + word + "ت")
        data.append(
            dict(
                stage=rank,
                form=a,
                other=b,
                verb=word,
                with_t=word + "ت",
                plain=value(word),
                direct=value(word + "ت"),
                change=value(word + "ت") - value(word),
                first_clause=total(a),
                second_clause=total(b),
                clause_change=total(b) - total(a),
            )
        )
    return data


def run(base, school, qfile, out):
    found = []
    examples = {}
    n = Counter()
    for k, ps in paragraphs(base, school, qfile):
        n[k[:2]] += 1
        for p, w in ps:
            if (k, p) in EXAMPLES:
                examples[k, p] = w
            if "اجل" not in w and "كتاب" not in w:
                continue
            text = " " + " ".join(join(w)) + " "
            for key, search in {**PAIRS, **PARTS}.items():
                if " " + search + " " in text:
                    found.append(
                        dict(
                            pin=k,
                            paragraph=p,
                            pattern=key,
                            occurrences=text.count(" " + search + " "),
                            form=search,
                        )
                    )
    rows = actions(*(examples[key] for key in EXAMPLES))
    c.write(out / "five-actions.csv", rows)
    c.write(out / "whole-clauses.csv", last_clauses())
    c.write(out / "phrase-matches.csv", found)
    save(
        out / "complement-check.json",
        dict(
            documents=dict(n),
            joint_forms=PAIRS,
            head_order=HEAD,
            model_B=[x["verb_hit"] for x in rows[:5]],
            model_A=[x["alternative_hit"] for x in rows[:5]],
            exact_PI=[x["exact_frame"] for x in rows[:5]],
            previous_seven_in_source=OLDER,
            before_match=sorted(
                set(OLDER) & set(examples["BB00298", 8][: rows[0]["noun_at"] - 1])
            ),
        ),
    )
    return found, rows


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]), HERE)
