"""Print whole paragraphs: python3 show.py COLLECTION PIN FIRST LAST"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "partial-inventory"))
from inventory import paragraphs, records
folder, pin, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
for p, _, raw in records(Path(folder), pin[:2]):
    if p == pin:
        for n, para in enumerate(paragraphs(raw), 1):
            if a <= n <= b:
                print(n, para, "\n")
