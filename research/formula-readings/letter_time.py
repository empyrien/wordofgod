"""Check exact endpoints, prior placements and closing adverbs in every recorded frame.
python3 -B letter_time.py RAW OUT
"""
from pathlib import Path
from collections import Counter,defaultdict
from bisect import bisect_right
import csv,sys
from abd import alphabet,records,save

def main(raw,out):
    with (out/'abd-frames.csv').open()as f:
        frames={r['id']:r for r in csv.DictReader(f)}
    with (out/'abd-repeats.csv').open()as f:
        repeats=list(csv.DictReader(f))
    by=defaultdict(list)
    for i,r in frames.items():
        if r['unit']=='1' and r['conjunction']!='none':by[r['work']].append(r)
    _,lex=alphabet(raw)
    close=[];checks=[]
    for pin,fam,lang,b,w in records(raw,('BB','BH','AB')):
        if pin not in by:continue
        words=[lex[j] for j in w]
        for r in by[pin]:
            i,j=int(r['start'])-1,int(r['last'])
            p=int(r['paragraph'])-1
            assert p==bisect_right(b,i)==bisect_right(b,j-1)
            a,c=r['first'],r['last_term']
            earlier=words[max(0 if not p else b[p-1],i-64):i]
            # Independent check from lists in reverse reading order.
            if a==c:kind='same'
            elif a not in earlier or c not in earlier:kind='absent'
            else:
                m=earlier[::-1].index(a);n=earlier[::-1].index(c)
                kind='eligible'if m>n else 'reversed'
                assert (i-m,i-n)==(int(r['a']),int(r['c']))
            assert r['status']==kind
            cand=words[j:b[p]]
            d=2 if cand[:2]==['و','حين']else 1 if cand[:1]==['وحين']else 0
            if d:
                close.append(dict(id=r['id'],work=pin,family=fam,paragraph=p+1,position=i+1,
                      first_endpoint=words[i+1],second_endpoint=words[j-1],then=cand[d]if len(cand)>d else '',
                      direction=r['direction'],both=kind))
    for tag in ('BB','BH','AB','all'):
        rows=[r for rr in by.values() for r in rr if tag=='all'or r['panel']==tag]
        k={r['id']for r in rows}
        y=Counter(r['status']for r in rows)
        for mode in ('paragraph','wider','trim','wider_trim'):
            z=[r for r in repeats if r['id']in k and r['mode']==mode]
            if mode=='paragraph':
                assert {r['id']for r in z}=={r['id']for r in rows if r['status'] in ('eligible','reversed')}
            checks.append(dict(panel=tag,mode=mode,frames=len(rows),same_raw=y['same'],absent_raw=y['absent'],
                     reversed=sum(r['status']=='reversed'for r in z),eligible=sum(r['status']=='eligible'for r in z),
                     hits=' '.join(r['id'] for r in z if r['status']=='eligible'),
                     with_when=sum(r['id'] in k for r in close)))
    save(out/'time-frames.csv',close)
    save(out/'time-counts.csv',checks)
    print('time',len(close),checks[-1])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
