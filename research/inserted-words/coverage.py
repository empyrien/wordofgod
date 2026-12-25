"""Compare the full inventory and allow a single distinct letter at a stop.
python3 -B coverage.py RAW PRIMARY_SCAN COPIES_SCAN NEW_DIR
"""
from collections import Counter
from pathlib import Path
import sys
from cards import rows, load, address, key, panel, gaps, digest, dump, indices, read


def one(x,y):
    if min(len(x),len(y))<3 or x==y or abs(len(x)-len(y))>1:
        return False
    if len(x)>len(y):
        x,y=y,x
    if len(x)==len(y):
        return sum(a!=b for a,b in zip(x,y))==1
    return any(x==y[:j]+y[j+1:] for j in range(len(y)))


def options(a,b,i,j,slip):
    for d in range(1,9):
        k=j+d
        if k+1>=len(b) or i+1>=len(a):
            break
        diff=[u for u in (0,1) if a[i+u]!=b[k+u]]
        if not slip and not diff:
            yield d,-1
        if slip and len(diff)==1:
            u=diff[0]
            if one(a[i+u],b[k+u]):
                yield d,u


def backward(a,b,i,j,d):
    if a[i-1]==b[j+d-1]:
        return False
    return [z for z in range(1,9) if j+d-z>=2 and b[j+d-z-2:j+d-z]==a[i-2:i]]==[d]


def extend(a,b,i,j,mode):
    new,choices=[],[]
    if i>=len(a) or j>=len(b):
        return [],[],False,'boundary'
    assert a[i]!=b[j]
    if mode=='anchor':
        if not one(a[i],b[j]):
            return [],[],False,'no_variant'
        choices.append((i+1,j+1,0))
        i+=1
        j+=1
    else:
        opts=list(options(a,b,i,j,True))
        choices=[(i+u+1,j+d+u+1,d) for d,u in opts]
        if len(opts)!=1:
            return [],choices,False,'no_variant' if not opts else 'many_variants'
        d,u=opts[0]
        if not backward(a,b,i,j,d):
            return [],choices,False,'backward'
        new.append((j,d))
        i+=2
        j+=d+2
    while True:
        while i<len(a) and j<len(b) and a[i]==b[j]:
            i+=1
            j+=1
        if i+1>=len(a) or j+2>=len(b):
            return new,choices,True,'boundary'
        opts=list(options(a,b,i,j,False))
        if len(opts)!=1:
            return new,choices,True,'no_return' if not opts else 'several_returns'
        d,_=opts[0]
        if not backward(a,b,i,j,d):
            return new,choices,True,'backward'
        new.append((j,d))
        j+=d


def check():
    assert one('book','books') and one('same','sane') and not one('a','as')
    assert one('جمال','جلال') and not one('علم','قلمد')
    a='a b c home days well e f g h i j'.split()
    b='a b c x hole days well y e f z g h'.split()
    assert extend(a,b,3,3,'return')[0]==[(3,1),(7,1),(10,1)]
    assert extend(a,b,3,3,'anchor')[2] is False
    assert extend(a,b[0:3]+b[4:],3,3,'anchor')[0]==[(6,1),(9,1)]
    assert extend(a,b[:6]+b[3:6],3,3,'return')[-1]=='many_variants'


def main(raw,primary,copies,out):
    check()
    base=rows(primary/'paths.tsv')
    full=rows(copies/'paths.tsv')
    _,clean=load(raw,base+full)
    out.mkdir()
    seen={address(r):r for r in base}
    added={address(r):r for r in full}
    assert all(seen[k]==added[k] for k in seen.keys() & added.keys())
    differences=[]
    normalized={read(clean[key(r)],indices(gaps(r)[:3])) for r in base}
    for tag in sorted(seen.keys() ^ added.keys()):
        r=seen.get(tag,added.get(tag))
        text=read(clean[key(r)],indices(gaps(r)[:3]))
        differences.append([tag,'gain' if tag in added else 'loss',len(gaps(r)),
                            digest(text),int(text in normalized)])
    dump(out/'differences.tsv','path direction gaps normalized in_primary',differences)
    detail,stats=[],Counter()
    for r in base:
        a=clean[r['ref'],int(r['rp'])]
        b=clean[key(r)]
        n=int(r['shared'])
        i=int(r['ri'])-1+n
        j=int(r['ti'])-1+n+sum(t for _,t in gaps(r))
        for mode in ('return','anchor'):
            ext,opts,ok,why=extend(a,b,i,j,mode)
            detail.append([address(r),mode,len(gaps(r)),len(opts),int(ok),len(ext),why,
                           ','.join('%d:%d:%d'%z for z in opts) or '-',
                           ','.join(f'{x+1}:{l}' for x,l in ext) or '-'])
            stats[panel(r),mode,len(gaps(r)),len(opts),int(ok),len(ext)]+=1
    dump(out/'variants.tsv','path mode original options accepted added stop ref_target_jump jumps',detail)
    dump(out/'sensitivity.tsv','panel mode original options accepted added count',
         ((*k,v) for k,v in sorted(stats.items())))
    print('gains and losses',Counter((x[1],x[0].split('/')[3][:2],x[2],x[4]) for x in differences))
    print('single-letter checks',Counter((x[1],x[3],x[4],x[5]) for x in detail if x[0].split('/')[3][:2]=='BH'))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:5]))
