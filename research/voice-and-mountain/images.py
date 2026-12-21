"""Test individual letter choices made from five older images, without paired works."""

from collections import Counter, defaultdict
from hashlib import sha256
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "the-two-bows"
sys.path.insert(0, str(PREV))
from order import c, SEEN, marks, paragraphs  # noqa: E402

EXTRA = set(
    "BB00037 BB00338 BB00668 BH01371 BH00478 AB01450 AB00234 AB09394 BH03676".split()
)
EXCLUDE = SEEN | EXTRA | {r["pin"] for r in c.read(PREV / "pairs.csv")}
BASE = {
    "neck": "عنق اعناق رقبة رقبه رقاب",
    "voice": "صوت اصوات",
    "face": "وجه وجوه",
    "heart": "قلب قلوب",
    "mountain": "جبل جبال",
}
RULE = {q: "ض" if q == "neck" else "ش" for q in BASE}


def cue_words():
    result = {}
    for name, stems in BASE.items():
        for stem in stems.split():
            for start in ("", "و", "ف"):
                prefixes = [p + "ال" for p in ("", "ب", "ل")] + ["لل"]
                words = {start + p + stem for p in prefixes}
                for prefix in ("", "ب", "ل"):
                    for suffix in ["", *"ي ك ه ها نا هم كم كن هن هما كما".split()]:
                        words.add(start + prefix + stem + suffix)
                for w in words:
                    assert result.setdefault(w, name) == name
    return result


CUES = cue_words()
FRAMES = {"لرايته", "فرايته", "رايته"}


def predict(t, i, window):
    # Do not supply the target word to the rule.
    for d in range(1, window + 1):
        nearest = [j for j in (i - d, i + d) if 0 <= j < len(t) and t[j] in CUES]
        if nearest:
            names = {CUES[t[j]] for j in nearest}
            if len(names) > 1:
                return (None, "tie", None)
            key = names.pop()
            return (RULE[key], key, nearest[0])
    return (None, "absent", None)


def echo(k, p, t, i, actual):
    prev = t[i - 1] if i else ""
    mountains = [v for v in t[max(0, i - 15) : i] if CUES.get(v) == "mountain"]
    frame = prev in FRAMES
    glued = prev not in FRAMES and any(prev.endswith(v) for v in FRAMES)
    if not (frame or mountains or glued):
        return
    nxt = t[i + 1 : i + 20]
    descent = next((w for w in t[max(0, i - 25) : i] if "نزل" in w), "")
    return dict(
        pin=k,
        p=p,
        i=i + 1,
        prior=prev,
        word=t[i],
        letter=actual,
        frame=int(frame),
        mountain=" ".join(mountains),
        descent=descent,
        next_word=nxt[0] if nxt else "",
        sovereignty=int("من سلطنة" in " ".join(nxt) or "من سلطنه" in " ".join(nxt)),
        fear=int("من خشية" in " ".join(nxt) or "من خشيه" in " ".join(nxt)),
        likeness=int(any(w in ("الامثال", "والامثال", "فالامثال") for w in nxt)),
        extra_join=int(glued),
    )


def inspect(base):
    pop = defaultdict(Counter)
    rows = []
    echoes = []
    for k, p, t in paragraphs(base):
        found = list(marks(t))
        if k not in EXCLUDE:
            pop[k[:2]][k] += len(found)
        for i, s, shape, actual in found:
            ref = echo(k, p, t, i, actual)
            if ref:
                echoes.append(ref)
            if k in EXCLUDE:
                continue
            assert actual in ("ض", "ش")
            masked = t[:i] + [shape] + t[i + 1 :]
            context = sha256(
                " ".join(masked[max(0, i - 2) : i + 3]).encode()
            ).hexdigest()[:20]
            for w in (3, 9):
                guess, key, j = predict(masked, i, w)
                rows.append(
                    dict(
                        window=w,
                        pin=k,
                        p=p,
                        i=i + 1,
                        shape=shape,
                        context=context,
                        cue=key,
                        at=j + 1 if guess else "",
                        noun=t[j] if guess else "",
                        predicted=guess or "",
                        observed=actual,
                        word=t[i],
                        correct=int(actual == guess) if guess else "",
                    )
                )

    def sort(r):
        return (r["pin"], r["p"], r["i"])

    return pop, sorted(rows, key=sort), sorted(echoes, key=sort)


def first(rows, key):
    d = {}
    for r in rows:
        d.setdefault(r[key], r)
    return list(d.values())


def evaluate(rows):
    n = len(rows)
    d = sum(r["observed"] == "ض" for r in rows)
    pred = sum(r["predicted"] == "ض" for r in rows)
    both = sum(r["predicted"] == r["observed"] == "ض" for r in rows)
    success = sum(r["correct"] for r in rows)
    assert success == n - d - pred + 2 * both
    tail = (
        sum(comb(d, j) * comb(n - d, pred - j) for j in range(both, min(pred, d) + 1))
        / comb(n, pred)
        if n
        else None
    )
    return dict(
        n=n,
        dad=d,
        shin=n - d,
        guess_dad=pred,
        guess_shin=n - pred,
        dad_correct=both,
        shin_correct=success - both,
        correct=success,
        constant=max(d, n - d),
        tail=tail,
        passed=int(
            bool(
                n
                and min(pred, n - pred) >= 10
                and 10 * (success - max(d, n - d)) >= n
                and tail <= 0.01
            )
        ),
    )


def main(base, out):
    out.mkdir(parents=True, exist_ok=True)
    pop, rows, echoes = inspect(base)
    c.write(out / "echoes.csv", echoes)
    calls = []
    stats = []
    data = []
    cues = []
    for w in (3, 9):
        for label, authors in [
            ("BB", ["BB"]),
            ("BH", ["BH"]),
            ("both", ["BB", "BH"]),
            ("AB", ["AB"]),
        ]:
            eligible = [r for r in rows if r["window"] == w and r["pin"][:2] in authors]
            called = [r for r in eligible if r["predicted"]]
            per = first(called, "pin")
            if label != "both":
                calls.extend(per)
            used = sum(len(pop[a]) for a in authors)
            marked = sum(sum(bool(n) for n in pop[a].values()) for a in authors)
            data.append(
                dict(
                    window=w,
                    scope=label,
                    works=used,
                    marked=marked,
                    marks=len(eligible),
                    abstain_words=len(eligible) - len(called),
                    ties=sum(r["cue"] == "tie" for r in eligible),
                    without_call=used - len(per),
                    marked_without_call=marked - len(per),
                )
            )
            for group, sub in (
                ("work", per),
                ("unique", first(per, "context")),
                ("all", called),
            ):
                stats.append(dict(window=w, scope=label, sample=group, **evaluate(sub)))
            for key in BASE:
                specific = [r for r in per if r["cue"] == key]
                cues.append(
                    dict(
                        window=w,
                        scope=label,
                        cue=key,
                        predicted=RULE[key],
                        opportunities=len(specific),
                        right=sum(r["correct"] for r in specific),
                    )
                )
    c.write(out / "first.csv", calls)
    c.write(out / "totals.csv", stats)
    c.write(out / "cues.csv", cues)
    c.write(out / "coverage.csv", data)
    c.write(out / "calls.csv", [r for r in rows if r["predicted"]])
    c.save(out / "excluded.json", sorted(EXCLUDE))
    return stats, data, echoes


if __name__ == "__main__":
    stats, counts, echoes = main(*map(Path, sys.argv[1:]))
    for r in stats:
        if r["sample"] == "work":
            print(r)
    print("Echo candidates and joins", len(echoes))
