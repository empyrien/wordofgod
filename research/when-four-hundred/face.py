"""Compare a governing subject with the nearest noun. No reading across paragraphs."""

from collections import defaultdict
from pathlib import Path
import argparse
from corpus import HERE, read, write, save, corpora, position
from measure import signature
from hearing import verify
from dots import flags, first
from horizon import LIGHTS, V, P, SEEN
from freeze import windows, duplicates

DROP = SEEN | set(
    "BH04694 BH04788 BH04078 BH02314 BH03274 BH05127 BH06648 BH03631 BH00127 BH00696 BH03971 BH00793 BH03027 BH01172 BH00017 BH00026 BH00046 BH00136 BH00545 BH00242 BH01241".split()
)
FORMS = {x: v[0] for x, v in LIGHTS.items()} | {"الشمس": "+", "النور": "-"}
TIMES = set("اذ اذا حين لما فلما قد كما".split())
PREFIX = set("وبفل")
BEYOND = {"مطلع", "مشرق", "سماء"}
PLURAL = {
    p + a + t for p in ("", "ب", "و") for a in ("", "ال") for t in ("انوار", "شموس")
}


def older():
    drop, seen = flags()
    places = set()
    for fn in ("dots-guesses", "horizon-guesses", "lights-guesses"):
        for r in read(HERE / (fn + ".csv")):
            for pos in (r["at"] + " " + r.get("where", "")).split():
                seen.add((r["id"], int(pos.split(".")[0])))
                if fn != "dots-guesses" and (
                    pos in r["at"].split() or r.get("kind") == "pair"
                ):
                    places.add((r["id"], pos))
    return drop | DROP, seen, places


def subject(t):
    if t in FORMS:
        return FORMS[t]
    if t[:1] in PREFIX:
        return FORMS.get(t[1:], "")
    return ""


def suggest(w, i):
    if i < 2 or w[i - 1] not in TIMES:
        return
    y = w[i - 2]
    z = w[i - 3] if i >= 3 else ""
    if i + 2 < len(w) and w[i + 1] in P:
        end = "horizon" if w[i + 2] == "افق" else "wider" if w[i + 2] in BEYOND else ""
    else:
        end = ""
    if w[i - 1] == "اذ" and y.startswith("ال") and len(y) >= 4:
        yield (
            "face" if y == "الوجه" else "article",
            z,
            y,
            ("+" if z in PLURAL else "-"),
            subject(y),
            end,
        )
    if subject(z) and y.startswith("ال") and len(y) >= 4:
        yield "long", z, y, subject(z), subject(y), end
    elif subject(y):
        yield "short", y, "", subject(y), subject(y), end


def selections(tab):
    for name in ["all", "base", "added", "exposed", "strict", "other", "BB"]:
        if name == "BB":
            rows = [r for r in tab if r["group"] == "BB"]
        elif name == "base":
            rows = [r for r in tab if r["group"] in ("recorded", "unlisted")]
        else:
            rows = [
                r
                for r in tab
                if r["group"] != "BB"
                and (
                    name == "all"
                    or (name == "other" and not r["earlier"])
                    or (name == "strict" and r["strict"])
                    or name == r["group"]
                )
            ]
        yield name, rows


def pair(tab):
    for name, rows in selections(tab):
        for test in ("face", "article", "light"):
            sub = [
                r
                for r in rows
                if (
                    r["kind"] in {"long", "short"}
                    if test == "light"
                    else r["kind"] == test
                )
            ]
            for scope in ("horizon", "time"):
                seq = [r for r in sub if scope == "time" or r["end"] == "horizon"]
                for f in ("four", "two"):
                    eligible = list(first((r for r in seq if r[f]), (f,)))
                    group = defaultdict(list)
                    for r in eligible:
                        group[r[f], r["sign"]].append(r)
                    done = set()
                    for a in eligible:
                        if a["id"] in done:
                            continue
                        possible = group[a[f], "-" if a["sign"] == "+" else "+"]
                        b = next(
                            (
                                r
                                for r in possible
                                if r["id"] > a["id"] and r["id"] not in done
                            ),
                            None,
                        )
                        if not b:
                            continue
                        done.update([a["id"], b["id"]])
                        yield dict(
                            scope=".".join([name, test, scope, f]),
                            first=a["id"],
                            at=a["at"],
                            second=b["id"],
                            there=b["at"],
                            frame=a[f],
                            sign=b["sign"],
                            guess=a["guess"] + " " + b["guess"],
                        )


def collect(a):
    tab = []
    answers = {}
    keys = set()
    black, touched, places = older()
    for g, k, ps, lang in corpora(a.base, a.update):
        if k in DROP:
            continue
        for n, w in ps.items():
            for i in range(2, len(w)):
                if w[i - 1] not in TIMES:
                    continue
                for kind, z, y, sign, near, end in suggest(w, i):
                    at = position(n, i)
                    key = windows(w, i)
                    if key:
                        keys.add(key)
                    row = dict(
                        id=k,
                        at=at,
                        group=g,
                        kind=kind,
                        z=z,
                        inner=y,
                        marker=w[i - 1],
                        end=end,
                        sign=sign,
                        guess=V[sign],
                        near=V.get(near, ""),
                        earlier=int((k, at) in places),
                        prior=int((k, n) in touched),
                        known=int(k in black),
                        four=signature(" ".join(w[i - 2 : i] + w[i + 1 : i + 3]))
                        if i + 2 < len(w)
                        else "",
                        two=signature(" ".join(w[i - 2 : i])),
                        masked=signature(
                            " ".join(w[max(0, i - 5) : i] + ["_"] + w[i + 1 : i + 6])
                        ),
                    )
                    tab.append((row, key))
                    answers[k, at] = w[i]
    dup = duplicates(keys, a.volumes)
    out = []
    for r, key in tab:
        r["check"] = "BRL" if key in dup else "clear" if key else "short"
        r["strict"] = int(
            r["group"] == "unlisted"
            and r["check"] == "clear"
            and not r["prior"]
            and not r["known"]
        )
        out.append(r)
    out.sort(key=lambda r: (r["id"], tuple(map(int, r["at"].split("."))), r["kind"]))
    return out, list(pair(out)), answers


def main(a):
    from collections import Counter

    tab, duos, ans = collect(a)
    if not a.reveal:
        write(a.out / "face-guesses.csv", tab)
        write(
            a.out / "face-pairs.csv",
            duos,
            fields="scope first at second there frame sign guess".split(),
        )
        print(Counter((r["kind"], r["end"]) for r in tab if r["group"] != "BB"))
        print(Counter(r["scope"] for r in duos if r["scope"].startswith("all.")))
        return
    verify(tab, HERE / "face-guesses.csv")
    verify(duos, HERE / "face-pairs.csv")
    from face_scores import score

    answer, both, scores = score(tab, duos, ans)
    write(a.out / "face-answers.csv", answer)
    write(
        a.out / "face-both.csv",
        both,
        fields="scope first at second there actual hit signed delta final_t plus minus طلع ظهر سطع لاح".split(),
    )
    save(a.out / "face.json", scores)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for n in ("base", "update", "volumes"):
        p.add_argument(n, type=Path)
    p.add_argument("--reveal", action="store_true")
    p.add_argument("--out", type=Path, default=HERE)
    main(p.parse_args())
