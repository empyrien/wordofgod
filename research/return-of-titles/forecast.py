"""Predict shorter readings from the electronic records alone.
python3 -B forecast.py RAW NEW_OUT
"""
import csv
from collections import defaultdict, deque
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'long-additions'))
from scan import K, U, read, offsets


def readings(forms):
    """Return candidate pair, study arm, two exclusive word offsets, and local alias."""
    ends = defaultdict(deque)
    if len(forms)<52: return
    s = ''.join(forms)
    off = offsets(forms)

    def eligible(j,k):
        return j>=20 and k+20<len(off) and off[j]-off[j-20]>=K and off[k+20]-off[k]>=K

    for b in range(20,len(forms)-19):
        pair = tuple(forms[b-2:b])
        if len(pair[0])+len(pair[1])<8: continue
        queue = ends[pair]
        while queue and b-queue[0]>600:
            queue.popleft()
        for a in queue:
            if b-a<12: break
            if not eligible(a,b):continue
            yield a,b,'end',a,b,0
            if eligible(a-10,b-10):
                same = int(s[off[a-10]:off[a]]==s[off[b-10]:off[b]])
                yield a,b,'shift',a-10,b-10,same
        queue.append(b)


def forecast(raw):
    old = {r['pin'] for r in csv.DictReader((HERE.parent/'long-additions'/'screen'/'locations.csv').open())}
    family = {r['pin']:r['family'] for r in csv.DictReader((raw/'records.csv').open())}
    total = defaultdict(int)
    by_record = []
    digest = sha256()
    for pin,forms in read(raw):
        counts = defaultdict(int)
        lengths = offsets(forms)
        text = ''.join(forms)
        for a,b,arm,j,k,same in readings(forms):
            counts[arm]+=1
            counts['same']+=same
            total[arm]+=1
            total['equivalent_shift']+=same
            if pin not in old:total['outside_'+arm]+=1
            # Include exact prepared letters of both flanks, split and coordinates.
            line = f'{pin}\t{a}\t{b}\t{arm}\t{j}\t{k}\t{same}\t'
            line += text[lengths[j-20]:lengths[j]]+'\t'+text[lengths[k]:lengths[k+20]]+'\n'
            digest.update(line.encode())
        if counts:
            by_record.append([pin,family[pin],int(pin in old),counts['end'],counts['shift'],counts['same']])
    total.update(records=len(by_record),families=len(set(r[1] for r in by_record)),sha256=digest.hexdigest())
    return dict(total),by_record


if __name__=='__main__':
    raw,out=(Path(a) for a in sys.argv[1:])
    total,rows=forecast(raw)
    out.mkdir()
    U.write(out,'records.csv','pin family previous primary shifted equivalent',rows)
    (out/'summary.json').write_text(json.dumps(total,indent=2)+'\n')
    print(total)
