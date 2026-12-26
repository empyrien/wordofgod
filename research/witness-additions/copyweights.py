"""Match held-out bodies by their flanking context. Is conventional abjad robust to variation?
python3 -B copyweights.py SCAN REFRAIN_RESULTS OUTPUT
"""
from collections import Counter, defaultdict
import csv
import gzip
from itertools import groupby
import io
import json
from pathlib import Path
import random
import sys

import numpy as np

from gather_sites import read,write,letters
from refrains import ABJAD, SEED, distance, marks, ordered, private_text, units

CHARS = [letters(c) for c in ABJAD]
VALUES = [ABJAD[c] for c in ABJAD]
CODES = {c:i for i,c in enumerate(CHARS)}
RES = 999
assert len(CODES)==len(VALUES)


def count(text):
    c = Counter(private_text(text))
    assert set(c)<=set(CHARS)
    return [c[x] for x in CHARS]


def frequency_order(v):
    return sorted(range(len(CHARS)),key=lambda i:(-v[i],i))


def calibration(prep,path,out):
    markers = {r['pin']:r for r in read(path/'markers.csv')}
    exclude = {r['family'] for r in markers.values()}|{'BH00729'}
    target = {(r['pin'],r['volume']):r for r in read(path/'pairs.csv') if r['accept']=='1'}
    previous = read(path/'values.csv')
    which = {r['pin'] for r in previous}
    fixed = {}
    prevalence = np.zeros(len(CHARS),dtype=np.int64)
    seq = {}
    for line in (prep/'records.tsv').open():
        h,f,txt=line.rstrip('\n').split('\t')
        if f in exclude:
            prevalence += count(txt.replace(' ',''))
        if h in which:
            i = int(markers[h]['offset'])
            s=txt.replace(' ','')
            k=s[i:i+8]
            seq[h]=(k,units(s,list(marks(s,k)))[1])
    for line in (prep/'witnesses.tsv').open():
        v,_,txt=line.rstrip('\n').split('\t')
        for h,z in groupby((a for a in previous if a['volume']==v),key=lambda a:a['pin']):
            k,xs=seq[h]
            s=txt.replace(' ','')
            p,ys=units(s,list(marks(s,k)))
            r = target[h,v]
            start = p.index(int(r['start']))
            fixed[h]=[(xs[int(row['record_interval'])],ys[start+int(row['companion_interval_within_run'])]) for row in z]
    assert set(fixed)==which and sum(map(len,fixed.values()))==len(previous)
    changes = np.zeros(len(CHARS),dtype=np.int64)
    for h,pairs in fixed.items():
        for a,b in pairs:
            assert a!=b and 10*distance(a,b)<=3*max(len(a),len(b))
            changes += np.abs(np.array(count(a))-count(b))
    learned = [0]*len(CHARS)
    for i,w in zip(frequency_order(changes),sorted(VALUES)):
        learned[i] = w
    rows = [dict(letter=c,inventory=int(prevalence[i]),change=int(changes[i]),abjad=VALUES[i],learned=learned[i]) for i,c in enumerate(CHARS)]
    write(out/'calibration.csv','letter inventory change abjad learned',rows)
    return exclude,prevalence,changes,learned


def selected(prep,exclude):
    anchors = set()
    windows = {}
    for line in (prep/'records.tsv').open():
        h,f,txt=line.rstrip('\n').split('\t')
        if f in exclude:
            continue
        words=txt.split()
        eligible = []
        for u in range(0,len(words)-38,39):
            left = ''.join(words[u:u+10])[-18:]
            right = ''.join(words[u+29:u+39])[:18]
            if len(left)!=18 or len(right)!=18 or left==right:
                continue
            body = ''.join(words[u+10:u+29])
            eligible.append((u+10,left,right,body))
        if len(eligible)>=6:
            for _,a,b,_ in eligible:
                anchors.update((a,b))
            windows[h] = f,eligible
    chosen = {}
    counts = Counter(records_with_six=len(windows),windows=sum(len(rows) for f,rows in windows.values()))
    for line in (prep/'witnesses.tsv').open():
        v,_,txt=line.rstrip('\n').split('\t')
        s=txt.replace(' ','')
        at={}
        for i in range(len(s)-17):
            k=s[i:i+18]
            if k in anchors:
                at[k] = -1 if k in at else i
        for h,(f,w) in windows.items():
            valid=[]
            for t,a,b,x in w:
                i,j=at.get(a,-1),at.get(b,-1)
                if i<0 or j<=i+18:
                    continue
                i+=18
                if 10*abs(j-i-len(x))>3*max(j-i,len(x)):
                    continue
                y=s[i:j]
                edits=distance(x,y)
                if 10*edits<=3*max(len(x),len(y)):
                    valid.append((t,i,edits,x,y))
            if len(valid)<6:
                continue
            counts['six_pairs']+=1
            if not ordered([(t,i) for t,i,*_ in valid]):
                counts['inverted']+=1
                continue
            key=(len(valid),-int(v))
            if h not in chosen or key>chosen[h][0]:
                chosen[h]=(key,f,v,valid)
    return chosen,counts


def write_positions(out,chosen,counts):
    with (out/'positions.csv.gz').open('wb') as buf, gzip.GzipFile(fileobj=buf,mode='wb',filename='',mtime=0) as stream, io.TextIOWrapper(stream,encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['pin','family','volume','inventory_word','companion_letter','edits','letters_a','letters_b'])
        for h,(_,fam,v,valid) in sorted(chosen.items()):
            for a,b,d,x,y in valid:
                w.writerow([h,fam,v,a,b,d,len(x),len(y)])
    counts.update(records=len(chosen),units=sum(len(r[3]) for r in chosen.values()),
                  differing=sum(int(t[2]>0) for *_,rows in chosen.values() for t in rows))
    return dict(counts)


def assignments(prevalence,changes,learned):
    freq = frequency_order(prevalence)
    unpinned = frequency_order(changes)[6:]
    rows = [VALUES,learned]
    for s,groups in enumerate([[list(range(len(VALUES)))],
                                [freq[i:i+4] for i in range(0,len(freq),4)],
                                [unpinned]]):
        rng = random.Random(SEED+s)
        for j in range(RES):
            w = list(VALUES)
            for group in groups:
                for k,h in zip(group,rng.sample(group,len(group))):
                    w[k]=VALUES[h]
            rows.append(w)
    return np.asarray(rows,dtype=np.int32).T.copy()


def holm(p):
    out=[None]*len(p)
    lower=0.
    for i,j in enumerate(sorted(range(len(p)),key=lambda j:p[j])):
        out[j]=lower=max(lower,min(1.,(len(p)-i)*p[j]))
    return out


def prob(x):
    return [
        (1+int((z>=x[0]-1e-12).sum()))/(RES+1) for z in np.split(x[2:],3)]


def diagnostics(x):
    raw = prob(x)
    return dict(abjad=float(x[0]),calibrated=float(x[1]),
                average=[float(z.mean()) for z in np.split(x[2:],3)],
                raw_p=raw,holm=holm(raw))


def edit_credit(s,texts,identity,d,bound):
    # A character edit changes at most two letter counts.
    n=1
    for j in np.flatnonzero(bound<=2*d):
        if j==identity or abs(len(s)-len(texts[j]))>d:
            continue
        score=distance(s,texts[j])
        if score<d:
            return 0.
        if score==d:
            n+=1
    return 1/n


def near(delta,i):
    low = delta.min(axis=0)
    wins = delta==low
    return wins[i]/wins.sum(axis=0)


def study(chosen,wts,changes,out):
    aggregate={}
    particulars=[]
    n=wts.shape[1]
    for pin,(_,family,v,units_here) in sorted(chosen.items()):
        active = [i for i,(_,_,d,x,y) in enumerate(units_here) if d]
        if not active:
            continue
        a = [x for *_,x,y in units_here]
        b = [y for *_,x,y in units_here]
        cts,dts = [np.asarray([count(x) for x in line],dtype=np.int32) for line in (a,b)]
        av,bv = cts@wts, dts@wts
        ax,bx = cts.sum(axis=1), dts.sum(axis=1)
        collected = np.zeros((3,n))
        static = np.zeros(5)
        edits = np.zeros(len(CHARS),dtype=np.int64)
        for i in active:
            _,_,d,x,y=units_here[i]
            diff = abs(cts[i]-dts)
            edits += diff[i]
            fx = edit_credit(x,b,i,d,diff.sum(axis=1))
            fy = edit_credit(y,a,i,d,abs(dts[i]-cts).sum(axis=1))
            lens=abs(ax[i]-bx)
            tied=np.flatnonzero(lens==lens.min())
            rx=near(lens,i)
            ry=near(abs(bx[i]-ax),i)
            # The full table shares one conventional column and one learned column.
            delta=abs(av[i]-bv)
            collected[0] += near(delta,i)
            collected[1] += near(abs(bv[i]-av),i)
            if len(tied)>1:
                static[4]+=1
            if i in tied:
                collected[2]+=near(delta[tied],int(np.where(tied==i)[0][0]))
            static[:4]+=[fx,fy,rx,ry]
        static/=len(active)
        collected/=len(active)
        aggregate[pin]=(family,v,len(units_here),len(active),edits,static,collected)
        particulars.append(dict(pin=pin, family=family,volume=v,options=len(a),n=len(active),
                                text=round(float(static[0]),8),length=round(float(static[2]),8),
                                abjad=round(float(collected[0,0]),8),learned=round(float(collected[0,1]),8),
                                reverse=round(float(collected[1,0]),8),length_then_value=round(float(collected[2,0]),8)))
    write(out/'scores.csv','pin family volume options n text length abjad learned reverse length_then_value',particulars)
    results={}
    for name in ['BH+BB','BH','BB','AB']:
        pool=defaultdict(list)
        movements=np.zeros(len(CHARS),dtype=np.int64)
        for pin,r in aggregate.items():
            if pin[:2] in name.split('+'):
                pool[r[0]].append(r)
                movements+=r[4]
        if not pool:
            results[name]={}
            continue
        static,values=[np.mean([np.mean([r[i] for r in rs],axis=0) for rs in pool.values()],axis=0) for i in (5,6)]
        focus=frequency_order(changes)[:6]
        results[name]=dict(families=len(pool),records=sum(map(len,pool.values())),
                           intervals=sum(r[3] for rs in pool.values() for r in rs),
                           volumes=len({r[1] for rs in pool.values() for r in rs}),
                           candidates_per_record=sum(r[2] for rs in pool.values() for r in rs)/sum(map(len,pool.values())),
                           net_changes=int(movements.sum()),six_share=float(movements[focus].sum()/movements.sum()),
                           forward_edit=float(static[0]),reverse_edit=float(static[1]),
                           forward_length=float(static[2]),reverse_length=float(static[3]),length_tied=float(static[4]),
                           forward=diagnostics(values[0]),reverse=diagnostics(values[1]),
                           length_then_value=diagnostics(values[2]))
    return results


def overlap(prep,path,exclude,chosen):
    earlier_volumes={r['volume'] for r in read(path/'values.csv')}
    pool=defaultdict(list)
    for h,(_,fam,v,group) in chosen.items():
        assert fam not in exclude
        for j,(_,_,d,s,y) in enumerate(group):
            if d and h[:2] in ('BH','BB'):
                assert len(s)>=18
                pool[s[:18]].append((s,h,j,fam,v))
    covered=set()
    for line in (prep/'records.tsv').open():
        h,f,txt=line.rstrip('\n').split('\t')
        if f not in exclude:
            continue
        s=txt.replace(' ','')
        for z in range(len(s)-17):
            for x,pin,j,_,_ in pool.get(s[z:z+18],()):
                if s.startswith(x,z):
                    covered.add((pin,j))
    all_units=[r for rs in pool.values() for r in rs]
    c=Counter(r[0] for r in all_units)
    vols={r[-1] for r in all_units}
    return dict(earlier_volumes=len(earlier_volumes),test_volumes=len(vols),
                overlap_volumes=len(vols & earlier_volumes),test_queries=len(all_units),
                occurrences_in_excluded_texts=len(covered),unique_strings=len(c),
                multiple_occurrences=sum(n for n in c.values() if n>1))


def main(scan,prior,out):
    out.mkdir(parents=True,exist_ok=True)
    prep=scan/'prep'
    exclude,prevalence,changes,learned=calibration(prep,prior,out)
    chosen,counts=selected(prep,exclude)
    findings=write_positions(out,chosen,counts)
    print(findings,flush=True)
    wts=assignments(prevalence,changes,learned)
    result=study(chosen,wts,changes,out)
    full=dict(screen=findings,excluded_families=len(exclude),overlap=overlap(prep,prior,exclude,chosen),results=result)
    (out/'results.json').write_text(json.dumps(full,indent=2)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
