"""Render the full experiment register as a readable index in the repository."""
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


def main():
    groups = json.loads(SOURCE.read_text(encoding="utf-8"))
    lines = [
        "# Experiment register", "",
        "Before starting another test, check its source, outcome, statistical result and prior status below. "
        "The [JSON register](../public/wordofgod/test-register.json) contains the same entries. "
        "See the [open questions](frontiers.md) and [reproduction instructions](Reproduce.md) to continue the work.",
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
    (RESEARCH / "test-register.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Rendered {sum(len(group['rows']) for group in groups)} repository register entries.")


if __name__ == "__main__":
    main()
