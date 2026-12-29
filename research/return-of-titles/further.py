"""Transfer the two existing procedures to the preselected further volumes.
python3 -B further.py RAW PREVIOUS_DOCS FURTHER_DOCS NEW_OUT
"""
import csv
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
from forecast import HERE, forecast, read, U
from test import controls, examine
import compare
import scan


def extra(docs):
    files=list(csv.DictReader((HERE/'catalogue25f.tsv').open(),delimiter='\t'))
    assert {int(r['volume']) for r in files}=={71,34,48,73,97,8,37,91,67,58,14,53,40,98,64,69}
    for r in sorted(files,key=lambda r:int(r['volume'])):
        doc=docs/r['name']
        assert hashlib.sha256(doc.read_bytes()).hexdigest()==r['sha256']
        yield int(r['volume']),scan.typed_words(doc.with_suffix('.docx'))


def group(rows):
    # Only overlap within a given host, volume and comparison arm.
    groups=[]
    for i,r in enumerate(rows):
        n=i+1
        for j,other in enumerate(rows[:i]):
            if r[0]!=other[0] or r[2]!=other[2] or r[8]!=other[8]:
                continue
            if abs(r[9]-other[9])<=40 and abs(r[3]-other[3])<=5 and abs(r[4]-other[4])<=5:
                n=min(n,groups[j])
        groups.append(n)
    return groups


def reverse(raw,docs,out):
    expected=json.loads((HERE/'forecast'/'summary.json').read_text())
    value,by=forecast(raw)
    assert value==expected
    book={p:family for p,family,*rest in by}
    lib=scan.Library(extra(docs))
    out.mkdir()
    (out/'volumes.json').write_text(json.dumps(lib.sizes,indent=2)+'\n')
    print('new volumes',len(lib.sizes),sum(x['words'] for x in lib.sizes.values()),flush=True)
    counts=Counter()
    rows=[]
    for p,forms in read(raw):
        if p not in book:continue
        for a,b,arm,j,k,eq,n,hits in examine(lib,forms,20):
            counts[p[:2],arm,'opportunities']+=1
            counts[p[:2],arm,'both']+=bool(n)
            counts[p[:2],arm,'hit']+=bool(hits)
            counts[p[:2],arm,'equivalent']+=eq
            for h in hits:
                rows.append([p,book[p],arm,j,k,k-j,eq,n,*h])
    classes=group(rows)
    summary=[]
    for author in ('AB','BB','BH'):
        for arm in ('end','shift'):
            selected=[(g,r) for g,r in zip(classes,rows) if r[0].startswith(author) and r[2]==arm]
            summary.append([author,arm,*[counts[author,arm,k] for k in ('opportunities','equivalent','both','hit')],
                len(selected),len(set(g for g,r in selected)),len(set(r[1] for g,r in selected))])
    for arm in ['end','shift']:
        assert sum(r[2] for r in summary if r[1]==arm)==expected[arm]
    fields='site pin family arm cut resume words equivalent common volume seam page para left right left_vols right_vols left_count right_count long_volumes also_in_host'
    U.write(out,'hits.csv',fields,([g,*r] for g,r in zip(classes,rows)))
    U.write(out,'counts.csv','author arm opportunities equivalent both hit rows sites families',summary)
    print(summary,flush=True)


def main(raw,old,docs,out):
    if not __debug__:raise ValueError('Use Python without -O')
    controls()
    out.mkdir()
    reverse(raw,docs,out/'reverse')
    scan.main(raw,docs,out/'forward',extra)
    assert (out/'forward'/'volumes.json').read_bytes()==(out/'reverse'/'volumes.json').read_bytes()
    def combined(path):
        yield from scan.sources(old)
        yield from extra(path)
    compare.main(raw,docs,out/'forward',out/'comparison',extra,combined)


if __name__=='__main__':
    main(*(Path(a) for a in sys.argv[1:]))
