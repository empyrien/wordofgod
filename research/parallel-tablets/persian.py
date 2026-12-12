"""Predict Persian material between common anchors. Generate forecasts separately."""
from addresses import *
from difflib import SequenceMatcher

P='BH00038'
S='BH00006'
T='BH01931'


def get(root,k):
    return ''.join(''.join(tokens(s)) for s in paragraphs(next(records(root,k))[2]))


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def positions():
    r=json.loads((HERE/'addresses.json').read_text())['rows']
    x,y=([v for v in r if v['source']==P and v['target']==t][0]['spans'] for t in (S,T))
    assert len(x)==len(y)==18 and [z[0] for z in x]==[z[0] for z in y]
    return [(a[0]-1,a[1]-1,b[1]-1) for a,b in zip(x,y)]


def align(a,b):
    return SequenceMatcher(None,a,b,autojunk=False)


def seal(root):
    s,p=get(root,S),get(root,P)
    pos=positions()
    rows=[]
    for num,((a,b,c),(i,j,k)) in enumerate(zip(pos,pos[1:]),1):
        assert p[a:a+24]==s[b:b+24]
        u=p[a+24:i]
        v=s[b+24:j]
        # The two windows can share letters in principle. Here all are disjoint.
        assert min(i-a,j-b,k-c)>=24
        edits=align(u,v).get_opcodes()
        runs=[(d,e-d) for t,_,_,d,e in edits if t=='insert']
        start,size=max(runs,key=lambda z:z[1],default=(0,0))
        rows.append(dict(id=num,bounds=[a+25,i,b+25,j,c+25,k],target_length=k-c-24,
                         shah=[len(u),digest(u)],saraj=[len(v),digest(v)],
                         addition=[start+1,size,digest(v[start:start+size])]))
    return rows


def score(root):
    out=[]
    x,y,t=(get(root,k) for k in (P,S,T))
    for r in seal(root):
        a,i,b,j,c,k=r['bounds']
        u,v,w=x[a-1:i],y[b-1:j],t[c-1:k]
        assert x[a-25:a-1]==t[c-25:c-1] and x[i:i+24]==t[k:k+24]
        def metrics(g):
            m=align(g,w)
            h=m.find_longest_match()
            return dict(exact=g==w,longest=h.size,matched=sum(s.size for s in m.get_matching_blocks()),
                        differences=[[i+1,j,b+1,e] for op,i,j,b,e in m.get_opcodes() if op!='equal'])
        s,l,_=r['addition']
        out.append(dict(id=r['id'],target=digest(w),saraj=metrics(v),shah=metrics(u),
                        has_addition=v[s-1:s-1+l] in w if l else None))
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('collection',type=Path)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--score',action='store_true')
    a=parser.parse_args()
    save('sealed.json',seal(a.collection),a.write and not a.score)
    if a.score:save('checked.json',score(a.collection),a.write)
