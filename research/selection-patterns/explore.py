"""Write a local, offline word-by-word guide. Do not publish the generated file."""

import argparse
from collections import defaultdict
import json
from pathlib import Path

from blind import nums, results
from edits import expand, pairs
from fourth import PINIT, retained
from jacob import readings
from patterns import small
from residue import cuts
from sample_texts import source_map, table, tag, vocab

HERE = Path(__file__).resolve().parent


def placement_details(src, out, v, grades):
    """Restore just the third omission. Verify every pair and every sum against source."""
    keys = {r["id"]: r for r in table(out, "placement-key")}
    contexts = {r["id"]: r for r in table(out, "relations-cases")}
    result = {}
    for r in table(out, "placements"):
        pin = r["pin"]
        ends, sequence, words = src[pin]
        reference = contexts[r["context"]]
        shown = keys[r["reading"]]
        a = nums(shown["positions"])
        b = nums(reference["comparison"])
        start = int(r["third_start"])
        width = int(r["width"])
        cut = tuple(sorted(set(b) - set(a)))
        assert tuple(x for x in b if x not in cut) == a
        assert len(cut) == width and cut[0] == b[0] + 37 + start
        assert tuple(range(cut[0], cut[-1] + 1)) == cut
        assert sum(v[sequence[x - 1]] for x in cut) == int(r["amount"])
        assert tag(" ".join(words[x - 1] for x in b)) == reference["comparison_sha256"]
        assert (
            tag(" ".join(words[x - 1] for x in a))
            == shown["sha256"]
            == reference["selected_sha256"]
        )
        assert reference["standalone"] == shown["id"]
        p = next(k for k, end in enumerate(ends, 1) if b[0] <= end)
        record = result.setdefault(
            pin, dict(paragraph=p, words=[words[x - 1] for x in b], cases=[])
        )
        assert record["words"] == [words[x - 1] for x in b]
        grade = grades["placement"][shown["item"], shown["arm"]]
        assert [grade["left"], grade["right"]] == [int(r[k]) for k in ("a", "b")]
        record["cases"].append(
            dict(
                start=start,
                pos=b.index(cut[0]),
                width=width,
                amount=int(r["amount"]),
                chosen=int(r["chosen"]),
                grades=[int(r[k]) for k in ("a", "b", "class_a", "class_b")],
                passed=int(r["both"]),
            )
        )
    assert len(result) == 5 and sum(len(r["cases"]) for r in result.values()) == 32
    return result


def revised_versions(src, out, partial):
    """Parallel display of the two divisions of the Arabic original and their ratings."""
    ends, _, original = src["BH00335"]
    versions = dict(readings(original[ends[8] : ends[9]]))
    report = out / "collation-review.csv"
    ratings = {r["id"]: r for r in table(out, "collation-review")} if report.exists() else {}
    revised = {}
    for row in table(out, "collation-cases"):
        version = row["version"]
        pos = nums(row["positions"])
        words = [versions[version][i - 1] for i in pos]
        assert tag(" ".join(words)) == row["sha256"]
        step = row["steps"] + row["arm"]
        r = ratings.get(row["id"])
        if not partial and not r:
            raise FileNotFoundError(report)
        revised.setdefault(step, {})[version] = dict(
            words=words, positions=pos, scores=[r["first"], r["second"]] if r else []
        )
    return revised


def generate(raw, out, partial=False):
    documents = {r["id"]: r for k in ("targets", "five-targets") for r in table(out, k)}
    sections = [
        ("openinga", "opening"),
        ("openingb", "opening"),
        ("five", "five"),
        ("rearranged", "rearranged"),
    ]
    opened = {}
    for stage, _ in sections:
        for r in table(out, stage + ("-matches" if stage == "rearranged" else "-choices")):
            opened[r["item"]] = (stage, r)
    grades = {}
    for key in out.glob("*-key.csv"):
        stage = key.name.removesuffix("-key.csv")
        if (out / (stage + "-grades.csv")).is_file():
            grades[stage] = results(out, stage)
        elif not partial:
            raise FileNotFoundError(stage + " ratings missing")

    def audit(stage, item, arm, pos):
        if stage not in grades:
            if not partial:
                raise ValueError((stage, item, arm))
            return None
        r = grades[stage][item, arm]
        assert nums(r["positions"]) == tuple(pos), (stage, item, arm)
        return [r["left"], r["right"], r["id"]]

    sites = defaultdict(list)
    for f in ("sources", "five-sources", "rearranged-sources"):
        for row in table(out, f):
            sites[row["pattern"]].append(row)
    choices = {}
    advanced = {}
    for prefix, step in (("", "further"), ("rearranged-", "carried")):
        if not (out / (prefix + "starts.csv")).exists():
            if not partial:
                raise FileNotFoundError(prefix + "starts.csv")
            continue
        for r in table(out, prefix + "starts"):
            choices[r["item"]] = (r["bb"], r["first"])
        if (out / (prefix + "next.csv")).is_file():
            for r in table(out, prefix + "next"):
                advanced[r["item"], r["stage"]] = r
    forms, v = vocab(raw)
    src = source_map(
        raw,
        {"BH00084", "BH00336", "BH00335"}
        | {r["pin"] for r in table(out, "placements")}
        | {q["pin"] for q in documents.values()}
        | {s["pin"] for opts in sites.values() for s in opts},
    )
    library = {}
    for t, q in documents.items():
        pin = q["pin"]
        library[t] = {
            "pin": pin,
            "paragraph": int(q["paragraph"]),
            "language": q["lang"],
            "words": [],
            "visible": 60 if t.startswith("V") else 38,
        }
    stories = []
    for item, (stage, q) in sorted(opened.items()):
        t = q["target"]
        book = documents[t]
        pin = book["pin"]
        start = int(book["offset"])
        size = library[t]["visible"]
        rows = []
        pattern = q["edit"]
        actual = "main" if stage == "rearranged" else "edit"
        later = "carried" if stage == "rearranged" else "further"
        admitted = item in choices
        for name, code, arm in [
            ("opening", pattern, actual),
            ("other", q["comparison"], "comparison"),
            ("short", "", "main"),
            ("long", "", "main"),
        ]:
            extra = ()
            is_added = name in ("short", "long")
            if is_added:
                if not admitted:
                    continue
                info = advanced[item, later + name]
                if info["status"] != "available":
                    continue
                code = pattern
                extra = pairs(info["extra"])
            spec = pairs(code) + extra
            positions = expand(spec)
            size = max(size, positions[-1])
            reading = audit(
                later + name if is_added else stage, item, arm, [start + i for i in positions]
            )
            hits = sorted(
                sites[code],
                key=lambda h: (
                    (h["pin"], h["first"]) != choices.get(item),
                    h["pin"],
                    int(h["first"]),
                ),
            )
            addresses = []
            for place in hits:
                p = place["pin"]
                j = int(place["paragraph"])
                s = int(place["first"]) - 1
                in_par = int(place["in_paragraph"])
                ends, sequence, text = src[p]
                assert s + len(pairs(code)) <= ends[j - 1]
                assert (0 if j == 1 else ends[j - 2]) + in_par == s + 1
                loc = []
                observed = spec if is_added and not addresses else pairs(code)
                for k, (g, n) in enumerate(observed, s):
                    assert k < ends[j - 1]
                    index = sequence[k]
                    assert (small(v[index]), len(forms[index])) == (g, n)
                    loc.append([text[k], v[index]])
                addresses.append([p, j, in_par, loc])
                if is_added:
                    break
            if admitted and name != "other":
                assert (hits[0]["pin"], hits[0]["first"]) == choices[item]
            if name == "opening" and "hits" in q:
                assert len(hits) == int(q["hits"])
            rows.append(dict(mode=name, steps=spec, grade=reading, addresses=addresses))
        lib = library[t]
        size = max(size, len(lib["words"]))
        assert size <= int(book["words"])
        lib["words"] = src[pin][2][start : start + size]
        if stage == "five":
            new = next(
                x for x in table(out, "five-prefixes") if x["item"] == item and x["k"] == "5"
            )
            total, other = int(new["alternatives"]), int(new["covered"])
        elif stage == "rearranged":
            parent = next(
                x for x in table(out, "five-prefixes") if x["item"] == q["parent"] and x["k"] == "5"
            )
            total, other = int(parent["alternatives"]), int(parent["covered"]) - 1
        else:
            new = next(x for x in table(out, "matches") if x["item"] == item)
            total, other = int(new["alternatives"]), int(new["alternatives_hit"])
        stories.append(
            dict(
                item=item,
                book=t,
                group=dict(sections)[stage],
                rows=rows,
                chosen=admitted,
                others=other,
                possible=total,
                parent=q.get("parent"),
            )
        )
    _, sequence, original = src["BH00084"]
    values = [v[i] for i in sequence[PINIT : PINIT + 95]]
    blocks = []
    for off in range(0, 95, 19):
        options = cuts(values[off : off + 19])
        blocks.append(
            dict(
                start=off,
                choices=options,
                words=original[PINIT + off : PINIT + off + 19],
                values=values[off : off + 19],
            )
        )
    birds = []
    for length, stage in [(38, "cutshort"), (57, "cutlong"), (76, "fourth")]:
        indices = [PINIT + i for i in retained(range(4)) if i <= length]
        birds.append(audit(stage, "ar1", "main", indices))
    assert len(stories) == 345
    foldsites = {r["item"]: r for r in table(out, "fold-sites")}
    folds = {}
    for stage in ("foldshort", "foldlong"):
        for row in table(out, stage + "-key"):
            item = row["item"]
            primary = item.split("-")[0]
            s = foldsites[primary]
            shift = int(s["offset"])
            section = folds.setdefault(
                primary,
                {
                    "paragraph": int(s["paragraph"]),
                    "half": int(s["half"]),
                    "start": shift,
                    "modes": {},
                },
            )
            pos = nums(row["positions"])
            card = dict(
                positions=[x - shift for x in pos],
                words=[src[row["pin"]][2][x - 1] for x in pos],
                grade=audit(stage, item, row["arm"], pos),
            )
            section["modes"].setdefault(row["arm"], {})[stage] = card
    orders = []
    for row in table(out, "seven-options"):
        if row["bb"] != "BB00011":
            continue
        order = pairs(row["instructions"])
        pos = expand(order)
        off = int(documents["T23"]["offset"])
        grade = audit(row["study"], "T23-1", row["arm"], [off + x for x in pos])
        orders.append(
            dict(
                section=row["study"],
                gaps=[x for x, _ in order[3:]],
                indices=pos,
                grade=grade,
                natural=row["arm"] == "main",
            )
        )
    assert len(orders) == 21
    assert all(len(library["T23"]["words"]) >= max(x["indices"]) for x in orders)
    transfer = {}
    for r in table(out, "seven-paragraphs"):
        para = r["paragraph"]
        start = int(r["offset"])
        rows = {}
        for size, n in [("short", 38), ("long", 59)]:
            stage, item = (
                ("further" + size, "T23-1") if para == "27" else ("transfer" + size, r["item"])
            )
            for arm in ("main", "prose"):
                card = grades[stage][item, arm]
                pos = nums(card["positions"])
                assert len(pos) == n and min(pos) > start and max(pos) <= start + 99
                rows[size + arm] = dict(
                    indices=[x - start for x in pos], grade=audit(stage, item, arm, pos)
                )
        transfer[para] = dict(words=src["BH00199"][2][start : start + 99], rows=rows)
    opportunities = {}
    for r in table(out, "pair-audit"):
        key = r["item"] + ("-alt" if r["side"] == "alternative" else "")
        assert key not in opportunities
        m = {
            k: int(r[k] or 0)
            for k in (
                "hits",
                "forced",
                "forced_others",
                "others",
                "n",
                "left",
                "right",
                "paragraph",
                "start",
            )
        }
        assert bool(m["forced"]) == (m["left"] + m["right"] > m["n"])
        opportunities[key] = {**m, "pin": r["pin"], "chance": float(r["chance"])}
    assert len(opportunities) == 382
    for story in stories:
        if story["group"] == "opening":
            for r in story["rows"]:
                if r["mode"] in ("opening", "other"):
                    k = story["item"] + ("-alt" if r["mode"] == "other" else "")
                    proof = opportunities[k]
                    assert len(r["addresses"]) == proof["hits"]
                    if proof["forced"]:
                        assert [proof["pin"], proof["paragraph"], proof["start"]] in [
                            a[:3] for a in r["addresses"]
                        ]
    repeated = {}
    if not partial or (out / "neutral-review.csv").exists():
        for row in table(out, "neutral-review"):
            assert row["id"] not in repeated
            repeated[row["id"]] = [row["repeat1"], row["repeat2"]]
        assert len(repeated) == 208
    return dict(
        library=library,
        placement=placement_details(src, out, v, grades),
        jacob=revised_versions(src, out, partial),
        repeated=repeated,
        opportunities=opportunities,
        stories=stories,
        blocks=blocks,
        birds=birds,
        folds=folds,
        orders=orders,
        transfer=transfer,
    )


def render(raw, out, dest, partial=False):
    data = generate(raw, out, partial)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = HERE / "explore.html.in"
    html = template.read_text(encoding="utf8")
    assert html.count("DATA_GOES_HERE") == 1
    with dest.open("x", encoding="utf8") as stream:
        stream.write(html.replace("DATA_GOES_HERE", text))
    print(len(data["stories"]), "exercises and five blocks in", dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--data", type=Path, default=HERE / "data")
    parser.add_argument("--partial", action="store_true")
    opts = parser.parse_args()
    render(opts.raw, opts.data, opts.output, opts.partial)
