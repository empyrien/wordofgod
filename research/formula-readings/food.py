"""A reading of the ends of the Throne Verse, and the order of its three glosses.
python3 -B food.py RAW QURAN OUT PRIVATE
"""
import json,sys
from pathlib import Path
from itertools import groupby
from functools import cache
from hashlib import sha256
from collections import Counter,defaultdict
from unspaced import clean,write

START='الله لا اله الا هو الحي القيوم'.split()
END='وهو العلي العظيم'.split()
NAMES=['اذن','اجل','كتاب']
KURSI='اية الكرسي'.split()
@cache
def mark(x):
    if x.startswith('و'):x=x[1:]
    if x.startswith('ال'):x=x[2:]
    return str(5+NAMES.index(x)) if x in NAMES else ''

def edges(a):
    first=[];last=[];named=[]
    for i,x in enumerate(a):
        if x=='الله' and a[i:i+len(START)]==START:first.append(i)
        if x=='وهو'and a[i:i+3]==END:last.append((i,i+3))
        if x=='و' and a[i+1:i+4]==['هو']+END[1:]:last.append((i,i+4))
        if x in ('اية','ايه')and a[i+1:i+2]==KURSI[1:]:named.append(i)
    return first,last,named

def stages(a):
    seen=[]
    hits=[]
    for k,w in enumerate(a):
        if not (x:=mark(w)):continue
        seen=[(i,t)for i,t in seen if i+11>=k]
        if x=='7':
            for j,(start,left) in enumerate(seen):
                for middle,right in seen[j+1:]:
                    if left+right in ('56','65'):
                        hits.append((start,middle,k,left+right+x))
        seen.append((k,x))
    return hits

def eligible(hits):
    hits=sorted(hits)
    for j,(a,b,c,o) in enumerate(hits):
        for i,k,l,p in hits[j+1:]:
            if i>c+101:break
            if i>c and p!=o:yield a,b,c,o,i,k,l,p

def tests():
    z='الاجل و الاذن و الكتاب فاقرء اية الكرسي و هو العلي العظيم ثم لمقام الاذن و لمقام الاجل و لمقام الكتاب'.split()
    assert edges(z)==([],[ (8,12) ],[6])
    assert list(eligible(stages(z)))==[(0,2,4,'657',14,17,20,'567')]
    assert len(stages('اذن اجل x x x x x x x x x كتاب'.split()))==1
    assert len(stages('اذن اجل x x x x x x x x x x كتاب'.split()))==0

def books(raw,prefixes=('BH','BB')):
    assert sha256((raw/'forms.tsv').read_bytes()).hexdigest()=='b6629eee412452b48af66984b2614ed89eeb96bb9cf98182b3f5d6499ba1e4d0'
    with (raw/'forms.tsv').open()as f:
        for pin,lines in groupby(f,key=lambda r:r[:7]):
            if pin[:2] not in prefixes:continue
            text=[];ptr=[]
            for line in lines:
                _,p,*w=line.rstrip('\n').split('\t')
                for i,q in enumerate(w,1):
                    if (word:=norm(q)):
                        text.append(word);ptr.append((int(p),i))
            yield pin,text,ptr

norm=cache(clean)
def main(raw,quran,out,tmp):
    tests()
    q=json.loads(quran.read_bytes())
    assert sha256(quran.read_bytes()).hexdigest()=='d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4'
    refs=[]
    for ch in q:
        for v in ch['verses']:
            w=[y for t in v['text'].split()if (y:=norm(t))]
            a,b,_=edges(w)
            if a or b:
                refs.append(dict(surah=ch['id'],verse=v['id'],opening=int(0 in a),
                                 closing=int(any(j==len(w) for i,j in b)),words=len(w)))
    assert next(r for r in refs if r['surah']==2 and r['verse']==255)['closing']==1
    keys=[];windows=[];switches=[];all_orders=[];snips=[]
    def loc(i):return '.'.join(map(str,ptr[i]))
    for pin,w,ptr in books(raw):
        first,last,named=edges(w)
        matches=[(i,j,t) for i in first for j,t in last if i+7<=j and t-i<=400]
        triples=stages(w)
        changed=list(eligible(triples))
        keys.append(dict(work=pin,start=len(first),close=len(last),both=len(matches),title=len(named),
                     ordered=sum(d=='567'for a,b,c,d in triples),
                     exchanged=sum(d=='657'for a,b,c,d in triples),changes=len(changed)))
        for i,j,k,type_ in triples:
            all_orders.append(dict(work=pin,first=loc(i),second=loc(j),third=loc(k),order=type_))
        for label,occ in [('opening',[(i,i+7)for i in first]),('closing',last),
                          ('title',[(i,i+2)for i in named])]:
            for i,t in occ:
                after=''.join(map(mark,w[t:t+100]))
                prior=''.join(map(mark,w[max(i-100,0):i]))
                z=set('567')<=set(after)
                windows.append(dict(work=pin,kind=label,start=loc(i),end=loc(t-1),
                                   words_before=prior,words_after=after,check=int(z),
                                   paired=int(any((i==a and label=='opening')or(i==b and label=='closing')
                                                  for a,b,c in matches))))
                if z:snips.append([pin,label,loc(i),' '.join(w[max(0,i-30):t+100])])
        for a,b,c,r,i,j,k,s in changed:
            switches.append(dict(work=pin,start=loc(a),stop=loc(c),order=r,
                                 next_start=loc(i),next_stop=loc(k),next_order=s,
                                 gap=i-c-1,close=int(any(c<x<i for x,y in last))))
            snips.append([pin,'changed',loc(a),' '.join(w[max(0,a-16):k+17])])
    # BH03642 and BH04284 have zero paragraphs and no rows in forms.tsv.
    assert len(keys)==len({r['work'] for r in keys})==12310
    write(out/'food-verse.csv',refs)
    write(out/'food-anchors.csv',windows)
    write(out/'food-order.csv',all_orders)
    write(out/'food-changes.csv',switches)
    selected=[]
    for p in ['BB','BH','BB00247','BH00267']:
        sub=[r for r in keys if r['work'].startswith(p)]
        stats=dict(scope=p,works=len(sub))
        for col in ('start','close','both','title','ordered','exchanged','changes'):
            stats[col]=sum(t[col]for t in sub)
            stats[col+'_works']=sum(t[col]>0 for t in sub)
        print(stats,flush=True)
        selected.append(stats)
    write(out/'food-counts.csv',selected)
    (tmp/'food-look.json').write_text(json.dumps(snips,ensure_ascii=False,indent=2))
    print('inspect',len(snips),len(windows))

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
