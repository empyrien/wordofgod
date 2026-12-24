"""Audit the first reader responses without a model or any input corpus."""
import csv
from pathlib import Path
from collections import Counter
from tempfile import TemporaryDirectory
import json
from rehearsal import tasks,emit,h

D=Path(__file__).resolve().parent
status=json.loads((D/"rehearsal-answers/canopy.json").read_text())
expected={}
with TemporaryDirectory() as tmp:
    f=Path(tmp)/"x"
    emit(f)
    for p in f.iterdir():
        assert p.read_bytes()==(D/"rehearsal"/p.name).read_bytes()
summ=Counter()
for row in tasks():
    name=row["role"]
    seal=status[name]
    assert seal["additional_tools"]==0 and seal["card"]==row["hash"]
    raw=(D/"rehearsal-answers"/("canopy-"+name+".txt")).read_text()
    assert h(raw)==seal["reply"]
    verdict,span,gloss,reason=raw.splitlines()
    assert gloss and reason
    summ[row["lang"],row["order"],verdict,span]+=1
    expected[name]=True
assert set(status)==set(expected)
for k,n in sorted(summ.items()):
    print(*k,n)
