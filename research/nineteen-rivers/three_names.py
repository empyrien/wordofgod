"""Test graphic coincidences of the noun and first closing form.
python3 -B three_names.py RAW OUT
"""
from motion import forms,fold,read,write,Counter,defaultdict,Path,sys,itertools
from positions import MASTER,raw_text
from echo import sequence

MAX=19
SPECIAL='BH11741'


def table(raw):
    v=raw_text(raw,'BB00016')
    for j,r in enumerate(read(MASTER),1):
        p=int(r['BB00016_paragraph'])
        w=v[p]
        a,b=fold(r['noun']),fold(r['closing_1'])
        i=next(i for i,x in enumerate(w[:16]) if fold(x)==a)
        assert fold(w[-4])=='كان'
        assert fold(w[-3]) in (b,b+'ا')
        yield dict(row=j,unit=(j-1)//19+1,paragraph=p,first=i+1,closing=len(w)-2,entry=w[i],
               word=w[-3],noun=a,name=b,same=int(r['noun']==r['closing_1']),
               literal=int(w[i]==w[-3]),folded=int(a==fold(w[-3])),
               case_alif=int(fold(w[-3])==a+'ا'))


def targets(rows):
    result={}
    for k in range(1,20):
        group=[r['noun'] for r in rows if r['unit']==k and r['same']]
        assert len(set(group))==len(group)
        if len(group)>=3:
            result[k,'whole']=group
            if len(group)>3:result[k,'three']=group[:3]
    return result


def options(t,conj):
    if conj:return forms(t,False)
    return (t,t[2:]) if t.startswith('ال') else (t,)


def window(w,maps,conj):
    """Every consecutive window among observed hits for each template.
    Do not omit intervening hits from that set. Cases where one token
    could denote two items of a set would be ambiguous and must be flagged.
    """
    locations=defaultdict(list)
    for i,s in enumerate(w):
        for v in options(s,conj):
            for group,j in maps.get(v,()):
                assert not locations[group] or locations[group][-1][0]!=i
                locations[group].append((i,j))
    for key,hits in sorted(locations.items()):
        n=key[-1]
        for m in range(len(hits)-n+1):
            z=hits[m:m+n]
            if z[-1][0]-z[0][0]>=MAX:continue
            if len({idx for _,idx in z})==n:yield key,z


def index(t):
    out=defaultdict(list)
    for (g,name),seq in t.items():
        for j,x in enumerate(seq,1):out[x].append(((g,name,len(seq)),j))
    return out


def verify():
    a=index({(1,'whole'):['بهاء','جمال','كمال']})
    def hits(s,c=0):return list(window(s.split(),a,c))
    assert len(hits('البهاء من الجمال ثم الكمال'))==1
    assert not hits('بهاء وجمال وكمال') and hits('بهاء وجمال وكمال',1)
    assert not hits('بهاء جمال جمال كمال')
    assert len(hits('جمال بهاء كمال بهاء جمال'))==2
    assert hits('بهاء جمال '+'يا '*16+'كمال')
    assert not hits('بهاء جمال '+'يا '*17+'كمال')


def run(raw,out):
    verify()
    rows=list(table(raw))
    print('literal, same after folding, same with case rules',
           [sum(r[k] for r in rows) for k in ('literal','folded','same')])
    t=targets(rows)
    m=index(t)
    meta={r['pin']:r for r in read(raw/'records.csv')}
    families={meta[k]['family'] for k in (SPECIAL,'BB00016')}
    hits=[]
    n=Counter()
    for h,blocks in sequence(raw):
        family=meta[h]['family']
        for p,w in blocks:
            if len(w)<3:continue
            f=list(map(fold,w))
            for conj in [0,1]:
                for (unit,mode,k),z in window(f,m,conj):
                    order=[j for i,j in z]
                    order_text=''.join(map(str,order))
                    hits.append(dict(author=h[:2],work=h,family=family,paragraph=p,conj=conj,
                       unit=unit,which=mode,n=k,positions=' '.join(str(i+1) for i,j in z),
                       width=z[-1][0]-z[0][0]+1,order=order_text,correct=int(order==sorted(order)),
                       outside=int(family not in families)))
                    if family not in families:n[h[:2],conj,unit,mode,order_text]+=1
    totals=[]
    for (unit,name),group in t.items():
        label=''.join(str(i+1) for i in range(len(group)))
        for a in ('BB','BH','AB'):
            for conj in [0,1]:
                order_count={}
                for q in itertools.permutations(label):
                    s=''.join(q)
                    order_count[s]=n[a,conj,unit,name,s]
                totals.append(dict(unit=unit,which=name,words=' '.join(group),author=a,conj=conj,
                         all_orders=sum(order_count.values()),correct=order_count[label],
                         positive_orders=' '.join(k+'='+str(v) for k,v in order_count.items() if v)))
    print(len(t),len(hits))
    for r in totals:
        if r['all_orders']:print(*r.values())
    for name,data in [('rows',rows),('hits',hits),('totals',totals)]:
        write(out/f'choices-{name}.csv',' '.join(data[0]),data)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
