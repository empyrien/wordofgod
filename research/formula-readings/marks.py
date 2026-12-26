"""Fixed letter-introduction census. python3 -B marks.py RAW OUTPUT"""
from measure import R, primary, fold, sys, Path, Counter, write, json
import importlib.util

spec=importlib.util.spec_from_file_location('old_names',R/'letter-meanings/extract.py')
lex=importlib.util.module_from_spec(spec)
spec.loader.exec_module(lex)
sys.path.insert(0,str(R/'numbered-copies'))
from part_one import distance

NAMES={article+fold(name):c for name,c in lex.NAME.items() for article in ('','ال')}
NAMES.update({'نقطة':'*','النقطة':'*'})
HOLY='بسماللهالامنعالاقدس'
COMMON='بسماللهالرحمنالرحيم'
TITLES=('BB00057','BB00201')
CUTS=(2,4,8,12,17,18,19)


def read(ps):
    n=0
    inc=[]
    marks=[]
    for p,w in ps:
        for i,x in enumerate(w):
            if x in ('بسم','باسم') and i+4<=len(w):
                name=''.join(w[i:i+4])
                if len(name)==19:inc.append((n+i+1,p,name))
            if x=='حرف':
                t=w[i+1] if i+1<len(w) else ''
                marks.append((n+i+1,p,i+1,t,NAMES.get(t,'?')))
        n+=len(w)
    return inc,marks


def series(row,limit):
    block=[]
    for site in row:
        if site[-1]=='?' or (limit and block and site[0]-block[-1][0]>limit):
            if block:yield block
            block=[]
        if site[-1]!='?':block.append(site)
    if block:yield block


def targets(src):
    for length in (19,18):
        if abs(len(src)-length)>1:continue
        phrase=src
        if length==19 and src.startswith('*'):phrase='ب'+src[1:]
        if '*' not in phrase:yield length,phrase


def compare(h,records,names,limit):
    own,row=records
    for b in series(row,limit):
        for i in range(len(b)):
            for k in (17,18,19):
                t=b[i:i+k]
                if len(t)!=k:continue
                readout=''.join(v[-1] for v in t)
                for length,phrase in targets(readout):
                    for inv in names:
                        d=distance(phrase,inv[-length:])
                        if d>1:continue
                        first=min((j for j,p,v in own if v==inv),default=None)
                        yield dict(work=h,limit=limit,word=t[0][0],last=t[-1][0],
                           paragraph=t[0][1],end=t[-1][1],n=k,marks=readout,target=inv,
                           target_size=length,distance=d,relation=('opening' if first==1 else
                            'internal' if first is not None else 'external'),
                           location=first if first is not None else '')


def local(data,names):
    for key in TITLES:
        inc,row=data[key]
        assert inc[0][0]==1 and inc[0][2]==HOLY
        seq=''.join(v[-1]for v in row).removeprefix('*')
        for variant,text in ([('as_typed',seq),('reading_sin',seq.replace('?','س')),
                    ('prior_photo',seq.replace('?','س')[:-1]+'دس')]
                    if key=='BB00057' else [('as_typed',seq)]):
            for n in (19,18):
                opts=[(distance(text,v[-n:]),v)for v in names]
                d=min(cost for cost,_ in opts)
                for cost,inv in opts:
                    if cost==d or inv in (HOLY,COMMON):
                        x=inv[-n:]
                        miss=[i+1+(19-n) for i in range(n) if x[:i]+x[i+1:]==text]
                        yield dict(work=key,variant=variant,letters=text,target=inv,length=n,distance=cost,
                            closest=int(cost==d),possible_missing=' '.join(map(str,miss)),
                            last_five=int(x[-5:]==text[-5:]),position_matches=sum(a==b for a,b in zip(x,text)))


def run(raw,out):
    assert len(HOLY)==len(COMMON)==19
    assert NAMES['الها']=='ه' and NAMES['الالف']=='ا' and NAMES.get('اسين','?')=='?'
    assert list(targets('*'+HOLY[1:]))==[(19,HOLY)]
    assert len(list(series(read([(1,'حرف الف حرف مجهول حرف ميم'.split())])[1],120)))==2
    assert not list(targets('ا'+'*'*18))
    data={};all_inv=Counter();checks=Counter()
    bookrows=[]
    for h,f,lang,ps in primary(raw):
        inc,marks=read(ps)
        data[h]=inc,marks
        all_inv.update(v for i,p,v in inc)
        checks[h[:2],'total']+=1
        checks[h[:2],'initial']+=int(bool(inc and inc[0][0]==1))
        if not marks:continue
        n=sum(v[-1]!='?' for v in marks)
        m=Counter(v[-1] for v in marks)
        bs={}
        for length,lab in [(120,'local'),(0,'whole')]:
            bs[lab]=max([0]+[len(b) for b in series(marks,length)])
        a=dict(work=h,family=f,introductions=len(marks),readable=n,points=m['*'],unknown=m['?'],**bs)
        bookrows.append(a)
        for tag,k in [('sparse',n),*bs.items()]:
            for c in CUTS:checks[h[:2],tag+str(c)]+=int(k>=c)
        if h in TITLES:
            print(h,[(p,t,z)for i,p,j,t,z in marks])
    inv=sorted(all_inv)
    near=[r for h,rec in data.items() for n in (120,0) for r in compare(h,rec,inv,n)]
    table=[dict(author=a,**{key:checks[a,key] for key in ('total','initial',*(
        t+str(c)for t in ['local','whole','sparse']for c in CUTS))})for a in ('BB','BH','AB')]
    for name,rows in [('matches',near),('coverage',table),('lengths',bookrows),
              ('alternatives',list(local(data,inv)))]:
        write(out/('letters-'+name+'.csv'),rows)
    print('invocations',len(inv),sum(all_inv.values()),'works',len(data))
    print('near',len(near),Counter(r['work']for r in near))
    print(*table,sep='\n')
    info=dict(distinct=len(inv),tokens=sum(all_inv.values()),works=len(data),
          coverage=len(bookrows),named=all_inv[HOLY],standard=all_inv[COMMON])
    (out/'letters.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
