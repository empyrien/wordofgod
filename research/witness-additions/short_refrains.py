"""Test the half-interval cutoff on short recurrences.

python3 -B short_refrains.py PRIVATE_PREP OUTPUT [PRIVATE_NOTES [WITHIN]]
"""
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path
import json
import random
import sys

from gather_sites import HERE, read, write
from refrains import (WIDTH, Matcher, all_volumes, distance, gaps, marker, mutual, ordered,
                      private_text, units, verify)


def shorter(prep):
    blocked = {'BH00729'} | {r['family'] for r in read(HERE/'refrains/markers.csv')}
    for r in read(HERE/'audit/sites.csv'):
        blocked.update(r['families'].split('|'))
    q = {}
    by_mark = defaultdict(list)
    for row in (prep/'records.tsv').open():
        pin, family, line = row.rstrip('\n').split('\t')
        if pin[:2] not in ('BH','BB') or pin in blocked or family in blocked:
            continue
        s = line.replace(' ','')
        choice = marker(s,5,8)
        if choice:
            usable,p,k = choice
            q[pin] = family,usable,p,k,s
            by_mark[k].append(pin)
    return q,by_mark


def score(x,k,brief):
    full = k.join(x)
    reduced = x[0]+k+x[2]
    n = len(full)-len(reduced)
    keep = distance(brief,full)
    drop = distance(brief,reduced)
    return dict(size=n,delta=len(full)-len(brief),keep=keep,drop=drop,
                predict=int(2*(keep-drop)>n),length_only=int(2*(len(full)-len(brief))>n))


def local(s,starts,seq,i,n,k):
    pieces = seq[i:i+n]
    assert len(pieces)==n and i>=0
    raw = s[starts[i]:starts[i+n-1]+len(pieces[-1])]
    return pieces,raw == k.join(pieces)


def calibration(key,pairs,x,y,k):
    for (i,j),(a,b),(c,d) in zip(pairs,pairs[1:],pairs[2:]):
        if not (i+2==a+1==c and j+2==b+1==d):
            continue
        longer,one = local(*x,i,3,k)
        other,two = local(*y,j,3,k)
        if not one or not two:
            continue
        edit = ('b' if k[0]=='a' else 'a')+k[1:]
        for variant,middle in (('omit',''),('one_letter',other[1]+edit)):
            short = other[0]+k+middle+other[2]
            yield dict(**key,inventory=a,companion=b,case=variant,**score(longer,k,short))
        return


def collect(prep,out,notes,matcher):
    q,by_mark = shorter(prep)
    write(out/'markers.csv','pin family offset marker_count usable',[
        dict(pin=h,family=f,offset=p[0],marker_count=len(p),usable=n)
        for h,(f,n,p,k,s) in q.items()])
    coords = defaultdict(list)
    for r in read(prep/'coordinates.tsv'):
        coords[r['witness']].append((int(r['word_offset']),int(r['page']),int(r['paragraph'])))
    counts = defaultdict(Counter)
    rng = random.Random(261226)
    for pin in q:
        counts[pin[:2]]['records']+=1
    pairs_log, controls, calls = [],[],[]
    for v,starts,t,k,p in all_volumes(prep,by_mark,4):
        yp,ys = units(t,p)
        y = t,yp,ys
        for pin in by_mark[k]:
            family,_,xx,_,s = q[pin]
            xp,xs = units(s,xx)
            x = s,xp,xs
            total = counts[pin[:2]]
            total['tested']+=1
            pairs = mutual(matcher(xs,ys))
            if len(pairs)<3 or 2*(pairs[-1][0]+1-pairs[0][0])<=len(xs):
                continue
            total['coverage']+=1
            key = dict(pin=pin,family=family,volume=v)
            shuffled = list(range(len(ys)))
            rng.shuffle(shuffled)
            sham = ordered([(i,shuffled[j]) for i,j in pairs])
            total['shuffled']+=int(sham)
            keep = ordered(pairs)
            pairs_log.append(dict(**key,x=len(xs),y=len(ys),matches=len(pairs),
                                  ordered=int(keep),shuffled=int(sham)))
            if not keep:
                continue
            total['ordered']+=1
            controls.extend(calibration(key,pairs,x,y,k))
            for side,u,z in gaps(pairs):
                total['raw']+=1
                lx,sx = (x,y) if side=='record' else (y,x)
                longer,one = local(*lx,u-1,3,k)
                shorter_,two = local(*sx,z,2,k)
                if not (one and two):
                    continue
                total['kept']+=1
                brief = k.join(shorter_)
                stats = score(longer,k,brief)
                total['predicted']+=stats['predict']
                rec = xp[u] if side=='record' else xp[z]+len(xs[z])
                pos = yp[u] if side=='companion' else yp[z]+len(ys[z])
                word = bisect_right(starts,pos)-1
                ind = bisect_right(coords[v],(word,10**8,10**8))-1
                _,page,para = coords[v][ind] if ind>=0 else (0,0,0)
                calls.append((dict(**key,only=side,**stats,record_char=rec,witness_char=pos,
                                    word=word,page=page,para=para),
                              k,brief,k.join(longer)))
    write(out/'pairs.csv','pin family volume x y matches ordered shuffled',pairs_log)
    metric = 'size delta keep drop predict length_only'
    write(out/'controls.csv','pin family volume inventory companion case '+metric,controls)
    for a in controls:
        count = counts[a['pin'][:2]]
        count[a['case']]+=1
        count[a['case']+'_correct']+=int(a['predict']==int(a['case']=='omit'))
        count[a['case']+'_len_correct']+=int(a['length_only']==int(a['case']=='omit'))
    calls.sort(key=lambda z:(z[0]['pin'],int(z[0]['volume']),z[0]['witness_char']))
    for i,(row,k,brief,full) in enumerate(calls,1):
        row['call']=i
        if notes:
            print(i,row['pin'],row['volume'],row['page'],row['word'],row['only'],
                  private_text(k),file=notes)
            print(private_text(brief),file=notes)
            print(private_text(full),file=notes)
    write(out/'calls.csv','call pin family volume only '+metric+' record_char witness_char word page para',
          [row for row,*_ in calls])
    report = json.dumps(counts,indent=2,sort_keys=True)
    (out/'counts.json').write_text(report+'\n')
    print(report)


def fixture():
    assert marker('12345678'+'abcdefg'*8,5,8) is None
    assert marker('qwertyui'+('1'*19+'qwertyui')*4,5,8)[2]=='qwertyui'
    assert not marker(('abcdefgh'+'J'*22)*10,5,8)
    for n in (1,4,11):
        assert score(['ab','b'*n,'cd'],'x','abxcd')['predict']==1
        assert score(['ab','b'*n,'cd'],'x','abx'+'b'*n+'vcd')['predict']==0


if __name__=='__main__':
    from contextlib import nullcontext
    fixture()
    arg = list(map(Path,sys.argv[1:]))
    prep,out = arg[:2]
    out.mkdir(exist_ok=True,parents=True)
    matcher = Matcher(arg[3] if len(arg)>3 else None)
    try:
        verify(matcher)
        with (arg[2].open('w') if len(arg)>2 else nullcontext()) as notes:
            collect(prep,out,notes,matcher)
    finally:
        matcher.close()
