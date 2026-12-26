"""Vocabulary and reading direction for two forms of six-stage exposition.
python3 -B arcs.py RAW PREP OLDER_TSV OUT [QURAN_JSON]
"""
from six_prophets import all_books,write,Path,sys,Counter,defaultdict,bisect_left,bisect_right
from itertools import product

def forms(s):
    return {p+q+t+r for p in ('','و','ف') for q in ('','ال','ب','بال','ك','كال','ل','لل')
            for t in s.split()for r in ('','ا')}


def lex(items):
    return {a:i for i,d in enumerate(items,1) for a in forms(d)}


SIMPLE=lex(['عقل','نفس','طبيعه','ماده','صوره','جسم'])
PLUS={**SIMPLE,**{s:i for i,d in [(3,'طبيعت'),(5,'صورت'),(6,'بدن')]for s in forms(d)}}
SIM=forms('مثال')
ARC=forms('قوس')
DIR={**{v:1 for v in forms('نزول نزولي نزوليه')},
     **{v:-1 for v in forms('صعود صعودي صعوديه')}}
ORIGINS={'العلل':1,'الاسباب':-1}
CAUSE={p+v:i for p in ('','و','ف') for v,i in ORIGINS.items()}
EXPLAIN=forms('مشروح مشروحه')
CLEAR=forms('مبين مبينه')
DAY=forms('سبت')
SEVEN=forms('سبع سبعه سابع سابعه')
END=forms('كمال اكمال تمام اتمام كمالها كماله تمامه تمامها اكمل تم تمت')
IDENT=ARC|set(CAUSE)|set(PLUS)|SIM
TRIGGER=DAY|SEVEN|END


def columns(items):
    data=defaultdict(list)
    for i,v in items:data[v].append(i)
    for a,k in items:
        for step in (1,-1):
            if not 1<=k+3*step<=6:continue
            positions=[a]
            while True:
                u=k+step*len(positions)
                if not 1<=u<=6:break
                z=data[u];n=bisect_right(z,positions[-1])
                if n>=len(z)or z[n]-a>100:break
                positions.append(z[n])
            if len(positions)>=4:yield positions,k,step


def study(w,ref,base,out):
    z=[(i,x)for i,x in enumerate(w)if x in IDENT]
    arcs=[(i,DIR[w[i+1]])for i,x in z if x in ARC and i+1<len(w)and w[i+1]in DIR]
    causes=[(i,CAUSE[x])for i,x in z if x in CAUSE]
    clean=[(i,SIMPLE[t])for i,t in z if t in SIMPLE]
    broad=[(i,PLUS[t])for i,t in z if t in PLUS]
    sim=[i for i,x in z if x in SIM]
    where=lambda p:' '.join(str(ref(i))for i in p)
    for i,u in arcs:
        opp=[j-i for j,v in arcs if v==-u and abs(j-i)<=300]
        out['cues'].append(dict(**base,start=ref(i),word=i+1,direction=u,other=' '.join(map(str,opp))))
    for mode,items in [('strict',clean),('wider',broad)]:
        if len(items)<4:continue
        for pos,k,d in columns(items):
            a=pos[0];b=pos[-1]
            # Count the full two-word cue inside the pre- or post-interval.
            pre=[(i,v)for i,v in arcs if a-150<=i<=a-2]
            post=[(i,v)for i,v in arcs if b+1<=i<=b+149]
            symbol=[j for j in sim if a-3<=j<=b+3]
            out['words'].append(dict(**base,mode=mode,start=ref(a),end=ref(b),
                ranks=''.join(str(k+d*i)for i in range(len(pos))),direction=d,
                keys=' '.join(str(z+1)for z in pos),locations=where(pos),simile=where(symbol),
                before=where([j for j,v in pre]),after=where([j for j,v in post]),
                inside=where([j for j,v in arcs if a<j<b]),
                cue=pre[-1][1]if pre else '',explanation=post[0][1]if post else ''))
    for ix,(i,k)in enumerate(causes):
        for j,u in causes[ix+1:]:
            if j-i>3:break
            if k==u:continue
            x,y=(i,j)if k==1 else (j,i)
            full=(0<x and 0<y and w[x-1]in EXPLAIN and w[y-1]in CLEAR)
            start=max(0,i-50)
            vals=[t for t in range(start,min(len(w),j+51))if w[t]in TRIGGER]
            out['causes'].append(dict(**base,start=ref(i),end=ref(j),word=i+1,direction=k,
                 full=int(full),distance=j-i,day=where([p for p in vals if w[p] in DAY]),
                 seven=where([p for p in vals if w[p]in SEVEN]),
                 complete=where([p for p in vals if w[p]in END])))


def main(raw,prep,old,out,q=Path('.work/quran.json')):
    grid=defaultdict(list)
    for base,w,ref in all_books(raw,prep,old,q):
        study([t.replace('ة','ه') for t in w],ref,{k:base[k]for k in ('author','work','family')},grid)
    for k,pts in grid.items():
        print(k,len(pts),Counter(z['author']for z in pts))
        write(out/('arcs-'+k+'.csv'),' '.join(pts[0]),pts)


def test():
    res=defaultdict(list)
    words=('في قوس النزولي العقل النفس الطبيعه الماده الصوره والجسم ثم في قوس الصعود '
            'الجسم صورت ماده طبيعت النفس العقل مشروح العلل ومبين الاسباب في يوم السبت').split()
    study(words,str,{},res)
    assert len(res['cues'])==2 and res['causes'][0]['full']==1 and res['causes'][0]['day']
    assert [z['ranks']for z in res['words'] if z['mode']=='strict']==['123456','23456','3456']
    # An additional match spans a change of direction. Keep it visible.
    assert [(z['ranks'],z['cue'],z['inside'])for z in res['words']if len(z['ranks'])==6 and
           z['mode']=='wider']==[('123456',1,''),('654321',1,'11'),('654321',-1,'')]
    assert list(columns([(0,1),(1,2),(2,3),(101,4)]))==[]


if __name__=='__main__':
    test()
    if len(sys.argv)>1:main(*map(Path,sys.argv[1:]))
