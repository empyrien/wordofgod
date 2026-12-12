"""Recheck the six citations and describe the density and order of four selected words."""
import re,sys,json
from collections import Counter,defaultdict
from itertools import permutations
from tails import HERE,quran,records,paragraphs,tokens,Path,sk
from inventory import normalize

# Positions from the first word of each verse, inclusive. Q 12:96 starts with the verb of casting.
segments={94:(6,12),95:(2,6),96:(5,9),97:(3,8),91:(2,6),101:(1,100)}
# Deliberately inclusive surface strings for the four groups. No upper-case distinction.
groups=['مرات|مراة|مرايا|مرءات','انوار','تجلي','خضر']
pat=re.compile('|'.join('('+g+')' for g in groups))
orders=[''.join(x) for x in permutations('1234')]

def search(w,width):
    hits=[]
    for i,word in enumerate(w):
        m=pat.search(word)
        if not m:continue
        hits.append((i,str(m.lastindex)))
    out=[]
    for a,(i,c) in enumerate(hits):
        seen={c};order=c;places=[i]
        for j,d in hits[a+1:]:
            if j-i>=width:break
            if d not in seen:order+=d;seen.add(d);places.append(j)
            if len(order)==4:break
        if len(order)>=3:out.append([order,places])
    return out

def quotes(q,paras):
    every=[];words=[];numbers=[]
    for i,p in enumerate(paras,1):
        w=tokens(p)
        if i==16:
            j=w.index('فورا')
        words+=w;numbers+=[i]*len(w)
        if i==16:stop=len(words)-len(w)+j
    for v,(a,b) in segments.items():
        t=q[12,v][a-1:b]
        for j in range(len(t)-3):
            for z in range(len(words)-3):
                if words[z:z+4]==t[j:j+4]:
                    every.append([v,j+a,numbers[z],z+1,numbers[z]>=9 and z+4<=stop])
    return every

def run(f,q):
    results={};matches=[]
    assert search('مرايا الانوار تجلي خضر'.split(),4)[0][0]=='1234'
    assert not search('خضر انوار خضر مرايا'.split(),3)
    for k,m,raw in records(f):
        paras=paragraphs(raw)
        if k=='BH00047':results['quotes']=quotes(q,paras)
        a=k[:2]
        obj=results.setdefault(a,dict(records=0,words=0,groups=[0]*4))
        obj['records']+=1
        w=[]
        for j,p in enumerate(paras,1):
            items=normalize(p).split()
            w.extend(items)
        obj['words']+=len(w)
        for z,r in enumerate(groups):rx=re.compile(r);obj["groups"][z]+=sum(1 for v in w if (rx.search(v)))
        for seq,places in search(w,40):
            if len(seq)==4:
                matches.append([k,seq,[i+1 for i in places],[w[i] for i in places]])
    for width in (14,20,40):
        sub=[x for x in matches if x[2][-1]-x[2][0]<width]
        results[str(width)]={a:dict(sorted(Counter(x[1] for x in sub if x[0][:2]==a).items())) for a in ['BB','BH']}
    results['matches']=sorted(matches)
    return results

if __name__=='__main__':
    data=run(Path(sys.argv[1]),quran(sys.argv[2]))
    print({k:v for k,v in data.items() if k!='matches'})
    print(len(data['matches']),[x for x in data['matches'] if x[0]=='BH00047'][:4])
    file=HERE/'garden.json'
    if '--create' in sys.argv:
        with file.open('x') as h:h.write(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    else:assert data==json.loads(file.read_text())
