"""Join reviewed one-line summaries to the register and check local links."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

from plans import build_plans

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_register import evidence_link, SOURCE  # noqa: E402


TOPICS = {
    "Letters": "Where do letters and recurring words carry an order?",
    "Instructions": "What does a passage explicitly tell a reader to do?",
    "Counts": "Which arithmetic and tables can we reconstruct?",
    "Witnesses": "What do related works, copies and page layouts settle?",
    "Tools": "How well do the tests recognize real or planted text?",
    "Limits": "Which attractive routes weakened or stopped?",
}


def slug(title):
    return re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def build(groups, notes, taxonomy):
    rows = [row for g in groups for row in g["rows"]]
    by_title = {n["series"]: n for n in notes}
    titles = [g["title"] for g in groups]
    check(len(notes) == len(by_title), "Duplicate series note")
    check(len(titles) == len(set(map(slug, titles))), "Duplicate register heading")
    check(
        set(titles) == set(by_title),
        f"Series need review: {set(titles) ^ set(by_title)}",
    )
    counts = Counter(r["assessment"] for r in rows)
    check(set(counts) <= set(taxonomy["assessments"]), "Unknown assessment")
    out = [
        "# One finding from every research series",
        "",
        "[Ranked summary](README.md) · [Study plans](plans.md) · [All tests](../test-register.md) · [When to revisit a method](../methods.md) · [Machine-readable summaries](series.json)",
        "",
        f"**{len(groups)} series · {len(rows):,} records · {len(set(r['method'] for r in rows))} method families.** Each line highlights one lesson. The series number links to every test in that series. The last link opens the specific evidence for the takeaway.",
        "",
        "These counts include controls, inherited reports, repeated measurements and eligibility checks. An observation can be a known reading or a planted example. Dividing the observations by the total would give a misleading success rate.",
        "",
        "| Register assessment | Records |",
        "|---|---:|",
    ]
    for key, value in taxonomy["assessments"].items():
        out.append(f"| {value['label']} | {counts[key]} |")
    tables = {k: [] for k in TOPICS}
    for i, g in enumerate(groups, 1):
        title = g["title"]
        note = by_title[title]
        check(note["topic"] in TOPICS, title)
        check(len(g["rows"]) == note["reviewed"], "New or removed rows in " + title)
        selected = [
            (j, row)
            for j, row in enumerate(g["rows"], 1)
            if row["test"] == note["test"]
        ]
        check(len(selected) == 1, "Review selection in " + title)
        j, row = selected[0]
        href = evidence_link(row["evidence"])
        if not href.startswith("https://"):
            href = "../" + href
        text = note["takeaway"]
        check(text.strip() and "|" not in text, "Bad summary in " + title)
        tables[note["topic"]].append(
            f"| [{i}](../test-register.md#{slug(title)}) | {len(g['rows'])} | {text} | [{i}.{j}]({href}) |"
        )
    for k, label in TOPICS.items():
        out.extend(
            [
                "",
                "## " + label,
                "",
                "| Series | Records | Takeaway | Study |",
                "|---:|---:|---|---:|",
                *tables[k],
            ]
        )
    out.extend(
        [
            "",
            "## Scope and updates",
            "",
            "This map covers the register on this revision. [Work on other branches](review.md) is separate until reconciled. The six headings are a reading guide. The formal classifications remain in the method ledger.",
            "",
            "Review the entry in [series.json](series.json) when adding or revising a series. Cite the exact test title, enter the number of records reviewed and write one takeaway. Run `python3 research/landscape/build.py` from the repository root after rebuilding the register. Use `--check` to detect missing reviews, changed row counts, outdated output and broken local links.",
            "",
        ]
    )
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    groups = json.loads(SOURCE.read_text(encoding="utf-8"))
    notes = json.loads((HERE / "series.json").read_text(encoding="utf-8"))
    taxonomy = json.loads(
        (HERE.parent / "method-families.json").read_text(encoding="utf-8")
    )
    for name, text in (
        ("map.md", build(groups, notes, taxonomy)),
        ("plans.md", build_plans(groups, slug)),
    ):
        path = HERE / name
        if args.check:
            check(text == path.read_text(encoding="utf-8"), "Rebuild " + name)
        else:
            path.write_text(text, encoding="utf-8")
    register = (HERE.parent / "test-register.md").read_text(encoding="utf-8")
    check(
        re.findall("^## (.+)$", register, re.M) == [g["title"] for g in groups],
        "Rebuild register",
    )
    for md in HERE.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf-8")):
            dest = link.split("#", 1)[0]
            if dest and not dest.startswith("https://"):
                check((HERE / dest).is_file(), f"{md.name}: {link}")
    print(
        f"Verified {len(groups)} reviewed series and {sum(len(g['rows']) for g in groups)} register entries."
    )


if __name__ == "__main__":
    main()
