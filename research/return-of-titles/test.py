"""Read the prepared predictions, then consult the transcriptions.
python3 -B test.py RAW DOCS NEW_OUT
"""
from collections import Counter
import csv
from functools import lru_cache
import json
from pathlib import Path
import sys
from bisect import bisect_right
from forecast import K,U,HERE,read,offsets,readings,forecast
from scan import SEED,STEP,Library,sources


def hits(lib,s):
    """Return every occurrence of s, even if spaces separate words differently."""
    assert len(s)>=K
    for i in range(STEP):
        for v,k in lib.index.get(s[i:i+SEED],()):
            if k>=i and lib.text[v].startswith(s,k-i):
                yield v,k-i


def examine(lib,forms,width):
    text=''.join(forms)
    ends=offsets(forms)
    @lru_cache(maxsize=16000)
    def places(s):
        by_vol={}
        for v,k in hits(lib,s):
            by_vol.setdefault(v,[]).append(k)
        return by_vol
    for a,b,arm,j,k,equiv in readings(forms):
        x,y=ends[j],ends[k]
        start=min(ends[j-width],x-K)
        stop=max(ends[k+width],y+K)
        ia,ib=text[start:x],text[y:stop]
        left=places(ia)
        if not left:
            yield a,b,arm,j,k,equiv,0,[]
            continue
        right=places(ib)
        vols=set(left)&set(right)
        if not vols:
            yield a,b,arm,j,k,equiv,0,[]
            continue
        places_short=[]
        for v in sorted(vols):
            for at in left[v]:
                if lib.text[v].startswith(ib,at+len(ia)):
                    places_short.append((v,at+len(ia)))
        rows=[]
        if places_short:
            long_vols=sorted(v for v in vols if any(lib.text[v].startswith(text[start:stop],at) for at in left[v]))
            already=int(ia+ib in text)
            for v,pos in places_short:
                n=bisect_right(lib.bounds[v],pos)-1
                page,para=[m[n] for m in lib.pos[v]]
                rows.append([v,pos,page,para,len(ia),len(ib),len(left),len(right),
                             sum(map(len,left.values())),sum(map(len,right.values())),
                             ' '.join(map(str,long_vols)),already])
        yield a,b,arm,j,k,equiv,len(vols),rows


def controls():
    # A 42-word skip ending in the same pair, with left and right words set independently.
    import random
    r=random.Random(952019)
    def words(n):
        return [''.join(r.choices('ابتثجحخدذرزسشصضطظعغفقكلمنهوي',k=6)) for _ in range(n)]
    end=['العليم','الحكيم']
    left=words(40)+end
    mid=words(40)+end
    right=words(40)
    src=left+mid+right
    short=left+right
    def test(s,t,expected,already=False):
        lib=Library([(1,[(x,1,1) for x in t])])
        a=[row for row in examine(lib,s,20) if row[2]=='end' and row[0:2]==(42,84)]
        yes=bool(a and a[0][-1])
        assert yes==expected
        if yes:
            assert a[0][-1][0][-1]==int(already)
    test(src,short,True)
    test(src,src,False)
    test(src,short[:41]+[short[41]+short[42]]+short[43:],True)
    test(left+mid[:-1]+['الرحيم']+right,short,False)
    test(src,short[:-40]+words(40),False)
    test(src+short,short,True,True)
    test(left+mid+right+right,short,True)
    return 7


def run(lib,raw,out,width,expected):
    book={r['pin']:r for r in csv.DictReader((HERE/'forecast'/'records.csv').open())}
    counts=Counter()
    all_hits=[]
    for pin,forms in read(raw):
        if pin not in book:continue
        old=int(book[pin]['previous'])
        totals=Counter()
        for a,b,arm,j,k,eq,n,found in examine(lib,forms,width):
            totals[arm]+=1
            which=arm+('_alias' if eq else '') if arm=='shift' else arm
            for panel in ['all']+([] if old else ['outside']):
                for key in sorted({arm,which}):
                    counts[panel,key,'opportunities']+=1
                    counts[panel,key,'both']+=int(n>0)
                    counts[panel,key,'hit']+=bool(found)
                    counts[panel,key,'not_in_host']+=bool(found and not found[0][-1])
                    counts[panel,key,'both_forms']+=bool(found and found[0][-2])
            for data in found:
                all_hits.append([pin,book[pin]['family'],old,arm,a,b,j,k,k-j,eq,n,*data])
        assert totals['end']==int(book[pin]['primary']) and totals['shift']==int(book[pin]['shifted'])
    assert counts['all','end','opportunities']==expected['end']
    assert counts['all','shift','opportunities']==expected['shift']
    columns='pin family previous arm first second cut resume words equivalent common volume seam page para left right left_vols right_vols left_count right_count long_volumes also_in_host'
    U.write(out,f'hits{width}.csv',columns,all_hits)
    summary={}
    for panel,arm in sorted(set(k[:2] for k in counts)):
        group=[r for r in all_hits if (not r[2] or panel=='all') and
               (r[3]==arm or (arm=='shift_alias' and r[9]))]
        summary[panel+'_'+arm]={k:counts[panel,arm,k] for k in ('opportunities','both','hit','not_in_host','both_forms')}
        summary[panel+'_'+arm].update(rows=len(group),seams=len(set((r[11],r[12]) for r in group)),
                            families=len(set(r[1] for r in group)))
    (out/f'counts{width}.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(width,summary['outside_end'],summary['outside_shift'],flush=True)
    return summary


def main(raw,docs,out):
    if not __debug__:raise RuntimeError('Run without -O')
    print('controls passed',controls(),flush=True)
    expected=json.loads((HERE/'forecast'/'summary.json').read_text())
    actual,rows=forecast(raw)
    assert actual==expected
    prior=list(csv.reader((HERE/'forecast'/'records.csv').open()))
    assert prior[1:]==[[str(c) for c in r] for r in rows]
    lib=Library(sources(docs))
    assert {str(v):d for v,d in lib.sizes.items()}==json.loads((HERE.parent/'long-additions'/'screen'/'volumes.json').read_text())
    print('predictions and volumes verified',flush=True)
    out.mkdir()
    s=run(lib,raw,out,20,expected)
    if s['outside_end']['hit']<3:
        run(lib,raw,out,8,expected)


if __name__=='__main__':
    main(*(Path(a) for a in sys.argv[1:]))
