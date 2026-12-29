"""Compare the order of unchanged units across every previously localized excerpt.
python3 -B moved_check.py RAW PREP DATA OUT
"""
import sys, hashlib, csv
from pathlib import Path
from collections import Counter, defaultdict
from itertools import groupby
from heading_check import stream, letters, read, write
from moved import compare, test


def paragraphs(raw,names):
    out=defaultdict(list)
    with (raw/'forms.tsv').open() as f:
        for row in f:
            if row[:7] in names:
                pin,number,*items=row.split()
                words=[q for w in items if (q:=letters(w))]
                if words:out[pin].append((int(number),words))
    assert names==set(out)
    return out


def units(original,offset,arm):
    """Yield half-open intervals in the trimmed inventory string."""
    i=0
    for number,words in original:
        k=0
        while k<len(words) and offset>=len(words[k]):
            offset-=len(words[k])
            k+=1
        if k==len(words):continue
        clipped=offset!=0
        w=[words[k][offset:],*words[k+1:]]
        offset=0
        groups=max(1,len(w)//5) if arm=='five' else 1
        for j in range(groups):
            subset=w[j*5:None if j==groups-1 else (j+1)*5]
            q=''.join(subset)
            yield i,i+len(q),q,' '.join(subset),number,k+5*j+1,clipped and not j
            i+=len(q)
    assert not offset


def matches(original,offset,other,arm):
    bank=list(units(original,offset,arm))
    s=''.join(row[2] for row in bank)
    keep=[]
    flags=Counter()
    for a,b,q,name,p,k,cut in bank:
        if cut or b-a<12 or len(name.split())<3:
            flags['short_cut']+=1
        elif s.find(q)!=a or s.rfind(q)!=a:
            flags['repeat_a']+=1
        elif (x:=other.find(q))<0:
            flags['absent']+=1
        elif other.rfind(q)!=x:
            flags['repeat_b']+=1
        else:
            keep.append((x,x+len(q),a,b,name,p,k))
    # The original intervals are disjoint. Exclude both sides of every collision.
    bad=set()
    far=-1
    for x,y,a,b,name,p,k in sorted(keep):
        if x<far:
            bad.update((name,farthest))
        if y>far:far,farthest=y,name
    flags['overlap']=len(bad)
    loc={t[4]:t for t in keep if t[4] not in bad}
    assert len(loc)+sum(flags.values())==len(bank)
    def layout(direction):
        i=0
        out=[]
        for rec in sorted(loc.values(),key=lambda t:t[direction]):
            a,b=rec[direction:direction+2]
            assert i<=a
            if a!=i:out.append(f'!{direction}.{i}')
            out.append(rec[4])
            i=b
        if i!=(len(s) if direction==2 else len(other)):out.append(f'!{direction}.{i}')
        return out
    return layout(2),layout(0),loc,flags,len(s)


def score(a,b):
    comp=compare(a,b,minimum=2)
    def credited(run):
        result=[]
        for ok,pairs in groupby(run['boundaries'],key=lambda pair:pair[2] and not pair[3]):
            if ok:
                pairs=list(pairs)
                result.append([pairs[0][0]]+[p[1] for p in pairs])
        return result
    segments=[(k,s) for k in 'AB' for r in comp['runs_'+k] for s in credited(r)]
    return comp,segments


def plant(sample):
    # Real paragraph material serves only to test code, not the opening match.
    w=[word for _,row in sample for word in row]
    block=[]
    for i in range(0,len(w)-10,10):
        n=10 if len(block)%2==0 else 5
        z=w[i:i+n]
        if len(''.join(z))>=12 and z not in block:block.append(z)
        if len(block)==13:break
    assert len(block)==13
    src=list(enumerate(block,1))
    fixed=block[::2]
    mobile=block[1::2]
    def check(blocks):
        a,b,loc,flags,_=matches(src,0,''.join(''.join(t) for t in blocks),'para')
        return score(a,b)
    move,ss=check(mobile[::-1]+fixed)
    assert ss==[('A',[' '.join(t) for t in mobile])]
    assert move['optimum']==70
    missing,ms=check((mobile[:2]+mobile[3:])[::-1]+fixed)
    assert max((len(s) for _,s in ms),default=0)<6
    same,z=check(block)
    assert not z and all(v['status']=='retained' for v in same['units'].values())
    # Transitive interval collision, repeated targets, clipped first word.
    u='aaa bbbb ccccc'.split()
    v='ccccc dddd eee'.split()
    f=matches([(1,u),(2,v)],0,'aaabbbbcccccddddeee','para')[3]
    assert f['overlap']==2
    assert not matches([(1,u)],0,''.join(u)*2,'para')[2]
    assert not matches([(1,u+u)],1,(''.join(u)*2)[1:],'para')[2]


def run(raw,prep,src,out):
    test()
    lock={r['id']:r for r in read(src/'heading-lookup.csv') if r['reason']=='eligible'}
    checks=read(src/'heading-check.csv')
    assert len(checks)==len(lock)==429
    docs=paragraphs(raw,{r['pin'] for r in checks})
    plant(docs[checks[0]['pin']])
    print('controls passed',flush=True)
    summary=[];shifts=[];qualified=[]
    for m in read(prep/'witness-manifest.tsv','\t'):
        rr=[r for r in checks if r['volume']==m['witness']]
        if not rr:continue
        path=Path(m['docx'])
        assert hashlib.sha256(path.read_bytes()).hexdigest()==m['sha256']
        book,_=stream(path)
        for r in rr:
            other=book[int(r['begin']):int(r['end'])]
            for arm in ['para','five']:
                tag=dict(arm=arm,**{k:r[k] for k in ('id','pin','family','volume','first','last','pass80')})
                a,b,loc,flags,n=matches(docs[r['pin']],int(lock[r['id']]['at']),other,arm)
                assert n==int(r['n'])
                assert sum(v[1]-v[0] for v in loc.values())<=min(n,len(other))
                result,ss=score(a,b)
                stats=result['units']
                counts=Counter(stats[t]['status'] for t in loc)
                assert counts['missing']==counts['repeated']==0
                for t,(x,y,u,v,name,p,k) in loc.items():
                    if stats[t]['status']=='retained':continue
                    shifts.append(dict(**tag,paragraph=p,word=k,letter=u,book_letter=x+int(r['begin']),
                                      length=v-u,**stats[t]))
                good=[(direction,s) for direction,s in ss if len(s)>=6]
                for d,s in good:
                    qualified.append(dict(**tag,direction=d,units=len(s),
                        start_sites=' '.join('%s.%s'%loc[w][5:7] for w in s)))
                runs=[row for d in 'AB' for row in result['runs_'+d]]
                summary.append(dict(**tag,n=n,other=len(other),potential=len(loc)+sum(flags.values()),
                    **{q:flags[q] for q in ('short_cut','repeat_a','absent','repeat_b','overlap')},
                    units=len(loc),letters=sum(v[1]-v[0] for v in loc.values()),
                    optimum=result['optimum'],optima=result['optima'],
                    **{q:counts[q] for q in ('retained','ambiguous','displaced')},
                    longest_run=max([len(row['units']) for row in runs]+[int(bool(counts['displaced']))]),
                    best_joins=max([len(s)-1 for d,s in ss]+[0]),qualified=len(good)))
    assert len(summary)==2*len(checks)
    write(out/'moved-check.csv',summary)
    for z,fn in [(shifts,'moved-shifts.csv'),(qualified,'moved-candidates.csv')]:
        if z:write(out/fn,z)
    for arm in ['para','five']:
        z=[s for s in summary if s['arm']==arm]
        print(arm,len(z),sum(r['units'] for r in z),sum(r['displaced'] for r in z),
              Counter((r['longest_run'],r['best_joins']) for r in z),len(qualified))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
