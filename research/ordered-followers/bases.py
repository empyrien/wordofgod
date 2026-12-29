"""Word, letter and neighboring-marker controls on three copied versions.
python3 -B bases.py PREP OUT
"""
from copies import V,groups,save,Path,sys,Counter,t
from bisect import bisect_right
from itertools import accumulate

def hits(ws,markers,start=0):
    return [next((i+1 for i in range(start,len(w)-1) if w[i] in markers),None) for w in ws]


def complete(ix):
    return None not in ix


def same(ws,ix):
    return int(complete(ix) and len(set(w[i] for w,i in zip(ws,ix)))==1)


def repeat(word,source):
    a=source.find(word)
    if a<0:return 0
    return 1+int(source.find(word,a+1)>=0)


def metrics(ws,j,ix,k=1):
    pos=ix[j]
    other=[i for i in range(3) if i!=j]
    lengths=[list(accumulate(map(len,w),initial=0)) for w in ws]
    start=lengths[j][pos]
    text=[''.join(w) for w in ws]
    x=ws[j][pos]
    guide=ws[j]
    unit=guide[pos-k:pos+1]
    letters=''.join(unit)
    firm=guide[pos-k:pos+3]
    full=int(len(firm)==len(unit)+2)
    phrase=''.join(firm)
    shifted=[(bisect_right(v,start)-1 if start<v[-1] else None) for v in lengths]
    absolute=[pos if pos<len(w) else None for w in ws]
    exact=lambda u:all(any(ws[h][i:i+len(u)]==u for i in range(len(ws[h]))) for h in other)
    return dict(at=pos+1,letter=start+1,match=same(ws,ix),word_fixed= same(ws,absolute),
          letter_valid=int(complete(shifted)),word_valid=int(complete(absolute)),
          letter_word=same(ws,shifted),
          letter_exact=int(all(text[h].startswith(x,start) for h in other)),
          letter_triple=int(full and all(text[h].startswith(''.join(guide[pos:pos+3]),start) for h in other)),
          word_any=int(all(x in ws[h] for h in other)),
          span_any=int(all(x in text[h] for h in other)),
          exact_pair=int(exact(unit)),word_pair=int(all(letters in text[h] for h in other)),
          once=int(all(repeat(letters,s)==1 for s in text)),
          full=full,triple=int(full and all(phrase in text[h] for h in other)),
          once_full=int(full and all(repeat(phrase,s)==1 for s in text)))


def alternative(w,i,keep):
    p=i-1
    choices=[j for j in range(max(0,p-4),min(p+5,len(w)-1)) if j!=p
             and (not keep or len(w[j])==len(w[p])) and V(w[j])!=90 and w.index(w[j])==j]
    return min(choices,key=lambda j:(abs(j-p),j)) if choices else None


def controls(x,ix,ws,ref,j):
    w=ws[j]
    g=ix[j]
    for keep in (True,False):
        p=alternative(w,g,keep)
        if p is None:continue
        iy=hits(ws,{w[p]})
        assert iy[j]==p+1
        assert abs(iy[j]-ix[j])<=4
        alt=same(ws,iy)
        k=metrics(ws,j,iy)
        yield dict(**ref,test='length' if keep else 'any',marker_pos=g,follower=iy[j]+1,
           coverage=int(complete(iy)),dist=iy[j]-g,
           anchor=x['match'],alt=alt,anchor_pair=x['exact_pair'],alt_pair=k['exact_pair'],
           either_adjacent=int(bool(x['exact_pair'] or k['exact_pair'])),
           same_word=x['word_fixed'],alt_word=k['word_fixed'],alt_letter=k['letter_word'])


def run(prep,out):
    matches=[];near=[];compare=[]
    for meta,ws in groups(prep):
        ix=hits(ws,t.PREP)
        slots=dict(prep=ix,at19=[18 if len(w)>18 else None for w in ws],
              other=hits(ws,{'علي','الي'}),late=hits(ws,t.PREP,18))
        compare.append(dict(**meta,**{a:int(complete(v)) for a,v in slots.items()},
                **{a+'_ok':same(ws,v) for a,v in slots.items()}))
        for j in range(3):
            r=dict(**meta,guide=j+1)
            for key,idx in slots.items():
                if not complete(idx):continue
                x=metrics(ws,j,idx,int(key!='at19'))
                matches.append(dict(**r,test=key,**x))
                if key=='prep':near.extend(controls(x,ix,ws,r,j))
    for label,rows in [('by-guide',matches),('controls',near),('cases',compare)]:
        save(out/('bases-'+label+'.csv'),rows)
    counts=[]
    for j in range(1,4):
        for test in ('prep','at19','other','late'):
            r=[m for m in matches if m['guide']==j and m['test']==test]
            first=next(iter(r))
            sums={k:sum(w[k] for w in r) for k in list(first)[list(first).index('match'):]}
            counts.append(dict(guide=j,test=test,n=len(r),**sums))
            if j==1:print(counts[-1])
    save(out/'bases-totals.csv',counts)
    results=[]
    for j in range(1,4):
        for test in ('length','any'):
            for filt in ('all','covered','adjacent','both'):
                r=[m for m in near if m['guide']==j and m['test']==test
                    and (filt not in ('covered','both') or m['coverage'])
                    and (filt not in ('adjacent','both') or m['either_adjacent'])]
                results.append(dict(guide=j,test=test,subset=filt,n=len(r),
                     anchor=sum(w['anchor'] for w in r),alt=sum(w['alt'] for w in r),
                     both=sum(w['anchor']*w['alt'] for w in r),
                     earlier=sum(w['dist']<0 for w in r),
                     mean_distance='%.4f'%(sum(abs(w['dist']) for w in r)/len(r)) if r else ''))
    save(out/'bases-paired.csv',results)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
