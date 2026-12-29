"""Find whole indexed works inside other works without consulting quotation markers.
python3 -B find.py RAW NEW_OUT
"""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'manuscript-units'))
import units as U


def read(raw):
    rec={r['pin']:r for r in csv.DictReader((raw/'records.csv').open()) if re.fullmatch('BH[0-9]+',r['pin'])}
    catalog = {r['PIN']:r for r in csv.DictReader((raw/'catalog.csv').open(encoding='utf-8-sig'))}
    shelves,_=U.list_witnesses(catalog)
    pages=defaultdict(set)
    for (shelf,kind),entries in shelves.items():
        v=re.fullmatch('INBA([0-9]{2,3})',shelf)
        if not v or kind!='page':
            continue
        vol=int(v[1])
        for (page,*rest),p,ref,end,part in entries:
            if p in rec and not part:
                pages[vol].add((page,p))
    words=defaultdict(list)
    for line in (raw/'forms.tsv').open():
        if line.partition('\t')[0] not in rec:
            continue
        pin,n,*w=line.split()
        words[pin].extend(map(U.letters,w))
    return rec,pages,words


def digest(*args):
    return sha256(('|'.join(['order25',*map(str,args)])).encode()).hexdigest()


def locate(items,edges,host,s,limits):
    lo,hi=limits
    done=set()
    for k,a,b in U.aligned_regions(s,items,edges):
        c=items[k]
        t=c.text
        if c.pin==host or 88*len(t)>100*(hi-lo) or b<=lo or a>=hi:
            continue
        d,end=U.least(t,s[a:b])
        stop=a+end
        if stop>hi or d*100>12*len(t):
            continue
        rev,length=U.least(t[::-1],s[a:stop][::-1])
        assert rev==d
        start=stop-length
        if start<lo or (k,start,stop) in done:
            continue
        done.add((k,start,stop))
        runs=list(U.index_runs(t,U.K)(s[start:stop]))
        covered=U.chain(runs)
        if covered*10>=7*len(t) and any(i<50 for i,j,n in runs) and any(i+n>len(t)-50 for i,j,n in runs):
            yield c.pin,start,stop,d,covered


def main(raw,out):
    U.check()
    rec,pages,words=read(raw)
    blocked={rec[p]['family'] for p in ['BH00013','BH00022']}
    bypin=defaultdict(set)
    for v,bins in pages.items():
        for n,p in bins:
            bypin[p].add((v,n))
    items=[U.Query(p,rec[p]['family'],0,0,0,len(words[p]),0,'',''.join(words[p]),'')
           for p in sorted(bypin) if len(words[p])>=60]
    edges=U.edge_seeds(items)
    short={c.pin:c.text for c in items}
    table=[]; groups=[]
    for h,ws in sorted(words.items()):
        if len(ws)<120:
            continue
        seq=''.join(ws)
        bounds = (len(''.join(ws[:30])),len(seq)-len(''.join(ws[-30:])))
        found=list(locate(items,edges,h,seq,bounds))
        chosen=[]
        for p,a,b,d,c in sorted(found,key=lambda row:(-len(short[row[0]]),row[3],row[0],row[1])):
            use=all((a>=z or b<=j) and r!=p and short[r]!=short[p] for r,j,z in chosen)
            if use:
                chosen.append((p,a,b))
            table.append([h,rec[h]['family'],p,len(short[p]),a,b,d,c,int(use)])
        shelves=defaultdict(list)
        for p,a,b in sorted(chosen,key=lambda x:x[1]):
            for v,n in sorted(bypin[p]):
                shelves[v].append((p,n,a))
        for v,places in sorted(shelves.items()):
            count=Counter(n for p,n,a in places)
            kept={}
            for p,n,a in places:
                if count[n]==1:
                    kept.setdefault(p,(n,a))
            if len(kept)<2:
                continue
            panel='discovery' if v in {19,28,32,41} or rec[h]['family'] in blocked else 'related' if v==26 else 'new'
            slopes=[k[0] for k in kept.values()]
            direction='up' if sorted(slopes)==slopes else 'down' if sorted(slopes,reverse=True)==slopes else 'mixed'
            groups.append([panel,h,rec[h]['family'],v,len(kept),direction,' '.join(kept),' '.join(map(str,slopes))])
    out.mkdir()
    U.write(out,'blocks.csv','report family block letters start stop edits covered retained',table)
    U.write(out,'groups.csv','panel report family volume blocks direction items pages',groups)
    totals=dict(indexed_works=len(bypin),qualified_short_works=len(items),reports_scanned=sum(len(w)>=120 for w in words.values()),
                embedded=len(table),retained=sum(r[-1] for r in table),shelves=len(pages),panels={})
    for panel in ['new','discovery','related']:
        a=[r for r in groups if r[0]==panel]
        totals['panels'][panel]=dict(multiple=len(a),families=len(set(r[2] for r in a)),directions=dict(Counter(r[5] for r in a)),
                                     triples=sum(r[4]>=3 for r in a),families_with_triples=len(set(r[2] for r in a if r[4]>=3)))
    (out/'summary.json').write_text(json.dumps(totals,indent=2)+'\n')
    print(totals)


if __name__=='__main__':
    main(*(Path(x) for x in sys.argv[1:]))
