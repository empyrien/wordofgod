"""Find blanks from specified spelling alone. See dots-plan.md. No peek at endings for the open test."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from corpus import HERE, write, read, save, position, corpora
from hearing import mode, verify
from measure import A, T, ABC, signature
from freeze import windows, duplicates
from praise import excluded

MARK = {k: n for n, row in enumerate(["", "بجخذزضظغفن", "تقية", "ثشپچژ"]) for k in row}
LETTERS = set(ABC + "ةءؤئپچژگ")
MANUAL = set(
    "BH00411 BH00603 BH01381 BH11687 BH00826 BH01809 BH00410 BH00492 BH00479 BH01339 BH03719 BH04431 BH01984 BH02240".split()
)
RULES = ("canonical", "ha", "final")


@lru_cache(maxsize=300000)
def points(t, r="canonical"):
    if not t or not LETTERS.issuperset(t):
        return None
    d = sum(MARK.get(c, 0) for c in t)
    if r == "ha":
        d -= 2 * t.count("ة")
    if r == "final":
        d -= 2 * t.endswith("ي")
    return d


def dot_sum(words, r):
    tally = 0
    for t in words:
        k = points(t, r)
        if k is None:
            return None
        tally += k
    return tally


def change(t, sign):
    assert t.startswith("ال")
    if sign == "+":
        return "الت" + t[2:]
    if t[2:3] == "ت":
        return "ال" + t[3:]
    return ""


def vocab(ps):
    ranks = set()
    for w in ps.values():
        for j in range(1, len(w) - 1):
            if w[j] == "و" and w[j - 1].startswith("ال") and len(w[j - 1]) >= 5:
                ranks.add((w[j - 1], w[j + 1]))
    yield from sorted(ranks)


def predict(w, i, r):
    """The last six words are visible. Only the binary arm takes an answer class as input."""
    pre = w[i - 6 : i] if i >= 6 else []
    whole = dot_sum(pre, r) if pre else None
    ends = w[i - 2 : i] == ["الحكمة", "و"]
    if pre and whole is not None and w[i] in (A, T):
        guess = "+" if whole == 13 else "-" if whole == 15 else ""
        yield dict(
            kind="binary",
            dots=whole,
            start_dots="",
            center="",
            front="",
            sign=guess,
            word={"+": T, "-": A, "": ""}[guess],
            baseline=T if ends and w[i - 4] == A else A,
            base_dots="",
            against="",
            expect="",
            a="",
            x="",
            length="",
            familiar=int(w[i - 4] in (A, T)),
        )
    if i < 4 or w[i - 1] != "و":
        return
    a, m, x = w[i - 4 : i - 1]
    if not (
        a.startswith("ال")
        and x.startswith("ال")
        and len(a) >= 5
        and len(x) >= 5
        and len(m) >= 3
    ):
        return
    d = points(a, r)
    if d not in (4, 6):
        return
    middle = dot_sum((m, x), r)
    if middle is None:
        return
    sign = "+" if d == 4 else "-"
    yield dict(
        kind="open",
        dots=whole if whole is not None else "",
        start_dots=d,
        center=middle,
        front=(whole - middle - d) if whole is not None else "",
        sign=sign,
        word=change(a, sign),
        baseline="",
        base_dots="",
        against=change(a, ("-" if sign == "+" else "+")),
        expect=10 - d,
        a=a,
        x=x,
        length=len(m),
        familiar=int(a in (A, T)),
    )


def flags():
    drop, seen = excluded()
    for s in read(HERE / "praise-guesses.csv"):
        seen.add((s["id"], int(s["at"].split(".")[0])))
    return drop | MANUAL, seen


def collect(opt):
    black, seen = flags()
    windows_to_check = set()
    before = []
    ans = {}
    modes = defaultdict(Counter)
    dc = defaultdict(Counter)
    sizes = Counter()
    for group, k, ps, lang in corpora(opt.base, opt.update):
        sizes[group] += 1
        if group == "BB":
            for x, y in vocab(ps):
                modes[x][y] += 1
                for r in RULES:
                    d = points(y, r)
                    if d is not None:
                        dc[r, x][d] += 1
        for n, w in ps.items():
            for i in range(1, len(w)):
                if w[i] not in (A, T) and w[i - 1] != "و":
                    continue
                for r in RULES:
                    for row in predict(w, i, r):
                        key = windows(w, i)
                        if key:
                            windows_to_check.add(key)
                        label = position(n, i)
                        data = dict(
                            group=group,
                            id=k,
                            at=label,
                            rule=r,
                            known=int(k in black),
                            prior=int((k, n) in seen),
                            conj=int(w[i - 1] == "و"),
                            wisdom=int(w[i - 2 : i] == ["الحكمة", "و"]),
                            masked=signature(
                                " ".join(
                                    w[max(0, i - 6) : i] + ["_"] + w[i + 1 : i + 6]
                                )
                            ),
                            **row,
                        )
                        before.append((data, key))
                        ans[k, label] = w[i]
    copies = duplicates(windows_to_check, opt.volumes)
    table = []
    for row, key in before:
        row["check"] = "BRL" if key in copies else "clear" if key else "short"
        if row["kind"] == "open":
            x = row["x"]
            row["baseline"] = mode(modes[x])
            row["base_dots"] = mode(dc[row["rule"], x])
        row["strict"] = int(
            row["group"] == "unlisted"
            and not row["known"]
            and not row["prior"]
            and row["check"] == "clear"
        )
        table.append(row)
    return (
        sorted(
            table,
            key=lambda s: (
                s["id"],
                tuple(map(int, s["at"].split("."))),
                s["kind"],
                s["rule"],
            ),
        ),
        ans,
        sizes,
    )


def groups(rows):
    for group in ("added", "strict", "base", "exposed", "BB"):
        if group == "strict":
            chosen = [r for r in rows if r["strict"]]
        elif group == "base":
            chosen = [r for r in rows if r["group"] in ("unlisted", "recorded")]
        else:
            chosen = [r for r in rows if r["group"] == group]
        yield group, chosen


def first(rows, keys=()):
    done = set()
    for r in rows:
        code = (r["id"], *(r[k] for k in keys))
        if code not in done:
            done.add(code)
            yield r


def main(opt):
    table, ans, sizes = collect(opt)
    if not opt.reveal:
        write(opt.out / "dots-guesses.csv", table)
        for g, rows in groups([r for r in table if r["rule"] == "canonical"]):
            print(
                g,
                len(rows),
                Counter(
                    (
                        "binary"
                        if r["kind"] == "binary"
                        else "seven"
                        if r["front"] == 4
                        else "five",
                        r["sign"],
                    )
                    for r in rows
                    if r["center"] == 5 or r["kind"] == "binary" and r["sign"]
                ),
            )
        return
    verify(table, HERE / "dots-guesses.csv")
    from dot_results import score

    results, answers = score(table, ans)
    write(opt.out / "dots-answers.csv", answers)
    save(opt.out / "dots.json", dict(sources=sizes, results=results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("base", "update", "volumes"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--reveal", action="store_true")
    main(parser.parse_args())
