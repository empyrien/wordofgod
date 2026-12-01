"""Render the public test register into the landing page for readers without JavaScript."""
from html import escape
import json
from pathlib import Path


SITE = Path(__file__).resolve().parents[1] / "public" / "wordofgod"
HEADERS = ("What was tried", "Result", "Statistically significant?", "Previously known?")
START = "<!-- research-register:start -->"
END = "<!-- research-register:end -->"


def render_table(group):
    columns = "".join(f'<th scope="col" role="columnheader">{h}</th>' for h in HEADERS)
    lines = ['<div class="result-table-wrap"><table class="result-table" role="table">',
             f'<caption class="sr-only">{escape(group["title"])}</caption>',
             f'<thead role="rowgroup"><tr role="row">{columns}</tr></thead>',
             '<tbody role="rowgroup">']
    for row in group["rows"]:
        link = escape(row["evidence"], quote=True)
        lines.append(f'<tr role="row"><th scope="row" role="rowheader"><a href="{link}">{escape(row["test"])}</a></th>')
        fields = (("outcome", "observation"), ("significance", "statistic"), ("prior", "attribution"))
        for label, (value, explanation) in zip(HEADERS[1:], fields):
            style = ' class="outcome"' if value == "outcome" else ""
            citation = ""
            if value == "prior" and "prior_source" in row:
                source = escape(row["prior_source"], quote=True)
                citation = f' <a href="{source}">{escape(row["prior_link_text"])}</a>'
            lines.append(f'<td role="cell" data-label="{label}"><strong{style}>{escape(row[value])}</strong>'
                         f'<span>{escape(row[explanation])}{citation}</span></td>')
        lines.append('</tr>')
    lines.append('</tbody></table></div>')
    return "\n".join(lines)


def main():
    groups = json.loads((SITE / "test-register.json").read_text(encoding="utf-8"))
    parts = [render_table(groups[0])]
    parts.append('<p class="register-key">A statistical result uses the threshold stated for that test '
                 '(usually .05). A manuscript count or an explicit calculation can be checked directly. '
                 '“Prior status unverified” means the archive has yet to establish who first reported the result.</p>')
    for group in groups[1:]:
        parts.append(f'<details class="more-results"><summary>{escape(group["title"])} ({len(group["rows"])})</summary>')
        if "note" in group:
            parts.append(f'<p class="register-key">{escape(group["note"])}</p>')
        parts.extend([render_table(group), '</details>'])
    page = SITE / "index.html"
    source = page.read_text(encoding="utf-8")
    if source.count(START) != 1 or source.count(END) != 1:
        raise ValueError("Landing page must contain one pair of test register markers.")
    before, marked = source.split(START)
    _, after = marked.split(END)
    page.write_text(before + START + "\n" + "\n".join(parts) + "\n      " + END + after, encoding="utf-8")
    print(f"Rendered {sum(len(group['rows']) for group in groups)} test register entries.")


if __name__ == "__main__":
    main()
