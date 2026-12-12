"""Mask two words out of each six. No hidden word enters the locator."""
from collections import Counter,defaultdict
from locate import *
from windows import sk



def norm(w):
    return sk(w).replace('ة','ه').replace('ء','')


def groups(w):
    return tuple(map(norm,w))


class Impute:
    def __init__(self,q):
        self.q=q
        self.cand=defaultdict(list)
        self.mark=defaultdict(list)
        self.seq=list(q)
        self.nq={r:groups(v) for r,v in q.items()}
        for i,r in enumerate(q):
            v=self.nq[r]
            for j in range(len(v)-3):
                self.cand[v[j],v[j+3]].append((i,j))
                for g in (3,4):
                    k=v[j:j+g]
                    if len(''.join(k))>=10:self.mark[k].append(i)
            if len(v)>=3 and len(''.join(v[-3:]))>=10:self.mark[v[-3:]].append(i)

    def answer(self,ij):
        i,j=ij
        return tuple(self.q[self.seq[i]][j+1:j+3])

    def points(self,v):
        raw=[]
        for a in range(len(v)-2):
            for g in (4,3):
                k=tuple(v[a:a+g])
                if len(k)!=g or None in k:continue
                ns=self.mark.get(k)
                if ns and len(set(ns))==1 and self.seq[ns[0]][0]!=12:
                    raw.append((a,ns[0]))
                    break
        return raw

    def predict(self,unit,v):
        marks=self.points(v)
        markers=[]
        for a,i in marks:
            if not markers or markers[-1][1]!=i or a-markers[-1][0]>=10:markers.append((a,i))
        for k in range(32,len(v)-3,6):
            assert v[k] is v[k+1] is None
            choices=[x for x in self.cand.get((v[k-1],v[k+2]),[]) if self.seq[x[0]][0]!=12]
            if len({self.answer(c) for c in choices})<2:continue
            use=[(a,i) for a,i in markers if 12<=abs(a-k)<=430]
            if not use:continue
            # Require evidence of two distinct ordered nearby source verses.
            eligible=set()
            for a,i in use:
                for b,j in use:
                    if a<b and 0<j-i<=45 and self.seq[i][0]==self.seq[j][0]:
                        eligible.update([(a,i),(b,j)])
            if not eligible:continue
            def local(c):
                i,j=c
                frag=self.nq[self.seq[i]]
                return sum(0<=j+d+1<len(frag) and frag[j+d+1]==v[k+d] for d in (-2,3))
            def score(c,sign):
                i,j=c
                return sum(1/(1+abs(i-h-sign*(k-a)/20)/5)/(1+abs(k-a)/200)
                           for a,h in sorted(eligible) if self.seq[i][0]==self.seq[h][0] and abs(i-h)<=45)
            weights=Counter(self.answer(c) for c in choices)
            def bias(c):return (local(c),weights[self.answer(c)],-c[0],-c[1])
            pred=max(choices,key=lambda c:(score(c,1),bias(c)))
            if not score(pred,1):continue
            reverse=max(choices,key=lambda c:(score(c,-1),bias(c)))
            nearest=max(choices,key=lambda c:(score(c,0),bias(c)))
            simple=max(choices,key=bias)
            yield dict(unit=unit,start=k+1,candidates=len(choices),options=len(weights),input=[v[k-1],v[k+2]],
                       answer_ref=addr(self.seq[pred[0]]),src=pred[1]+2,local=local(pred),anchors=len(eligible),
                       **{key:' '.join(self.answer(vv)) for key,vv in
                          [('ordered',pred),('near',nearest),('reverse',reverse),('context',simple)]})


def mask(w):
    return [norm(t) if j%6 not in (2,3) else None for j,t in enumerate(w)]


if __name__=='__main__':
    folder=Path(sys.argv[1])
    im=Impute(quran(sys.argv[2]))
    rows=[]
    for n,w,p in qa(folder):
        if n>65:break
        for r in im.predict(n,mask(w)):
            k=r['start']-1
            r['answer']=' '.join(w[k:k+2])
            rows.append(r)
    print(len(rows),len({r['unit'] for r in rows}))
    for k in ('ordered','reverse','near','context'):
        print(k,sum(r[k]==r['answer'] for r in rows))
    for r in rows:
        if r['ordered']==r['answer']:print(r['unit'],r['start'],r['answer_ref'],r['input'],r['ordered'],r['context'])
