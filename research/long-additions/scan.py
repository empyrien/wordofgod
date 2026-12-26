"""Find words present in a manuscript transcription between connected pieces of a record.
python3 -B scan.py RAW DOCUMENTS NEW_OUT  (only positions, counts and source hashes are written)
"""
from array import array
from bisect import bisect_left as bl, bisect_right as br
from collections import Counter, defaultdict
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'manuscript-extension'))
from extend import units as U
from variants import words as typed_words

K=24
SEED=18
STEP=K-SEED+1


def read(raw):
    for p,lines in itertools.groupby((r.rstrip().split('\t') for r in (raw/'forms.tsv').open() if r.strip()),
                                     key=lambda r:r[0]):
        yield p,[v for _,_,*ws in lines for w in ws if (v:=U.letters(w))]


def sources(docs):
    files={}
    for d in ('epistle-context','manuscript-extension'):
        for r in csv.DictReader((HERE.parent/d/'sources.tsv').open(),delimiter='\t'):
            m=re.fullmatch(r'(?:typed|ms)([0-9]+)\.docx?',r['name'])
            if m:
                v=int(m[1])
                old=files.setdefault(v,(r['name'],r['sha256']))
                assert old==(r['name'],r['sha256'])
    assert len(files)==33
    for v,(name,sha) in sorted(files.items()):
        path=docs/name
        if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
            raise ValueError('Different source '+name)
        yield v,typed_words(path.with_suffix('.docx'))


def offsets(forms):
    return array('I',itertools.accumulate(map(len,forms),initial=0))


class Library:
    """Every run >=24 letters contains at least one indexed 18-letter seed."""
    def __init__(self,vols):
        self.text={}
        self.bounds={}
        self.pos={}
        self.sizes={}
        self.index={}
        for v,words in vols:
            forms=[x for x,n,k in words]
            t=''.join(forms)
            self.text[v]=t
            self.bounds[v]=offsets(forms)
            self.pos[v]=(array('I',(n for x,n,k in words)),array('I',(k for x,n,k in words)))
            self.sizes[v]={'letters':len(t),'words':len(forms),'sha256':hashlib.sha256(t.encode()).hexdigest()}
            for i in range(0,len(t)-SEED+1,STEP):
                self.index.setdefault(t[i:i+SEED],[]).append((v,i))

    def flanks(self,s,ends):
        # Do not revisit seeds that extend a preceding indexed match.
        for i in range(len(s)-SEED+1):
            for v,k in self.index.get(s[i:i+SEED],()):
                t=self.text[v]
                if i>=STEP and k>=STEP and s[i-STEP:i]==t[k-STEP:k]:
                    continue
                a=i
                while a>0 and a>i-k and s[a-1]==t[k-i+a-1]:
                    a-=1
                b=i+SEED
                while b<len(s) and b+k-i<len(t) and s[b]==t[k-i+b]:
                    b+=1
                if b-a>=K and br(ends,b)-1-bl(ends,a)>=20:
                    yield v,(a,b,k-i)

    def leads(self,forms):
        s=''.join(forms)
        ends=offsets(forms)
        hits=defaultdict(list)
        for v,r in self.flanks(s,ends):
            hits[v].append(r)
        for v,runs in hits.items():
            spans=sorted(set(runs))
            bounds=self.bounds[v]
            for a,b,j in spans:
                # The left 20 words determine the earliest possible seam.
                early=ends[bl(ends,a)+20]
                for c,d,k in spans:
                    if d<=b or c<a or k<=j:
                        continue
                    late=ends[br(ends,d)-1-20]
                    if early>late:
                        continue
                    if b<c:
                        missed=bl(ends,c)-br(ends,b)+1
                        if missed>2:
                            continue
                        pairs=[(b,c)]
                    else:
                        low,high=max(c,early),min(b,late)
                        if low>high:
                            continue
                        missed=0
                        cuts=set(ends[bl(ends,low):br(ends,high)])|{low,high}
                        pairs=[(p,p) for p in sorted(cuts)]
                    choices=[]
                    for p,q in pairs:
                        if p-a<K or d-q<K:
                            continue
                        x,y=p+j,q+k
                        lo,hi=bl(bounds,x),br(bounds,y)-1
                        if 12<=hi-lo<=600:
                            choices.append((int(x==bounds[lo])+int(y==bounds[hi]),hi-lo,
                                            int(p in ends[bl(ends,p):bl(ends,p)+1]),-p,p,q,x,y,lo,hi))
                    if choices:
                        _,_,_,_,p,q,x,y,lo,hi=max(choices)
                        yield dict(v=v,left=a,right=d,split1=p,split2=q,skip=missed,first=x,stop=y,
                                   wa=lo,wb=hi,added=hi-lo,choices=len(choices),
                                   page1=self.pos[v][0][lo],page2=self.pos[v][0][hi-1],
                                   para1=self.pos[v][1][lo],para2=self.pos[v][1][hi-1],
                                   partial=int(x!=bounds[lo])+int(y!=bounds[hi]))


def fixture():
    rng=random.Random(96443)
    def fresh(n):
        return [''.join(rng.choices('ابتثجحخدذرزسشصضطظعغفقكلمنهوي',k=5)) for _ in range(n)]
    cases=[]
    for n in (80,360):
        base=fresh(n)
        at=n//2
        for m in (0,12,24,60,200):
            cases.append((f'plant_{n}_{m}',base,base[:at]+fresh(m)+base[at:],bool(m)))
    left=fresh(42)
    right=fresh(42)
    more=fresh(24)
    a,b=left+right,left+more+right
    cases.extend([('new_ending',a,a+more,False),('reversal',a,right+more+left,False),
        ('spacing',a,[''.join(a[i:i+2]) for i in range(0,len(a),2)],False),
        ('changed_letter',a,left[:-1]+[fresh(1)[0]]+right,False),
        ('note',a,b,True),('moved',a+more,b,True),
        ('repeated',a,left+left+right,True)])
    rows=[]
    for kind,src,target,expect in cases:
        lib=Library([(1,[(s,1,1) for s in target])])
        new=[r for r in lib.leads(src) if r['skip']==0]
        assert bool(new)==expect,(kind,new)
        if kind.startswith('plant_') and expect:
            assert int(kind.split('_')[-1]) in {r['added'] for r in new}
        c=U.Query('artificial','artificial',1,1,2,len(src),0,'',''.join(src),'')
        old=list(U.matches([c],U.edge_seeds([c]),''.join(target)))
        rows.append([kind,len(src),len(target),int(any(r[-1] for r in old)),int(bool(new)),
                     ' '.join(map(str,sorted(set(r['added'] for r in new))))])
    return rows

def main(raw,docs,out,provider=sources):
    if not __debug__:
        raise ValueError('run without -O')
    rows=fixture()
    out.mkdir()
    U.write(out,'artificial.csv','case source_words copy_words old_screen new_screen inserted_lengths',rows)
    print('controls passed',flush=True)
    lib=Library(provider(docs))
    (out/'volumes.json').write_text(json.dumps(lib.sizes,indent=2)+'\n')
    print('volumes loaded',len(lib.text),flush=True)
    records=Counter()
    words=Counter()
    table=[]
    processed=set()
    for p,t in read(raw):
        assert p not in processed,p
        processed.add(p)
        records[p[:2]]+=1
        words[p[:2]]+=len(t)
        if len(t)>=40:
            table.extend(dict(pin=p,**r) for r in lib.leads(t))
        if len(processed)%2000==0:
            print('processed',len(processed),len(table),flush=True)
    fields='pin v left right split1 split2 skip first stop wa wb added choices page1 page2 para1 para2 partial'
    U.write(out,'locations.csv',fields,([r[k] for k in fields.split()] for r in table))
    totals=dict(records=records,words=words,total=len(table),primary=sum(r['skip']==0 for r in table),
                volumes=len(lib.text),transcription_words=sum(d['words'] for d in lib.sizes.values()))
    (out/'summary.json').write_text(json.dumps(totals,indent=2)+'\n')
    print(totals)


if __name__=='__main__':
    if sys.argv[1:]==['--check']:
        for row in fixture():print(*row)
    else:
        main(*(Path(x) for x in sys.argv[1:]))
