"""Written letters and numbers in the two passages to ‘Azim.
python3 -B two_times.py RAW PREP OLDER_TSV OUT
A token test. Neither يحيي nor حسين by itself proves a personal name.
"""
import sys
from collections import Counter,defaultdict
from pathlib import Path
from bisect import bisect_left,bisect_right
from cry import books,read,write,fold

FIVE=Path(__file__).resolve().parents[1]/'five-modes-rhyme/catalogue.csv'
TGT='BB00005'
MATCH=dict(t='طاء طا طأ',w='واو',n='تسعة تسعه تسع',s='ستة سته ست ستته',
 two='اثنان اثنين اثنتان اثنتين مراتين مراتان احدهما احداهما',
 john='يحيى يحيي',husayn='حسين',son='ابن بن',full='ابنعلي بنعلي',
 month='شهر شهرا اشهر شهور اشهرا شهورا',birth='ولد ولدا تولد ولدت مولود ولادة ولاده ولادته ولادتهما يولد ولادتي',
 womb='رحم ارحام',first='اول اولا اولين اولون',last='اخر اخرا اخرين اخرون',jesus='عيسي مسيح')
ALL=list(MATCH)+['sonali']
lex=defaultdict(set)
for kind,entries in MATCH.items():
    for term in entries.split():
        for x in ('','و','ف'):
            for y in ('','ال'):lex[x+y+fold(term)].add(kind)


def items(w):
    d={a:[] for a in ALL}
    for i,x in enumerate(w):
        if x in lex:
            for z in lex[x]:d[z].append(i)
    d['sonali']=sorted(set(d['full']) | {i for i in d['son'] if i+1<len(w) and w[i+1]=='علي'})
    return d


def cut(t,a,b):return t[bisect_left(t,a):bisect_right(t,b)]


def additional(w,ref,d,data):
    ps=[int(ref(i).split('.')[0]) for i in range(len(w))]
    for row in read(FIVE):
        lo=bisect_left(ps,int(row['first']))
        hi=bisect_right(ps,int(row['last']))
        sub=dict(day=row['day'],section=row['section'],mode=row['mode'],tokens=hi-lo)
        counts={}
        for kind in ('t','w','n','s','two','john','husayn','sonali','birth','womb','month','jesus'):
            sel=cut(d[kind],lo,hi-1)
            counts[kind]=len(sel)
            for x in sel:data['locations'].append(dict(**sub,kind=kind,pos=ref(x),word=w[x]))
        data['modes'].append(dict(**sub,**counts))
    i=bisect_right(ps,855)
    st={'hidden':'الباطن','shown':'الظاهر','first':'الاول','last':'الاخر'}
    for j in range(i,i+300):
        if any(t in w[j] for t in st.values()) or 'غيب' in w[j]:
            data['following'].append(dict(at=j+1-i,paragraph=ref(j),word=w[j],
                 exact=next((k for k,t in st.items() if w[j]==t),''),
                 wider=next((k for k,t in st.items() if w[j] in (t,'و'+t,'ف'+t)),'')))
    for order in (['hidden','shown','first','last'],['first','last','hidden','shown']):
        u=iter(w[i:i+300])
        print(order,all(any(y==st[k] for y in u) for k in order))


def check(p,q,r,out):
    data=defaultdict(list)
    for base,w,ref in books(p,q,r):
        a,h,f,_=base.values()
        d=items(w)
        info=dict(author=a,work=h,family=f)
        if h==TGT:additional(w,ref,d,data)
        for kind in ('t','w','n','s','john','husayn','sonali'):
            for j in d[kind]:
                data['counts'].append(dict(**info,kind=kind,token=j+1,position=ref(j),form=w[j]))
        for x,z in [('t','w'),('w','t'),('n','s'),('s','n')]:
            for i in d[x]:
                for j in cut(d[z],i+1,i+30):
                    met={k:cut(d[k],j+1,j+60) for k in ALL}
                    inc={k:cut(d[k],i+1,j+60) for k in ALL}
                    both=lambda b:int(bool(b['john'] and (b['husayn'] or b['sonali'])))
                    after=lambda b:int(any(jj<nn for jj in b['john'] for nn in b['husayn']+b['sonali']))
                    raw={k:' '.join(str(t-j) for t in inc[k]) for k in ALL if k not in ['full','son']}
                    data['pairs'].append(dict(**info,kind=x+z,at=ref(i),next=ref(j),left=w[i],right=w[j],
                       distance=j-i,from_first=both(inc),after=both(met),ordered=after(met),
                       all_features=int(bool(after(met) and met['two'])),
                       including_gap=int(bool(after(inc) and inc['two'])),**raw))
        for i in d['john']:
            for key in ['husayn','sonali','jesus']:
                for j in cut(d[key],i-60,i+60):
                    data['people'].append(dict(**info,kind=key,at=ref(i),other=ref(j),form=w[i],target=w[j],
                        offset=j-i,prophet=int(any('نبي' in s for s in w[max(i-2,0):i+3])),
                        **{k:len(cut(d[k],min(i,j)-90,max(i,j))) for k in ['t','w','n','s','two','womb','month','birth']}))
    assert len(data['modes'])==60
    for nm,t in data.items():
        print(nm,len(t))
        if t:write(out/('times-'+nm+'.csv'),' '.join(t[0]),t)
    print('pair counts',Counter((t['author'],t['kind']) for t in data['pairs']))
    print('both',[(t['work'],t['at'],t['kind'],t['ordered']) for t in data['pairs'] if t['from_first']])
    print('following',data['following'][:12])


if __name__=='__main__':check(*map(Path,sys.argv[1:]))
