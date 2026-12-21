"""Make forecasts with answer columns separate. The scope and rules are fixed in the two plans."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import re

from corpus import position

A, T = "البيان", "التبيان"
BOTH = {s: (a, b) for a, b in ((A, T), (A[2:], T[2:])) for s in (a, b)}
FIRST = "الحقيقه الحقيقة".split()
THEN = "الحكم"
NOUN = "الحكمة"
MENTION = "ذكر ذكرا يذكر تذكر نذكر اذكر ذكرت ذكرنا".split()
KNOW = "معرفة معرفه عرفان عرف عرفت عرفوا يعرف يعرفوا تعرف تعرفوا نعرف".split()
PREFIX = ["", "و", "ف", "ب", "ل", "ال", "بال", "وال", "فال", "لل", "وب", "فل"]
SIGN = {
    p + s: sign
    for sign, terms in [("+", MENTION), ("-", KNOW)]
    for s in terms
    for p in PREFIX
}
LIMIT = {p + s: SIGN[p + s] for p in PREFIX for s in "ذكر معرفة معرفه عرفان".split()}
PLACE = {"عالم": "-", "رتبة": "-", "رتبه": "-", "مقام": "+"}
MARK = {
    p + s: sign
    for sign, terms in [("+", "انت انك سبحانك الهي رب"), ("-", "هو انه سبحانه الله")]
    for s in terms.split()
    for p in ("", "و", "ف")
}
PRO = {p + s: sign for sign, s in [("+", "انت"), ("-", "هو")] for p in ("", "و", "ف")}
STEMS = set(
    "خلق جعل انزل نزل اظهر ابدع ارسل بعث فتح قدر كتب حكم امر علم عرف شهد ذكر سمع رفع وضع اخذ وهب اودع اشرق طلع صور اتقن احكم اسس حفظ ستر كشف حجب قبل غفر رحم نصر ايد وفق سبح قدس عزز كرم بارك رزق بسط جمع بدل اخرج ادخل صرف اخبر زين بشر حقق".split()
)
VERBS = {v: (s, s + "ت") for s in sorted(STEMS) for v in (s, s + "ت")}
WEAK = {
    v: (a, b)
    for a, b in zip("قال كان شاء اراد قام".split(), "قلت كنت شئت اردت قمت".split())
    for v in (a, b)
}
assert len(VERBS) == 2 * len(STEMS)
ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUES = {c: (i % 9 + 1) * 10 ** (i // 9) for i, c in enumerate(ABC)}


def total(w):
    return sum(VALUES[t] for t in w) if w and all(x in VALUES for x in w) else None


def number(b, a):
    x, y = total(b), total(a)
    return y - x if x is not None and y is not None else ""


def last(w, i, lookup, limit):
    for j in range(i - 1, max(-1, i - 1 - limit), -1):
        t = w[j]
        if t not in lookup:
            continue
        if lookup is MARK and t in {"رب", "ورب", "فرب"} and (not j or w[j - 1] != "يا"):
            continue
        return j, lookup[t]
    return None, ""


def flip(sign, switch):
    return {"+": "-", "-": "+", "": ""}[sign] if switch else sign


def relative(w):
    for j, t in enumerate(w):
        if t in PRO and w[j + 1 : j + 2] == ["الذي"]:
            i = j + 2
            if w[i : i + 1] == ["قد"]:
                i += 1
            if i < len(w):
                yield j, i, PRO[t]


def endings(k, ps):
    seen = set()
    for n, w in ps.items():
        for j, t in enumerate(w):
            if (
                t in FIRST + [THEN, NOUN]
                and w[j + 1 : j + 2] == ["و"]
                and j + 2 < len(w)
            ):
                seen.add((t, w[j + 2]))
        for j, i, s in relative(w):
            seen.add(("rel" + s, w[i]))
    yield from sorted(seen)


def common(counts):
    return {k: min(d, key=lambda t: (-d[t], t)) for k, d in counts.items()}


def masked_context(w, i, stops):
    return " ".join(
        "_" if k in stops else w[k] for k in range(max(i - 5, 0), min(i + 6, len(w)))
    )


def signature(text):
    return sha256(text.encode()).hexdigest()[:24]


def cue_text(w, j):
    return w[j] if j is not None else ""


def variants(match, sign):
    return match[int(sign == "+")]


@dataclass
class Trial:
    meta: dict
    targets: list
    source: str = ""
    delta_pair: bool = False

    def reveal(self, ps):
        words = [ps[n][i] if i < len(ps[n]) else "∅" for n, i in self.targets]
        result = " ".join(words)
        delta = ""
        if len(words) == 2:
            delta = number(*words)
        if len(words) == 1 and self.source:
            delta = number(self.source, words[0])
        return dict(
            actual=result,
            delta=delta,
            hit=int(result == self.meta["forecast"]),
            baseline_hit=int(result == self.meta["baseline"]),
        )


def trials(group, k, ps, language, base, scope):
    def make(
        test,
        targets,
        pred,
        baseline,
        sign,
        markers="",
        source="",
        at="",
        other="",
        given="",
    ):
        count[test, "candidate"] += 1
        if not pred:
            return None
        count[test, "call"] += 1
        hides = defaultdict(set)
        for n, i in targets:
            hides[n].add(i)
        ctx = " | ".join(masked_context(ps[n], i, hides[n]) for n, i in targets)
        meta = dict(
            group=group,
            id=k,
            lang=language,
            test=test,
            source=at,
            start=" ".join(position(n, i) for n, i in targets),
            cue=markers,
            sign=sign,
            provided=given,
            forecast=pred,
            baseline=baseline,
            detail=other,
            masked=signature(ctx),
        )
        return Trial(meta, targets, source, len(targets) == 2)

    count = Counter()
    rels = []
    duos = defaultdict(list)
    answers = []
    for n, w in ps.items():
        prev = None
        for j, i, sign in relative(w):
            rels.append((n, j, i, sign))
        for i, t in enumerate(w):
            if t in BOTH:
                a, b = BOTH[t]
                earlier = any(u in BOTH for u in w[max(i - 8, 0) : i])
                for test, look in [("noun", SIGN), ("noun_restricted", LIMIT)]:
                    j, s = last(w, i, look, 8)
                    sign = flip(s, i > 0 and w[i - 1] == "بعد")
                    answers.append(
                        make(
                            test,
                            [(n, i)],
                            variants((a, b), sign) if sign else "",
                            a,
                            sign,
                            cue_text(w, j),
                            at=position(n, j) if j is not None else "",
                            other="near_pair" if earlier else "alone",
                            given=a,
                        )
                    )
                place = w[i - 1] if i else ""
                sign = PLACE.get(place, "")
                answers.append(
                    make(
                        "station",
                        [(n, i)],
                        variants((a, b), sign) if sign else "",
                        a,
                        sign,
                        place,
                        at=position(n, i - 1) if i else "",
                        given=a,
                    )
                )
                if (
                    prev is not None
                    and i - prev <= 40
                    and w[prev] in BOTH[t]
                    and w[prev] != t
                ):
                    j, s = last(w, prev, SIGN, 8)
                    middle = w[prev + 1 : i]
                    status = "sun" if "شمس" in middle else "other"
                    for name in ("pair", "pair_plus_after"):
                        if name == "pair_plus_after" and not s:
                            j = next(
                                (
                                    m
                                    for m in range(i + 1, min(i + 9, len(w)))
                                    if w[m] in SIGN
                                ),
                                None,
                            )
                            if j is not None:
                                s = SIGN[w[j]]
                        sign = flip(s, "بعد" in middle)
                        answers.append(
                            make(
                                name,
                                [(n, prev), (n, i)],
                                (" ".join((a, b) if sign == "+" else (b, a)))
                                if sign
                                else "",
                                " ".join((a, b)),
                                sign,
                                cue_text(w, j),
                                at=position(n, j) if j is not None else "",
                                other=status,
                                given=a,
                            )
                        )
                prev = i
            if (
                t in FIRST + [THEN, NOUN]
                and w[i + 1 : i + 2] == ["و"]
                and i + 2 < len(w)
            ):
                sign = "-" if t in FIRST else "+"
                answers.append(
                    make(
                        "wisdom" if t == NOUN else "ending",
                        [(n, i + 2)],
                        T if sign == "+" else A,
                        base.get(t, ""),
                        sign,
                        t,
                        at=position(n, i),
                    )
                )
            if t == "شمس" and i:
                j, s = last(w, i - 1, SIGN, 8)
                for name, allowed in [
                    ("horizon", i >= 2 and w[i - 2] == "افق"),
                    ("wider_sun", len(w[i - 1]) >= 3),
                ]:
                    if not allowed:
                        continue
                    answers.append(
                        make(
                            name,
                            [(n, i - 1), (n, i + 3)],
                            " ".join((A, T) if s == "+" else (T, A)) if s else "",
                            A + " " + T,
                            s,
                            cue_text(w, j),
                            at=position(n, j) if j is not None else "",
                            other=" ".join(w[i + 1 : i + 3]),
                        )
                    )
            if t == "لا" and w[i : i + 3] == ["لا", "اله", "الا"] and i + 3 < len(w):
                j, s = last(w, i, MARK, 16)
                answers.append(
                    make(
                        "pronoun",
                        [(n, i + 3)],
                        ("انت" if s == "+" else "هو") if s else "",
                        "هو",
                        s,
                        cue_text(w, j),
                        at=position(n, j) if j is not None else "",
                    )
                )
            if t in VERBS or t in WEAK:
                weak = t in WEAK
                a, b = WEAK[t] if weak else VERBS[t]
                j, s = last(w, i, MARK, 8)
                restricted = (
                    j is not None
                    and w[j] in PRO
                    and w[j + 1 : i] in ([], ["الذي"], ["قد"], ["الذي", "قد"])
                )
                answers.append(
                    make(
                        "irregular" if weak else "stem",
                        [(n, i)],
                        variants((a, b), s) if s else "",
                        a,
                        s,
                        cue_text(w, j),
                        source=a,
                        at=position(n, j) if j is not None else "",
                        other="close" if restricted else "",
                        given=a,
                    )
                )
                if s and not weak:
                    duos[a].append((n, i, s, j))
    for idx, (n, j, i, sign) in enumerate(rels):
        t = ps[n][i]
        if t not in VERBS or variants(VERBS[t], sign) != t:
            continue
        opposite = next((other for other in rels[idx + 1 :] if other[3] != sign), None)
        if opposite is None:
            continue
        m, marker_position, h, d = opposite
        answers.append(
            make(
                "whole",
                [(m, h)],
                variants(VERBS[t], d),
                base.get("rel" + d, ""),
                d,
                ps[n][j] + " " + ps[m][marker_position],
                source=t,
                at=position(n, i),
                given=t,
            )
        )
    for a, items in duos.items():
        b = a + "ت"
        for idx, (n, i, s, j) in enumerate(items):
            opposite = next((row for row in items[idx + 1 :] if row[2] != s), None)
            if opposite is None:
                continue
            m, h, d, marker_position = opposite
            answers.append(
                make(
                    "paired_stem",
                    [(n, i), (m, h)],
                    " ".join([variants((a, b), s), variants((a, b), d)]),
                    a + " " + a,
                    d,
                    ps[n][j] + " " + ps[m][marker_position],
                    at=position(n, j) + " " + position(m, marker_position),
                    given=a,
                )
            )
    scope.update({(group, t, kind): v for (t, kind), v in count.items()})
    return sorted((r for r in answers if r), key=lambda r: (r.meta["test"], r.targets))


def numbers(s):
    return tuple(map(int, re.findall(r"\d+", s)))


def fitted():
    return defaultdict(Counter)
