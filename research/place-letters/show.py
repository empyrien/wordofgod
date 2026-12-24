"""Print every place letter of one author, or of given texts, in context.

python3 show.py COLLECTION BB            all places of the Báb
python3 show.py COLLECTION BH00001 ...   places in these texts
"""
import sys
from pathlib import Path
from towns import load, plain, surname
from inventory import paragraphs
import common as K
want = sys.argv[2:]
for pin, row, w, c in load(Path(sys.argv[1])):
    if pin in want or pin[:2] in want:
        print(f"\n{pin} {row['Title'][:50]} | to {row['Recipient']!r} | place {row['Place']!r} | towns {sorted(plain(w))}")
        for i, l in c:
            print(f"  [{l}] " + " ".join(w[max(0, i - 14):i + 18]))
