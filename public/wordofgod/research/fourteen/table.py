"""Compare the stated construction with every printed number and name value."""
import argparse
from collections import Counter
from pathlib import Path
import re
import json
import sys

sys.dont_write_bytecode = True
from counts import arithmetic, abjad, records, paragraphs, HERE, SNAPSHOT


def compute(folder):
    original = HERE.parent / "abjad-weights"
    table = json.loads((original/"table.json").read_text(encoding="utf8"))["rows"]
    cells = json.loads((original/"name-results.json").read_text(encoding="utf8"))["cells"]
    base = [28,58]+[r["digit_sum"] for r in arithmetic()["table"]["المستغيث"]["rows"]]
    counts = Counter()
    columns = [Counter() for _ in base]
    detailed = []
    for cell in cells:
        row, col = cell["row"], cell["column"]
        n, w = cell["printed"], cell["prediction"]
        assert n == table[row-1][col-1]
        expected = row*base[col-1]
        label = ("all" if expected==n==w else "name_and_number" if w==n
                 else "product_and_name" if expected==w else "product_and_number"
                 if expected==n else "all_different")
        counts[label] += 1
        columns[col-1][label] += 1
        detailed.append(dict(row=row, column=col, number=n, name_value=w, product=expected,
                             difference=n-expected, match=label))
    # Exploratory scan of EVERY contiguous span of nonzero residuals. Each row
    # must have evidence from one or both fields for the same signed deviation.
    runs = []
    for col in range(1,12):
        series = [d for d in detailed if d["column"]==col]
        assert [t["row"] for t in series]==list(range(1,20))
        for mode in ("number", "name_value", "either", "both"):
            active = {}
            for i in range(1,21):
                offsets = set()
                if i<=19:
                    r = series[i-1]
                    x,y = r["difference"],r["name_value"]-r["product"]
                    offsets = ({"number":{x},"name_value":{y},"either":{x,y},
                                "both":{x} if x==y else set()}[mode]) - {0}
                for v in sorted(set(active)-offsets):
                    start = active.pop(v)
                    runs.append(dict(column=col, mode=mode, offset=v, start=start, end=i-1, length=i-start))
                for v in offsets:
                    active.setdefault(v,i)
    # BB00005 PI prints the final six numerals in reverse column order.
    # Row ten lacks the second block. Leave all missing digits unidentified.
    pi = []
    for _,_,raw in records(folder,"BB00005"):
        for row,p in enumerate(paragraphs(raw)[1508:1527],1):
            digits = list(map(int,re.findall(r"\d+",p)))
            assert len(digits)==(5 if row==10 else 11)
            pi.append(dict(row=row, paragraph=1508+row, column_7=digits[-2] if len(digits)==11 else None,
                           first_five_reversed=digits[:5][::-1] if row==1 else None))
    assert len(pi)==19
    return dict(commit=SNAPSHOT["commit"], base=base, totals=counts, by_column=columns,
                original_product_matches=sum(t["number"]==t["row"]*table[0][t["column"]-1] for t in detailed),
                reconstructed_matches=sum(t["number"]==t["product"] for t in detailed),
                PI_examples=pi, last_entry={k:abjad(k) for k in ("هو","بهاج","المستغيث","هوالمستغيث")},
                runs=sorted(runs,key=lambda t:(-t["length"],t["mode"],t["column"],t["start"],t["offset"])),
                cells=detailed)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    a.out.write_text(json.dumps(compute(a.collection), ensure_ascii=False, separators=(",",":"))+"\n",encoding="utf8")
