"""Catalogue plan files without assuming they were executed or that a filename is a result."""

from collections import defaultdict
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
LABEL = re.compile(r"(?:^|[-_])(?:plan|protocol)(?:[-_]|$)")


def tag(p):
    return bool(LABEL.search(p.stem))


def title(plan):
    first = plan.read_text(encoding="utf-8").splitlines()[0]
    text = first[2:] if first.startswith("# ") else plan.stem
    return text.replace("|", r"\|").replace("[", r"\[").replace("]", r"\]")


def link(path):
    return f"[{path.name}](../{path.relative_to(RESEARCH).as_posix()})"


def related(plan):
    stem = LABEL.sub("-", plan.stem).strip("-")
    if not stem:
        return []
    return [
        q
        for ext in (".md", ".json", ".tsv", ".csv", ".json.gz", ".py")
        if (q := plan.with_name(stem + ext)).is_file() and q != plan
    ]


def build_plans(groups, slug):
    docs = sorted(
        p
        for p in RESEARCH.rglob("*.md")
        if HERE not in p.parents
        and not any(a.startswith(".") for a in p.relative_to(RESEARCH).parts)
    )
    plans = {p for p in docs if tag(p)}
    citing = defaultdict(set)
    for doc in docs:
        if doc in plans or doc.name in {"test-register.md", "methods.md"}:
            continue
        for href in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
            local = href.split("#", 1)[0]
            if local and ":" not in local and ("plan" in local or "protocol" in local):
                target = (doc.parent / local).resolve()
                if target in plans:
                    citing[target].add(doc)
    direct = defaultdict(set)
    for i, group in enumerate(groups, 1):
        for row in group["rows"]:
            for source in (row["evidence"], row.get("prior_source", "")):
                url = source.split("#", 1)[0]
                if "research/" in url:
                    path = url.rsplit("research/", 1)[1]
                    if path.endswith("/"):
                        path = path[:-1] + ".md"
                    direct[RESEARCH / path].add(i)
    folders = defaultdict(list)
    for plan in sorted(plans):
        folders[plan.parent.relative_to(RESEARCH).as_posix()].append(plan)
    count = sum(bool(citing[p]) for p in plans)
    out = [
        "# Where to look before repeating a study",
        "",
        "[Shortlist](README.md) · [Findings by series](map.md) · [Register](../test-register.md)",
        "",
        f"{len(plans)} Markdown files under research have **plan** or **protocol** as a separate part of the filename. Other research notes link directly to {count} of them. These are documents, not a count of experiments. One test can have several plans, or a plan can contain several questions.",
        "",
        "The middle column shows explicit local links from other Markdown documents, excluding plans and generated ledgers. Numbers in the last column link to register series whose evidence or prior source cites that plan or a document in the middle column. This checks paths, including paths from earlier revisions. It does not establish that the particular question is covered. The last column also lists files sharing the plan’s base name. A dash means no link of that kind was found. Read the evidence before treating a test as completed, omitted or replicated.",
        "",
        " · ".join(
            f"[{name} ({len(entries)})](#{slug(name)})"
            for name, entries in folders.items()
        ),
    ]
    for name, entries in folders.items():
        out.extend(
            [
                "",
                "## " + name,
                "",
                "| Plan or protocol | Linked from | Series and files with the same base name |",
                "|---|---|---|",
            ]
        )
        for p in entries:
            refs = set().union(*(direct[q] for q in {p} | citing[p]))
            siblings = [link(q) for q in related(p) if q not in citing[p]]
            files = [
                f"[{n}](../test-register.md#{slug(groups[n - 1]['title'])})"
                for n in sorted(refs)
            ] + siblings
            sources = [link(q) for q in sorted(citing[p])]
            out.append(
                f"| [{title(p)}](../{p.relative_to(RESEARCH).as_posix()}) | {' · '.join(sources) or '—'} | {' · '.join(files) or '—'} |"
            )
    return "\n".join(out) + "\n"
