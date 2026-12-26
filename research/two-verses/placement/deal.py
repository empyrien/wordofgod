"""Build three comparison files, retaining both possible half-line alignments."""
import csv
import hashlib
from pathlib import Path
import sys
import json
from collections import Counter

HERE=Path(__file__).resolve().parent
GROUPS={'first':(9,13),'second':(15,20),'third':(21,28)}

def h(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def entries(label):
    lo,hi=GROUPS[label]
    counts=Counter()
    stream=[]
    with (HERE/(label+'.tsv')).open() as f:
        for q in csv.reader(f,delimiter='\t'):
            if not q: continue
            p,r,right,left,notes=q
            p=int(p)
            counts[p]+=1
            assert lo<=p<=hi and counts[p]==int(r)
            for side,t in [('R',right),('L',left)]:
                if not t or t.strip()=='-' or (p==lo and r=='1' and side=='R'):
                    continue
                assert '\t' not in t
                stream.append((f'{p}.{r}{side}',t))
    assert set(counts)==set(range(lo,hi+1))
    return stream

def prepare(raw,out):
    query=[]
    with (raw/'forms.tsv').open() as f:
        for line in f:
            if line.startswith('BB00675\t'):
                query.append(' '.join(line.strip().split('\t')))
    assert len(query)==2
    public='\n'.join(query)+'\n'
    out.mkdir(parents=True)
    inputs={}
    for label in GROUPS:
        base=out/label
        base.mkdir()
        fragments=entries(label)
        options={x+'+'+y:a+' '+b for (x,a),(y,b) in zip(fragments,fragments[1:])}
        assert len(options)==len(fragments)-1
        options.update({'other.blessing':'وصليت في الثاني على خير خلقه محمد المبعوث بالفتح والنصر'})
        # Each shift moves one half. A separate control has a familiar opening.
        # Preserve all existing options. Never dither spelling or hide near-duplicates.
        lookup={}
        for n,k in enumerate(sorted(options,key=lambda x:h('halves/'+label+'/'+x)),1):
            lookup[f'v{n:03d}']=k
        verses=''.join(f'{i}\t{options[k]}\n' for i,k in lookup.items())
        (base/'public.txt').write_text(public)
        (base/'verses.tsv').write_text(verses)
        with (out/(label+'.tsv')).open('w') as f:
            for i,k in lookup.items():
                print(i,k,sep='\t',file=f)
        inputs[label]=dict(n=len(options),verses=h(verses),query=h(public))
    (out/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')

if __name__=='__main__':
    prepare(*map(Path,sys.argv[1:]))
