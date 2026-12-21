"""Rebuild or check the miniature data table embedded in the offline guide."""

import json
import re
from equal import HERE, annotate, grids
from passages import value
from pathlib import Path
import sys


def payload(base):
    cells = annotate(base)[0]
    data = grids(cells)
    rows = []
    for cell in cells:
        r, c = cell["figure"], cell["column"]
        word = cell["word"] or ""
        pi, amt = data["pi_mixed"][r, c]
        vals = [value(letter) for letter in word]
        assert (sum(vals) if word else None) == amt
        rows.append([word, vals, pi, data["interleaved"][r, c][0]])
    return [rows[i : i + 11] for i in range(0, 209, 11)]


def populate(base, update=False):
    page = HERE / "figures.html"
    data = json.dumps(payload(base), ensure_ascii=False, separators=(",", ":"))
    assert "<" not in data
    html = page.read_text()
    start = '<script type="application/json" id="source">'
    assert html.count(start) == 1
    embedded = re.sub(
        re.escape(start) + r".*?</script>",
        lambda _: start + data + "</script>",
        html,
        count=1,
    )
    if update:
        page.write_text(embedded)
    else:
        assert html == embedded, "Run viewer.py PI_PATH --update to refresh data"
    return True


if __name__ == "__main__":
    populate(Path(sys.argv[1]), "--update" in sys.argv)
