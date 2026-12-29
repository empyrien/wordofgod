"""Follow the ninth member of a reordered prayer into other texts.
python3 -B kathir.py RAW OUTPUT
"""
from collections import defaultdict,Counter
from pathlib import Path
import sys
from daily import comparisons,read,write,fold
from descriptions import records
from paris import raw_text

COLS=('closing_3','opening','closing_1','closing_2')
# Day indexes in the Summary, with both competing readings at litany place 9.
CENTERS={'great':(10,11,33,186,28,8,17),'many':(10,11,33,27,28,8,17),
         'plain':tuple(range(24,31))}
PREFIX=('', 'و','ف','ال','وال','فال')


def aliases(s):
    return {a+s for a in PREFIX}


def read_path(w,i,expect,mode):
    loc=[i]
    k=i
    for token in expect[1:]:
        k+=1
        if mode:
            # Optionally pass a companion, then a detached conjunction.
            if k<len(w) and (w[k] in ('الله','والله') or w[k].startswith('ال') and
                             (mode==2 or w[k].endswith(('اء','ا')))):k+=1
            if k<len(w) and w[k] in ('و','ف','ال'):k+=1
        if k>=len(w) or (w[k] not in aliases(token) if mode else w[k]!=token):return
        loc.append(k)
    return loc


def main(raw,out):
    out.mkdir(exist_ok=True,parents=True)
    refs=comparisons()
    print('two months',[(i,raw_text(raw,'BB00352')[m][k+1]) for i,m,k in [(27,2,8),(186,10,15)]])
    print('prayer minus Summary',Counter(refs['Paris'][k] for k in range(1,34))-
          Counter(refs['closing_3'][k] for k in range(1,34)))
    print('Summary minus prayer',Counter(refs['closing_3'][k] for k in range(1,34))-
          Counter(refs['Paris'][k] for k in range(1,34)))
    meta={r['pin']:r['family'] for r in read(raw/'records.csv')}
    routes=[]
    lookup=defaultdict(list)
    for direction,day in CENTERS.items():
        for name in COLS:
            for length in (3,5):
                cells=day[3-length//2:4+length//2]
                seq=tuple(refs[name][k] for k in cells)
                for mode in [0,1,2]:
                    k=(len(routes)//3)*2+mode+1 if mode<2 else 49+len(routes)//3
                    routes.append(dict(test=k,path=direction,form=name,n=length,
                                       allow=mode,words=' '.join(seq)))
                    for a in (aliases(seq[0]) if mode else [seq[0]]):
                        lookup[a].append((k,seq,mode))
    hits=[]
    for h,entries in records(raw):
        if h[:2] not in {'BH','BB'}:continue
        w=[s for _,_,s in entries]
        for i,x in enumerate(w):
            for k,seq,mode in lookup.get(x,()):
                loc=read_path(w,i,seq,mode)
                if loc:
                    hits.append(dict(test=k,id=h,family=meta[h],span=loc[-1]-i+1,
                           start=entries[i][0],at=' '.join(f'{entries[j][0]}.{entries[j][1]}' for j in loc)))
    for r in routes:
        data=[h for h in hits if h['test']==r['test']]
        r['occurrences']=len(data)
        r['families']=len({h['family'] for h in data})
        if data:print(r['test'],r['words'],[x['id'] for x in data][:12])
    assert any(t['id']=='BB00003' and t['start']==1576 for t in hits)
    for label,table in [('spellings',routes),('spellings-hits',hits)]:
        write(out/(label+'.csv'),' '.join(table[0]),table)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
