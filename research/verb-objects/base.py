"""Family partition, language, collocation and shared-paragraph masks. No scores."""
from pathlib import Path
import csv,sys
from collections import Counter, defaultdict
from hashlib import sha256
import numpy as np
O=Path(__file__).resolve().parent
D=O/'data'
sys.path[:0]=[str(O.parent/n) for n in ('after-nineteen','fragments')]
from stream import alphabet,records
from sample import lang,normalize

LANG=('ar','fa')
PANELS=('BB','BH','AB')
SIDES=('Fit','Choose','Confirm')
CLOSED={
'ar':'''انا انت انتم انتما انتن نحن هو هي هم هن هما اياك الذي التي الذين اللذي اللتي اللواتي اللاتي اللذين في من علي عن الي مع عند لدي بين فوق تحت حتي منذ بعدما قبل بعد قد لن لم لا لما لولا لو الا ايا كان كانت يكون تكون ان اذا اذ ام اما او هل ما انما بل بلي نعم لكن ولكن فان وان كما ولو ولما ولقد انك انه انها انهم كل كلا بعض ذلك تلك هذا هذه هؤلاء هولاء اولئك حيث ثم يا ايها ايتها اي كي لذا فلا وما ومن وانك بانه منكم فيكم ولهم والذي والذين لها منه منها له لي لك لنا به بها بهم فيها اليه عليه عليها و ف ب ك ل ا ليس ليست قال اني كيف اين متي ايضا لعل لعلهم كانوا فانه فاذا ولذا وانها ايكم كم وسواء غير اننا''',
'fa':'''اين ان اينكه چنان چه كه انكه هر هرچه تو او من شما ما ايشان خود يك چنين همه چند در به با از بر تا حسب را بهر براي اگر چون پس اما يا ب اي و باين بان نزد هم نيز حتي مگر بين بهمان بايد ديگر انچه اينها جز قبل بعد مي ميم هست بود شد است شود شده باشد خواهد فرموده فرمود نمود نموده گفت نمي نيست دارند بودند بوده نمودند كرد كردند دارد شوند كنند كرده ولي بسيار بجز بلكه بسي هرگز نه انها همين همان هميشه حال اينست انست همانا خودشان چنانچه هرگاه چيز ايست جهت خواه اوست اينك'''
}
def save(p,rows):
    rows=list(rows)
    with p.open('w',newline='')as h:
        f=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n')
        f.writeheader();f.writerows(rows)

def readverbs(f,source):
    keys=sorted(set((r['language'],r['class'])for r in source))
    votes=defaultdict(set)
    for r in source:
        language=r['language'];letter=normalize(r['form'])
        assert letter and ' 'not in letter
        votes[language,letter].add(keys.index((language,r['class']))+1)
    verbs=[];closed=[];report=[];index=set(f)
    for x in LANG:
        m={w:next(iter(ids)) for (l,w),ids in votes.items() if l==x and len(ids)==1}
        sc=set(normalize(CLOSED[x]).split())
        verbs.append(np.array([m.get(w,0)for w in f],dtype='i'))
        closed.append(np.array([w in sc for w in f],bool))
        for (z,s),ids in sorted(votes.items()):
            if x==z:
                report.append(dict(language=x,form=s,classes=' '.join(str(k)for k in sorted(ids)),
                     distinct=len(ids),included=int(len(ids)==1),in_index=int(s in index)))
    return keys,np.array(verbs),np.array(closed),report

def folds(raw):
    wins={};seen=defaultdict(set)
    for pin,fam,x,b,w in records(raw,PANELS):
        seen[fam].add(pin[:2])
        wins[fam]=min(wins.get(fam,(1,'')),(-len(w),pin))
    buckets={a:[]for a in PANELS}
    for fam,(n,pin) in wins.items():
        if len(seen[fam])==1 and n<0:buckets[pin[:2]].append((n,fam,pin))
    sides={}
    for panel,seq in buckets.items():
        sizes=[0,0,0]
        for n,fam,pin in sorted(seq):
            i=sizes.index(min(sizes));sides[pin]=i;sizes[i]-=n
    return sides

def common(w,starts,ends,side):
    # Two different octets can share a hash. Verify every cross-side repeat with
    # exact integer IDs before deciding any paragraph's inclusion.
    p=np.repeat(np.arange(len(starts),dtype='i'),ends-starts)
    assert len(p)==len(w)
    i=np.flatnonzero(p[:-7]==p[7:])
    h=np.zeros(len(i),dtype='u8')
    for j in range(8):
        h*=np.uint64(1000003);h+=w[i+j].astype('u8')
    z=np.argsort(h,kind='stable')
    t=h[z]
    hit=np.flatnonzero((t[:-1]==t[1:])&(side[p[i[z[:-1]]]]!=side[p[i[z[1:]]]]))
    wanted=np.unique(t[hit])
    ii=i[np.isin(h,wanted)]
    g=defaultdict(set)
    for j in ii:g[w[j:j+8].tobytes()].add(int(p[j]))
    exclude=np.zeros(len(side),bool)
    multi=0
    for ps in g.values():
        js=list(ps)
        if len(set(side[js]))>1:
            exclude[js]=1;multi+=1
    return exclude,multi

def prep(raw,tmp,out):
    assert sha256((raw/'records.tsv').read_bytes()).hexdigest()=='e1141bb374f0a9eb302bfa351c832d3c75b15e62f1cddd8c172ecc3289d5ffc0'
    assert sha256((raw/'forms-index.tsv').read_bytes()).hexdigest()=='d478db1865cf2487ab338ea490c4dc0f12c21919a032b38d723e7366c51e46bb'
    v,f=alphabet(raw)
    k,verbs,stop,choices=readverbs(f,list(csv.DictReader((D/'verbs.csv').open())))
    save(out/'forms.csv',choices)
    sides=folds(raw)
    near=np.zeros((len(k)+1,len(f)),bool)
    w=[];pars=[]
    for pin,fam,x,b,ws in records(raw,PANELS):
        a=0
        for number,e in enumerate(b,1):
            par=ws[a:e];a=e
            if not par:continue
            for idx in verbs:
                vi=idx[par]
                for j in np.flatnonzero(vi):
                    near[vi[j],par[max(0,j-5):j+6]]=True
            if pin in sides:
                tag=lang([f[i]for i in par])
                pars.append((pin,fam,sides[pin],number,tag,len(w),len(w)+len(par)))
                w.extend(par)
    w=np.array(w,dtype='<u4')
    starts,ends,side=[np.array([r[j]for r in pars],dtype='i')for j in (5,6,2)]
    remove,multi=common(w,starts,ends,side)
    print('cross-split exact shared octets',multi,'omitted paragraphs',remove.sum(),flush=True)
    frequency=np.zeros((2,len(f)),dtype='i')
    reports=defaultdict(Counter);books=defaultdict(set)
    for skip,(p,t,i,n,l,a,b)in zip(remove,pars):
        key=(p[:2],SIDES[i],l);q=reports[key]
        q.update(paragraphs=1,words=b-a)
        if skip:
            q.update(dropped=1,dropped_words=b-a);continue
        books[key].add(p)
        if l=='-':continue
        g=LANG.index(l)
        q['with_verb']+=int(np.any(verbs[g,w[a:b]]))
        if not i:np.add.at(frequency[g],w[a:b],1)
    eligible=(frequency>=5)&~stop&(verbs==0)
    save(out/'retained.csv',[dict(panel=a,side=i,language=l,works_left=len(books[a,i,l]),
        **{x:r[x]for x in ('paragraphs','words','dropped','dropped_words','with_verb')})
        for (a,i,l),r in sorted(reports.items())])
    save(out/'classes.csv',[dict(id=j,language=x,key=u,forms=int((verbs==j).sum()),
                              near=int(near[j].sum())) for j,(x,u)in enumerate(k,1)])
    save(tmp/'part.csv',[dict(pin=p,family=t,side=i,number=n,language=l,start=a,end=b,dropped=int(z))
              for z,(p,t,i,n,l,a,b)in zip(remove,pars)])
    np.savez(tmp/'base.npz',w=w,verbs=verbs,stop=stop,frequency=frequency,eligible=eligible,near=near)
    print('word types eligible',eligible.sum(axis=1),'attested verb forms',np.sum(verbs!=0,axis=1))

def read(tmp):
    p=[(r['pin'],r['family'],int(r['side']),int(r['number']),r['language'],int(r['start']),int(r['end']),int(r['dropped']))
       for r in csv.DictReader((tmp/'part.csv').open())]
    return p,dict(np.load(tmp/'base.npz'))

def tests():
    # Two paragraphs from one side and a third sharing the octet on a second side.
    w=np.r_[np.tile(np.arange(10),3),np.arange(5,15)].astype('<u4')
    a=np.arange(0,40,10)
    x,n=common(w,a,a+10,np.array([0,0,1,2]))
    assert x.tolist()==[1,1,1,0] and n==3
    assert lang(normalize('از در به محراب می رود').split())=='fa'
    assert lang(normalize('من في الباب').split())=='ar'

if __name__=='__main__':
    tests();prep(*map(Path,sys.argv[1:]))
