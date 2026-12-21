"""Render the full experiment register as a readable index in the repository."""
import argparse
from collections import Counter
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research"
SOURCE = ROOT / "public" / "wordofgod" / "test-register.json"


def evidence_link(url):
    if url.startswith("https://"):
        return url
    if not url.startswith("research/"):
        raise ValueError(f"Unrecognized evidence URL: {url}")
    path = url.removeprefix("research/")
    if path.endswith("/"):
        path = path.rstrip("/") + ".md"
    if not (RESEARCH / path).is_file():
        raise ValueError(f"Missing evidence: {path}")
    return path


def render(name, lines, check):
    path = RESEARCH / name
    content = ("\n".join(lines) + "\n").encode("utf-8")
    if check:
        if not path.is_file() or path.read_bytes() != content:
            raise SystemExit(f"Rebuild {name} with python3 scripts/build_register.py")
    else:
        path.write_bytes(content)


def build_methods(groups, taxonomy, check=False):
    methods = taxonomy["methods"]
    assessments = taxonomy["assessments"]
    by_method = {key: [] for key in methods}
    for group in groups:
        for row in group["rows"]:
            method = row.get("method")
            status = row.get("assessment")
            if method not in methods or status not in assessments:
                raise ValueError(f"Missing or unknown method or assessment for {row['test']}")
            for key in ("outcome", "observation", "significance", "statistic", "evidence"):
                if not row[key].strip():
                    raise ValueError(f"Missing {key} for {row['test']}")
            if status == "fixed-miss" and not row.get("scope", "").strip():
                raise ValueError(f"Exact miss needs the tested inputs and scope: {row['test']}")
            by_method[method].append(row)

    total = sum(len(rows) for rows in by_method.values())
    lines = [
        "# Which methods have been tested?", "",
        f"The register covers {total} distinct questions or screening decisions in {len(methods)} method families. "
        "Each row below counts one entry once, by its main method. Read the cited experiment for its witness, "
        "prediction and controls. A missed prediction applies only to the specified rule and inputs. "
        "An unlisted method is unassessed here.", "",
        "| Method | " + " | ".join(v["label"] for v in assessments.values()) + " |",
        "| --- |" + " ---: |" * len(assessments),
    ]
    for key, method in methods.items():
        counts = Counter(row["assessment"] for row in by_method[key])
        lines.append("| " + method["name"] + " | " + " | ".join(str(counts[s]) for s in assessments) + " |")
    lines.extend(["", "## How to read a result", ""])
    for info in assessments.values():
        lines.append(f'- **{info["label"]}.** {info["definition"]}')
    lines.extend([
        "", "The [experiment data](https://github.com/empyrien/wordofgod/blob/research/order-clues/public/wordofgod/test-register.json) give each test’s "
        "method, assessment, statistic and prior attribution. The [classification key](method-families.json) "
        "gives the status definitions and conditions for a fresh test. The [earlier handoff](handoff-review.md) "
        "keeps the original campaign identifiers and distinguishes saved notebook outputs from reported runs.",
    ])
    status_order = {key: i for i, key in enumerate(assessments)}
    for key, method in methods.items():
        if not method["retest_when"].strip():
            raise ValueError(f"Missing retest condition for {key}")
        lines.extend(["", "## " + method["name"], "", "**When to revisit.** " + method["retest_when"]])
        for row in sorted(by_method[key], key=lambda r: status_order[r["assessment"]]):
            label = assessments[row["assessment"]]["label"]
            link = evidence_link(row["evidence"])
            detail = row.get("scope") or row["observation"]
            if row["assessment"] == "no-support":
                detail += f' {row["significance"]}. {row["statistic"]}'
            lines.extend(["", f'- **{label}.** [{row["test"]}]({link}) {row["outcome"]}. {detail}'])
    render("methods.md", lines, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on stale output without writing files")
    check = parser.parse_args().check
    groups = json.loads(SOURCE.read_text(encoding="utf-8"))
    taxonomy = json.loads((RESEARCH / "method-families.json").read_text(encoding="utf-8"))
    build_methods(groups, taxonomy, check)
    lines = [
        "# Experiment register", "",
        "Before starting another test, check its source, outcome, statistical result and prior status below. "
        "The [JSON register](../public/wordofgod/test-register.json) contains the same entries. "
        "The [method ledger](methods.md) groups comparable attempts and records when to revisit each approach. See the [open questions](frontiers.md) and [reproduction instructions](Reproduce.md) to continue the work.",
    ]
    for group in groups:
        lines.extend(["", "## " + group["title"]])
        if group.get("note"):
            lines.extend(["", group["note"]])
        for row in group["rows"]:
            prior = row["attribution"]
            if "prior_source" in row:
                prior += f' [{row["prior_link_text"]}]({evidence_link(row["prior_source"])})'
            lines.extend([
                "", f'### [{row["test"]}]({evidence_link(row["evidence"])})', "",
                f'- **{row["outcome"]}.** {row["observation"]}',
                f'- **Statistical significance** · {row["significance"]}. {row["statistic"]}',
                f'- **Previously known?** {row["prior"]}. {prior}',
            ])
    render("test-register.md", lines, check)
    action = "Verified" if check else "Rendered"
    print(f"{action} {sum(len(group['rows']) for group in groups)} repository register entries.")


if __name__ == "__main__":
    main()
