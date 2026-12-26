"""Run the lossless follow-up and compare with a direct reference implementation.

python3 -B full.py check SCANNER
python3 -B full.py scan SCANNER RAW OUT
"""
from pathlib import Path
import csv
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
import json
import random
import subprocess
import sys
import tempfile

from other import distance, index, letters


def scanner(binary,qs,rows,all_windows=False):
    # Only the letters in the queries need distinct codes. Other letters
    # always cost one when substituted for a query character.
    alphabet=sorted(set(''.join(qs)))
    assert len(alphabet)<=78
    code={c:chr(48+i) for i,c in enumerate(alphabet)}
    def encode(s):
        return ''.join(code.get(c,'~') for c in s) or '-'
    with tempfile.TemporaryFile('w+') as inp:
        for q in qs:
            print(encode(q),file=inp)
        print(file=inp)
        for label,words in rows:
            print(label,*(encode(w) for w in words),file=inp)
        inp.seek(0)
        data=subprocess.run([str(binary.resolve())]+(["--all"] if all_windows else []),stdin=inp,stdout=subprocess.PIPE,
                            text=True,check=True).stdout
    result={}
    for row in data.splitlines():
        k,i,u,v,e,m=row.split()
        key=(k,int(i),int(u),int(v)) if all_windows else (k,int(i))
        assert key not in result
        result[key]=tuple(map(int,[u,v,e,m]))
    return result


def brute(qs,rows):
    results={}
    for label,tokens in rows:
        for i,q in enumerate(qs):
            best=None
            for u in range(len(tokens)):
                t=''
                for v in range(u,len(tokens)):
                    t+=tokens[v]
                    if 4*len(t)<3*len(q):continue
                    if 3*len(t)>4*len(q):break
                    e,m=distance(q,t),max(len(t),len(q))
                    if 4*e<=m:
                        item=Fraction(e,m),e,u+1,v+1,m
                        if best is None or item<best: best=item
            if best:
                _,e,u,v,m=best
                results[label,i]=u,v,e,m
    return results


def check(binary):
    gen=random.Random(462975)
    pool=list(index()[1].values())
    stats=Counter()
    for t in range(20):
        q=[''.join(pool[i]) for i in gen.sample(range(len(pool)),6)]
        if t==0:
            q=['ا'*32,'ا'*35,'ب'*56,'اب'*27,'اااب'*13,'با'*21]
        panel=[]
        for i,s in enumerate(q):
            m=len(s)
            for kind in ('same','sub','add','drop','over','neg'):
                z=list(s)
                n=m//4+int(kind=='over')
                if kind=='sub' or kind=='over':
                    for a in gen.sample(range(m),n):z[a]='?'
                elif kind=='add':
                    for _ in range(m//3):z.insert(gen.randrange(len(z)+1),'?')
                elif kind=='drop':
                    for _ in range(n):z.pop(gen.randrange(len(z)))
                elif kind=='neg':z.reverse()
                k=sorted(gen.sample(range(1,len(z)),4))
                z=''.join(z)
                parts=[z[a:b] for a,b in zip([0]+k,k+[len(z)])]
                panel.append((str(i)+kind,['و','']+parts+['ا']))
        actual=scanner(binary,q,panel)
        want=brute(q,panel)
        assert actual==want,(t,set(want.items())^set(actual.items()))
        stats['comparisons']+=len(panel)*len(q)
        stats['passing']+=len(want)
    print(stats)


def scan(binary,raw,out):
    strings=index()[1]
    keys=list(strings)
    qs=[''.join(strings[k]) for k in keys]
    stats=Counter()
    control=[]
    def rows():
        for row in csv.reader((raw/'forms.tsv').open(),delimiter='\t',quoting=csv.QUOTE_NONE):
            if len(row)<3: continue
            pin,n,*w=row
            stats['paragraphs']+=1
            stats['words']+=len(w)
            record=(pin+'.'+n,list(map(letters,w)))
            if pin=='BB00675':control.append(record)
            yield record
    data=scanner(binary,qs,rows())
    assert stats['words']==8260110
    assert len(control)==2
    found={k:v for k,v in data.items() if k[0].startswith('BB00675.')}
    assert found==brute(qs,control)
    stats['direct_control_comparisons']=len(qs)*len(control)
    meta={r['pin']:r for r in csv.DictReader((raw/'records.csv').open())}
    matches=[]
    together=defaultdict(list)
    stats.update('input_'+z[0] for z in keys)
    for (k,i),(u,v,e,m) in data.items():
        pin,p=k.split('.')
        p=int(p)
        r=meta[pin]
        label,version,j,where=keys[i]
        stats['hits_'+label]+=1
        together[pin,p,label].append((version,j,u,v))
        matches.append([pin,p,label,version,j,u,v,e,m,where,r['family'],r['lang'],r['panel']])
    overlaps=[]
    for (pin,p,label),listing in sorted(together.items()):
        for (a,i,u,v),(b,j,x,y) in combinations(sorted(listing),2):
            if a==b:continue
            shared=min(v,y)-max(u,x)+1
            if shared*2>=min(v-u+1,y-x+1):
                overlaps.append([pin,p,label,a,i,u,v,b,j,x,y,shared])
    out.mkdir()
    for name,head,records in [
        ('matches','pin paragraph arm version cell word_start word_end edits length location family lang panel',sorted(matches)),
        ('overlap','pin paragraph arm version_A cell_A start_A end_A version_B cell_B start_B end_B shared',overlaps)
    ]:
        with (out/(name+'.csv')).open('x') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(head.split())
            w.writerows(records)
    (out/'counts.json').write_text(json.dumps(stats,sort_keys=True,indent=2)+'\n')
    print(stats,len(overlaps))

if __name__=='__main__':
    {'scan':scan,'check':check}[sys.argv[1]](*map(Path,sys.argv[2:]))
