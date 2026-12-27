"""Look up two flanks independently of the proposed readings.
python3 -B inlaid_check.py RAW PREP BRL SEEK OUT [PRIVATE]
"""
from numbered_wide import books,official,targets,read,write,sys,Path,checksum
from postal import seek
from itertools import islice,chain
from bisect import bisect_right
from collections import defaultdict


def run(raw,prep,brl,prog,out,private=None):
    bk=list(books(prep));doc={h:d for h,d,_,_ in bk}
    q=[];terms={}
    for r in read(out/'inlaid-hits.csv'):
        if r['arm']!='all':continue
        u=r['id'];v=u.split('-')[0];a=int(r['at']);s=doc[v]
        n,k,m,end=[int(r[key])for key in ('length','right','removed','stop')]
        b=a-end-k-m;c=b+k-n
        aside=s[b:b+m];prayer=s[c:b]+s[b+m:b+m+k]
        assert checksum(aside)==r['other']and checksum(prayer)==r['formula']
        terms[u]=(prayer,aside)
        for label,word in [('L',s[max(0,c-100):c]),('R',s[a:a+100])]:
            if len(word)==100:q.append((u,v,label,word))
    it=chain(targets(raw,bk),official(brl))
    sides=[];pairs=[];detail=[]
    for group in iter(lambda:list(islice(it,128)),[]):
        ans=seek(prog,[t for h,t,e in group],[z for u,v,l,z in q])
        for h,t,e in group:
            good=defaultdict(lambda:defaultdict(list))
            for u,v,l,z in q:
                matches=next(ans)
                if h==v:continue
                for lo,hi,d,a,b in matches:
                    if d>15:continue
                    p=bisect_right(e,(a,10**10));j=bisect_right(e,(b-1,10**10))
                    x=dict(id=u,target=h,side=l,dist=d,first=e[p][1],last=e[j][1],
                           start_p=e[p][2],end_p=e[j][2],a=a,b=b)
                    sides.append(x);good[u][l].append(x)
            for u,ss in good.items():
                prayer,aside=terms[u]
                for f in ss['L']:
                    for g in ss['R']:
                        a=f['b'];b=g['a']
                        if not -10<=b-a<=150:continue
                        mid=t[a:b]
                        row=dict(id=u,target=h,first=f['last'],last=g['first'],p=f['end_p'],q=g['start_p'],
                                 a=a,b=b,dl=f['dist'],dr=g['dist'],prayer=int(prayer in mid),
                                 aside=int(aside in mid),joined=int(prayer+aside in mid),
                                 reverse=int(aside+prayer in mid),sha256=checksum(mid))
                        pairs.append(row)
                        detail.append(dict(**row,closing=prayer,proposed=aside,context=t[a-15:b+15]))
        assert next(ans,None)is None
    write(out/'inlaid-sides.csv',sides)
    write(out/'inlaid-pairs.csv',pairs)
    if private:write(private,detail)
    print(len(terms),len(q),len(sides),len(pairs),sum(r['prayer']and r['aside']for r in pairs))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
