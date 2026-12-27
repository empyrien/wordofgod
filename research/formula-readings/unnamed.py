"""Search all three inventory panels and trace the nearest INBA 28 records.
python3 -B unnamed.py RAW PREP OUT PRIVATE
"""
import csv,sys,re
from collections import Counter,defaultdict
from pathlib import Path
from itertools import groupby,accumulate
from bisect import bisect_right
from hashlib import sha256
from unnamed_typed import letters,PRIMARY,paragraphs,stream
from physician import save

def documents(raw):
    with (raw/'forms.tsv').open()as f:
        for pin,lines in groupby((l.strip('\n').split('\t')for l in f if l.strip()),key=lambda l:l[0]):
            yield pin,[(int(i),letters(''.join(ws)))for name,i,*ws in lines if ws]
def locate(ps):
    u=''.join(p[1]for p in ps)
    ends=list(accumulate(len(v)for k,v in ps))
    def pos(n):
        j=bisect_right(ends,n)
        return str(ps[j][0])+'.'+str(n+1-(ends[j-1]if j else 0))
    return u,pos
def anchor_text(prep,out):
    docs={r['witness']:Path(r['docx'])for r in csv.DictReader((prep/'witness-manifest.tsv').open(),delimiter='\t')}
    chosen=defaultdict(list)
    reviews=list(csv.DictReader((out/'unnamed-reviewed.csv').open()))
    for r in reviews:
        if r['category']=='primary'and r['family'][0]in 'DC':chosen[r['volume']].append(r)
    catalog={}
    for v,rows in chosen.items():
        u,_,_=stream(paragraphs(docs[v]))
        for r in rows:
            a=int(r['start']);b=int(r['end'])
            assert u[a:b]==letters(r['term'])
            p=(r['family'],v,a)
            # 8 nonoverlapping 24-letter anchors around each prescribed location.
            catalog[p]=[u[a+24*i:a+24*(i+1)] for i in range(-4,4)]
    return catalog
def neighbors(raw,out,wanted):
    items=[]
    for r in csv.DictReader((raw/'catalog.csv').open()):
        for z in re.finditer(r'INBA28[:.](\d+)([abx]?)',r['Manuscripts']):
            p=int(z[1])
            if p>0:items.append((p,r['PIN'],z[0],r['Date'].split('[')[0].strip()))
    items.sort()
    i=next(j for j,row in enumerate(items)if row[1]=='BH00617')
    vicinity=items[max(0,i-20):i+21]
    base=max(0,i-20)
    assert len(vicinity)==min(20,i)+1+min(20,len(items)-i-1)
    save(out/'unnamed-adjacent.csv',[dict(relative=j+base-i,page=p,work=pin,reference=s,AH=t,
            recovered=int(pin in wanted))for j,(p,pin,s,t)in enumerate(vicinity)])
    print('INBA28 positions',len(items),i+1,'span',vicinity[0],vicinity[-1])
def main(raw,prep,out,private):
    primary=[letters(x)for x in PRIMARY]
    catalog=anchor_text(prep,out)
    pool=defaultdict(set)
    for k,grams in catalog.items():
        for i,g in enumerate(grams):pool[g].add((k,i))
    assert all(len(k)==24 for k in pool)
    starts={a[:5]for a in pool}
    counts=Counter();totals=Counter();sites=[];related=[];docs=set();excerpts=[]
    private.mkdir(exist_ok=True)
    for pin,ps in documents(raw):
        u,pos=locate(ps)
        docs.add(pin);totals[(pin[:2],bool(u))]+=1
        if not u:continue
        for j,s in enumerate(primary):
            for found in re.finditer('(?='+s+')',u):
                a=found.start();b=a+len(s)
                counts[(pin[:2],PRIMARY[j])]+=1
                context=u[max(0,a-103):b+103]
                key='U'+str(len(sites)+1001)
                sites.append(dict(id=key,work=pin,term=PRIMARY[j],position=pos(a),end=pos(b-1),
                      context=sha256(context.encode()).hexdigest()))
                excerpts.append(f'{key} {pin} {pos(a)} {u[max(0,a-77):a]} [{s}] {u[b:b+102]}')
        h=defaultdict(dict)
        for a in range(len(u)-23):
            if u[a:a+5]in starts:
                for key,num in pool.get(u[a:a+24],()):
                    h[key].setdefault(num,pos(a))
        for (f,v,a),z in h.items():
            if len(z)<2:continue
            related.append(dict(family=f,witness=v,offset=a,work=pin,anchors=len(z),
                        positions=' '.join(str(j+1)+'='+z[j]for j in sorted(z))))
    save(out/'unnamed-sites.csv',sites)
    save(out/'unnamed-overlap.csv',sorted(related,key=lambda r:(r['family'],r['witness'],r['offset'],-r['anchors'],r['work'])))
    (private/'unnamed-contexts.txt').write_text('\n'.join(excerpts)+'\n')
    print(totals,counts,len(sites),len(related))
    assert len(docs)==23212 and sum(n for (_,ok),n in totals.items()if ok)==23211
    neighbors(raw,out,docs)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
