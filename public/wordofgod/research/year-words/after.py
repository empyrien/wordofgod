"""Looked at after the tests: the formula worth 1298, the phrases worth 1269. Usage: python3 after.py COLLECTION"""
import json, sys
from collections import Counter, defaultdict
from run import HERE, KNOWN, load, show, value
from streams import words_of

dated, every = load(sys.argv[1])
openings = {pin: opening for pin, opening, _ in every}
texts, formula, months = Counter(), Counter(), defaultdict(set)
for pin, year, month, _ in dated:
    if pin.startswith("BH"):
        texts[year] += 1
        if openings[pin] == KNOWN:
            formula[year] += 1
            months[year].add(month)
found = defaultdict(list)
for pin, opening, later in every:
    for phrase in later | ({opening} if opening else set()):
        found[phrase].append(pin)
sums = Counter(sum(map(value, p)) for p in found)
near = [sums[y] for y in range(1239, 1300) if y != 1269]
out = {"opening worth 1298": {y: {"texts": texts[y], "with it": formula[y], "months": len(months[y])} for y in sorted(texts) if y >= 1290},
       "worth 1269": [{"phrase": show(p), "texts": sorted(pins)[:5]} for p, pins in sorted(found.items()) if sum(map(value, p)) == 1269],
       "phrases worth each number from 1239 to 1299 except 1269": {"mean": round(sum(near) / len(near), 2), "highest": max(near), "with 12 or more": sum(x >= 12 for x in near)}}
(HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
print(json.dumps(out, ensure_ascii=False))
