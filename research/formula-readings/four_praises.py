"""Precedence of three of the four praises. Positions are 1-based, inclusive.
python3 -B four_praises.py RAW OUT PRIVATE
"""
import sys,csv
from pathlib import Path
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from physician import save
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'after-nineteen'))
from stream import alphabet,records

PANEL=('BB','BH','AB')
NOUN={'S':'تسبيح','H':'تحميد','L':'تهليل','K':'تكبير'}
FULL={'S':'سبحانالله','H':'الحمدلله','L':'لاالهالاالله','K':'اللهاكبر'}
NAMES={p+a+word:k for k,word in NOUN.items() for p in ('','و','ف')for a in ('','ال')}
PHRASES={p+word:k for k,word in FULL.items()for p in ('','و','ف')}
PREF={w[:i]for w in PHRASES for i in range(1,len(w)+1)}
RUNS=[('strict',0,False),('main',4,False),('wide',19,True)]

def candidates(words):
    """Record start, exclusive end, label, including overlaps."""
    hits={'name':[],'literal':[]}
    for j,t in enumerate(words):
        if t in NAMES:hits['name'].append((j,j+1,NAMES[t]))
        if t in ('و','ف'):continue
        k=j+1
        while t in PREF:
            if t in PHRASES:
                hits['literal'].append((j,k,PHRASES[t]))
            if k==len(words):break
            t+=words[k];k+=1
    return hits

def clusters(c,b,gap,cross):
    para=lambda x:bisect_right(b,x)
    active=[h for h in c if cross or para(h[0])==para(h[1]-1)]
    used=Counter(v for i,j,k in active for v in range(i,j))
    segs=[];run=[];bad=[]
    for h in active:
        i,j,k=h
        if any(used[v]>1 for v in range(i,j)):
            if run:segs.append(run);run=[]
            bad.append(h);continue
        if run and (i-run[-1][1]>gap or (not cross and para(run[-1][0])!=para(i))):
            segs.append(run);run=[]
        run.append(h)
    if run:segs.append(run)
    return active,segs,bad

def windows(seg):
    """All distinct fours. Also retain triples only in a cluster lacking the fourth."""
    n=len(set(x[-1]for x in seg))
    if n>=3:
        for i in range(len(seg)-n+1):
            group=seg[i:i+n]
            if len(set(x[-1]for x in group))==n:yield group

def relation(order):
    rem=order.replace('K','')
    return {'LHS':'proposed','SHL':'reverse'}.get(rem,'other'if len(rem)==3 else 'incomplete')

def tests():
    def trial(s,b=None,d=4,cross=False,kind='literal'):
        t=s.split()
        a,g,x=clusters(candidates(t)[kind],b or [len(t)],d,cross)
        return [''.join(z[-1]for z in w)for y in g for w in windows(y)],len(x)
    assert trial('لا اله الا الله والحمدلله سبحان الله والله اكبر')==(['LHSK'],0)
    assert trial('التسبيح و التحميد و التهليل فتكبير',kind='name')==(['SHLK'],0)
    assert trial('لا اله الا الله الحمدلله سبحان الله اكبر')==([],2)
    assert trial('فسبحان الله الحمدلله و لا اله الا الله والله اكبر',[1,10])==(['HLK'],0)
    assert trial('فسبحان الله الحمدلله و لا اله الا الله والله اكبر',[1,10],cross=True)==(['SHLK'],0)
    assert trial('تكبيرة تسبيحة والتهليل تكبير تحميد',kind='name')==(['LKH'],0)
    assert trial('لا اله الا الله الحمدلله سبحان الله سر سر سر سر سر الله اكبر')==(['LHS'],0)
    assert trial('سبحان الله والحمد لله لا اله الا الله والله اكبر سبحان الله',d=0)==(['SHLK','HLKS'],0)

def run(raw,out,private):
    tests()
    out.mkdir(exist_ok=True);private.mkdir(exist_ok=True)
    _,v=alphabet(raw)
    reps={};works=Counter()
    for p,f,l,b,w in records(raw,PANEL):
        if w:
            key=(p[:2],f);works[key[0]]+=1
            reps[key]=min(reps.get(key,(0,'~')),(-len(w),p))
    counts=Counter(x for x,f in reps)
    seen=set();allwin=[];audit=[];features=Counter();ex=[]
    for p,f,l,b,w in records(raw,PANEL):
        if not w:continue
        tag=p[:2]
        t=list(map(v.__getitem__,w))
        principal=int(reps[tag,f][1]==p)
        for kind,c in candidates(t).items():
            if not c:continue
            def coords(i):return str(bisect_right(b,i)+1)+'.'+str(i+1)
            for run,gap,cross in RUNS:
                active,segments,over=clusters(c,b,gap,cross)
                key=tag,kind,run
                features[key,'hits']+=len(active)
                features[key,'works_hits']+=int(bool(active))
                for i,j,label in over:
                    audit.append(dict(work=p,family=f,kind=kind,run=run,start=coords(i),end=coords(j-1),label=label))
                for seg in segments:
                    for gr in windows(seg):
                        n=len(gr);order=''.join(k for i,j,k in gr)
                        group=p,kind,run,n
                        keep=int(principal and group not in seen)
                        seen.add(group)
                        i=gr[0][0];j=gr[-1][1]
                        no='C%05d'%(len(allwin)+1)
                        allwin.append(dict(id=no,panel=tag,work=p,family=f,language=l,main_copy=principal,
                            kind=kind,run=run,size=n,first=keep,order=order,relation=relation(order),
                            sites=' '.join(coords(x)for x,_,k in gr),last=coords(j-1),
                            gaps=' '.join(str(y[0]-x[1]) for x,y in zip(gr,gr[1:])),
                            cluster=len(seg),sha256=sha256(' '.join(t[i:j]).encode()).hexdigest()))
                        if run=='main'or (run=='wide'and n==4):
                            ex.append(no+' '+p+' '+' '.join(t[max(0,i-24):i])+' [ '+' '.join(t[i:j])+' ] '+' '.join(t[j:j+24]))
    detail=[];summary=[]
    for panel in PANEL:
        for k in ('name','literal'):
            for run,_,_ in RUNS:
                key=panel,k,run
                for n in (4,3):
                    rows=[z for z in allwin if (z['panel'],z['kind'],z['run'],z['size'])==(*key,n)]
                    best=[z for z in rows if z['first']]
                    yes=Counter(z['relation']for z in best)
                    for order in sorted({z['order']for z in rows}):
                        sel=[r for r in rows if r['order']==order]
                        detail.append(dict(panel=panel,kind=k,run=run,size=n,order=order,relation=relation(order),
                            windows=len(sel),works=len({r['work']for r in sel}),first=sum(r['first']for r in sel)))
                    summary.append(dict(panel=panel,kind=k,run=run,size=n,works=works[panel],families=counts[panel],
                        hits=features[key,'hits'],with_hit=features[key,'works_hits'],windows=len(rows),
                        with_window=len({z['work']for z in rows}),retained=len(best),
                        proposed=yes['proposed'],reverse=yes['reverse'],other=yes['other'],incomplete=yes['incomplete']))
    for title,rows in [('windows',allwin),('counts',summary),('orders',detail)]:
        save(out/f'four-{title}.csv',rows)
    with (out/'four-overlap.csv').open('w')as stream:
        writer=csv.DictWriter(stream,fieldnames='work family kind run start end label'.split(),lineterminator='\n')
        writer.writeheader();writer.writerows(audit)
    (private/'four.txt').write_text('\n'.join(ex)+'\n')
    print('windows',len(allwin),'overlaps',len(audit))
    for r in summary:
        if r['run']=='main':print(*r.values())
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
