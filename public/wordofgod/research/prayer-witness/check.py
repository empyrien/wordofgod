"""Compare manual INBA 1 marker readings with pinned PI text. Run from site root."""
from pathlib import Path
import sys

research = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(research / p) for p in ("partial-inventory", "order")]
from inventory import records, paragraphs, normalize
from lists import marked

scans = [
    ("70R", "ب"), ("70L", "سم"), ("71R", "ا"), ("71L", "ل"),
    ("72R", "ل"), ("72L", "ه"), ("73R", "ا"), ("73L", "ل"),
    ("74R", "ا"), ("74L", "م"), ("75R", "نع"), ("75L", "ا"),
    ("76R", "ل"), ("76L", "ا"), ("77R", "ق"), ("77L", "د"), ("78R", "س"),
]
_, meta, raw = next(records(Path(sys.argv[1]), "BB00070"))
print(meta["Manuscripts"])
ps = paragraphs(raw)
hits = [(n, m) for n, p in enumerate(ps, 1) if (m := marked(normalize(p).split()))]
assert [n for n, _ in hits] == list(range(2, 39, 2))
assert sum(len(group) for _, group in scans) == len(hits)
for (scan, letter), (n, hit) in zip([(s, c) for s, group in scans for c in group], hits):
    print(scan, letter, n, hit["marker"], hit["spelling"], ps[n-2])
    assert hit["letter"] == letter
