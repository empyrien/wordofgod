"""Extend numbered_lines with ḥall, letter, word and stroke.
python3 -B third.py RAW PREP OLDER OUT QURAN
"""
from numbered_lines import hits,normal,WORDS,all_books,write,Path,sys
from collections import Counter,defaultdict
from itertools import product
from bisect import bisect_right
import re


MORE={'H':'حل حلا حلول','K':'كلمه كلمات كلم','B':'حرف احرف حروف حرفين',
      'X':'خط خطوط خطين خطان خطا','A':'اسم اسما اسماء نام نامها'}
for key,ls in MORE.items():
    for term in ls.split():
        for c in ('','و','ف'):
            for aff in ('','ك','ب','ل','ال','بال','لل','كال'):
                WORDS[c+aff+normal(term)].add(key)
KEYS='LTHKBXA'
# To catch closed compounds. Inspect near matches for clipped or longer words.
noun=r'طلسم|سطر|حل|خط'
n1='اول|يكم|نخست'
n3='ثالث|سوم'
n4='رابع|چهارم'
JOINED=re.compile('('+noun+')'+'(?:ال)?('+n1+'|'+n3+'|'+n4+'|ثاني|دوم)')
SEP={'ثم','وثم','فثم','پس','سپس'}


def indexed(w):
    d,nums=hits(w)
    inv=dict(nums)
    pairs=sorted((i,j,key,inv[j]) for key in KEYS for i in d[key]
                 for j in (i+1,i-1) if j in inv)
    return d,inv,pairs


def inspect(w,ref,base,out,t):
    d,idx,pairs=indexed(w)
    loc=lambda i:str(ref(i)).split('.')[0]
    for k in KEYS:
        t[k]+=len(d[k])
        t[k+'num']+=sum(x==k for i,j,x,n in pairs)
    # Include every relevant word, whether qualified or not, on a second pass.
    subset=sorted((i,k) for k in 'LTKHBXA' for i in d[k])
    indices=[i for i,k in subset]
    for i,j,k,n in pairs:
        if k not in 'HTLX':continue
        at=dict(**base,ref=ref(i),kind=k,noun=w[i],n=n,ordinal=w[j],offset=j-i,pos=i+1)
        if k=='H':
            choices=[]
            seen=set()
            bound=max(i,j)+1
            for r,key in subset[bisect_right(indices,bound-1):]:
                if r>bound+12:break
                if loc(r)!=loc(i) or any(x in SEP for x in w[bound:r]):break
                if key=='H' and (r+1 in idx or r-1 in idx and r-1>=bound):break
                if key in seen:continue
                seen.add(key)
                ranks=[s for s in (r+1,r-1) if s>=bound and s in idx and loc(s)==loc(i)]
                m=idx[ranks[0]] if ranks else 0
                choices.append(dict(**at,next_at=ref(r),other=key,other_noun=w[r],
                    gap=r-bound,m=m or '',total=n+m if m else ''))
            out['pairs'].extend(choices or [dict(**at)])
            t['toT']+=int('T' in seen)
            t['to5']+=sum(r['other']=='T' and r['total']==5 for r in choices)
        out['numbered'].append(at)
    by=[[(i,a,k) for i,a,k,n2 in pairs if n2==n and k in options]
        for n,options in [(1,'L'),(3,'LHX'),(4,'T')]]
    for three in product(*by):
        if len({i for i,a,k in three})<3:continue
        s=sorted((i,r,k,a)for r,(i,a,k) in zip((1,3,4),three))
        dist=s[-1][0]-s[0][0]
        out['orders'].append(dict(**base,order=''.join(str(r)for i,r,k,a in s),
            kinds=''.join(k for i,r,k,a in s),refs=' '.join(str(ref(i))for i,r,k,a in s),
            span=dist,adjacent_forward=int(all(a==i+1 for i,r,k,a in s))))
    if d['T'] and d['L'] and d['H']:
        t['three']+=1
        for p in d['T']:
            q=min(d['L'],key=lambda x:abs(x-p))
            r=min(d['H'],key=lambda x:abs(x-p))
            out['near'].append(dict(**base,T=ref(p),L=ref(q),H=ref(r),
                line=q-p,hall=r-p,span=max(p,q,r)-min(p,q,r)))
    s=''.join(w).replace('ة','ه')
    if 'طلسم' not in s:return
    ends=None
    from itertools import accumulate
    words=list(JOINED.finditer(s))
    for anchor in words:
        if anchor[1]!='طلسم' or anchor[2] not in n4.split('|'):continue
        if ends is None:ends=list(accumulate(map(len,w)))
        p=bisect_right(ends,anchor.start())
        occ=[m for m in words if abs(m.start()-anchor.start())<=180 and m!=anchor]
        out['joined'].append(dict(**base,at=ref(p),form=anchor[0],within_180=' '.join(m[0]for m in occ),
            offsets=' '.join(str(m.start()-anchor.start())for m in occ)))
    if base['work']=='BB00007':
        for i,x in enumerate(w):
            if int(loc(i))>=111 and ('طلسم' in x or 'طلاسم' in x or i in d['H']):
                out['kawthar'].append(dict(**base,ref=ref(i),form=x,
                    after111=int(int(loc(i))>111),prev=idx.get(i-1,''),following=idx.get(i+1,'')))


def main(raw,prep,older,dest,q):
    scores=defaultdict(Counter)
    tables=defaultdict(list)
    for info,w,ref in all_books(raw,prep,older,q):
        a=info['author']
        scores[a]['works']+=1
        inspect(w,ref,{k:info[k]for k in ('author','work','family')},tables,scores[a])
    tables['summary']=[dict(author=k,**v)for k,v in sorted(scores.items())]
    for k,t in tables.items():
        print(k,len(t))
        write(dest/('third-'+k+'.csv'),t)


if __name__=='__main__':
    out=defaultdict(list)
    inspect('حل الثالث من طلسم الثاني عن طلسم الرابع ثم حل الرابع من طلسم الاول'.split(),
            lambda i:'1.'+str(i+1),dict(work='sample'),out,Counter())
    assert [r['total']for r in out['pairs']]==[5,5]
    assert out['joined'][0]['form']=='طلسمالرابع'
    main(*map(Path,sys.argv[1:]))
