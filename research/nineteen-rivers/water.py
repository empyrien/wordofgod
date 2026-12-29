"""Find the six named substances and seven-day runs in the same texts.
Usage: python3 -B water.py RAW PREP OLDER_TSV OUT [QURAN_JSON]
"""
from six_prophets import PRE,EXT,Path,sys,write,Counter,defaultdict,all_books,bisect_right,bisect_left


DAYS=['الاحد','الاثنين','الثلاثاء الثلثاء الثلاثا الثلثا','الاربعاء الاربعا','الخميس','الجمعه','السبت']
DAY={p+d+v:i for i,s in enumerate(DAYS,1) for v in s.split()for p in ('','و','ف','ب','ل','ك')
        for d in ('','يوم')}


def forms(s):
    return {p+a+w+t for p in ('','و','ف') for a in ('','ال')for w in s.split()for t in ('','ا')}


FULL=forms('كمال اكمال تمام اتمام')
PART={k:forms(k) for k in 'ماء رقيق الوجهين ابيض غليظ اصفر احمر انفحه نون وقايه خلق اخر'.split()}
PART['الوجهين']=forms('وجهين')
PART['ذو']=forms('ذو ذا ذي')
RULES=['ماء رقيق ذو الوجهين','ماء ابيض غليظ','ماء ابيض رقيق','ماء اصفر','ماء احمر','انفحه']
WATER=PART['ماء']|PART['انفحه']
ADJ=PART['ابيض']|PART['ذو']
CLUE=PART['نون']
STEPS=EXT.copy()
for i,v in enumerate(['نطفه','علقه','مضغه','عظام','لحم كساء','روح'],1):
    for w in forms(v):STEPS[w]=i
STARTS=WATER|ADJ|CLUE


def at(w,i,seq):
    return i+len(seq)<=len(w)and all(w[i+j] in PART[k]for j,k in enumerate(seq))


def run(values,keys,span,ext=0,control=False):
    dat=defaultdict(list)
    for i,x in values:dat[x].append(i)
    for start in dat[keys[0]]:
        rr=[start]
        for z in keys[1:]:
            ls=dat[z]
            u=bisect_right(ls,rr[-1])
            if u>=len(ls):break
            rr.append(ls[u])
        if len(rr)!=len(keys):continue
        if not ext:
            if rr[-1]-start<=span:yield rr
        elif rr[-2]-start<=span:
            if rr[-1]-rr[-2]<=ext:
                yield rr
            elif control:
                for x in dat[keys[-2]]:
                    if x<=rr[-2] or x-start>span:continue
                    ends=dat[keys[-1]]
                    j=bisect_right(ends,x)
                    if j<len(ends) and ends[j]-x<=ext:
                        yield rr[:-2]+[x,ends[j]]
                        break


def inspect(w,ref,base,rows,control=False):
    items=[]
    loose=[]
    nun=[]
    for i,x in enumerate(w):
        if x not in STARTS:continue
        if x in WATER:
            for k,q in enumerate(RULES,1):
                if at(w,i,q.split()):items.append((i,k))
        elif x in ADJ:
            for k,v in enumerate([['ذو','الوجهين'],['ابيض','غليظ'],['ابيض','رقيق']],1):
                if at(w,i,v):loose.append((i,k))
        elif x in CLUE and at(w,i,['نون','وقايه']):nun.append(i)
    days=[(i,DAY[t]) for i,t in enumerate(w) if t in DAY]
    rnd=[(start,r)for start in range(1,8) for r in run(days,
               [(start-1+j)%7+1 for j in range(7)],250,100,control)] if len(days)>=7 else []
    if not (items or loose or nun or rnd):return
    where=lambda ix:' '.join(str(ref(i))for i in ix)
    pos=lambda ix:' '.join(str(i+1)for i in ix)
    ns=sorted(nun)
    done=FULL if not control else FULL|{p+t+a+k for p in ('','و','ف')for t in ('ب','ل','ك')
                                 for a in ('','ال')for k in ('كمال','اكمال','تمام','اتمام')}
    near=lambda j,xs,gap:[i for i in xs if abs(j-i)<=gap]
    if items:
        for i,k in items:
            right=[(j,v)for j,v in items if i<=j<=i+100]
            s=''.join(str(v)for j,v in right)
            rennet=[j for j,v in items if v==6 and 0<abs(i-j)<=200] if k!=6 else []
            rows['labels'].append(dict(**base,first=ref(i),word=i+1,label=k,order=s,
                  positions=pos([j for j,v in right]),kinds=len(set(s)),rennet=where(rennet),
                  nun=where(near(i,nun,200))))
    for i,k in loose:
        rows['adjectives'].append(dict(**base,at=ref(i),word=i+1,label=k,
                water=int(i>0 and w[i-1]in PART['ماء']),neighbours=where([j for j,v in loose
                     if v!=k and abs(j-i)<=100])))
    for i in nun:
        rows['nun'].append(dict(**base,at=ref(i),word=i+1,nearby_days=where([j for j,v in days
                                  if abs(j-i)<=500]),water=where(near(i,[j for j,v in items],500))))
    if not rnd:return
    props=[(i,PRE[t])for i,t in enumerate(w)if t in PRE]
    human=[(i,STEPS[t])for i,t in enumerate(w)if t in STEPS]
    for i,t in enumerate(w):
        if t in PART['خلق'] and i+1<len(w) and w[i+1]in PART['اخر']:human.append((i,6))
    human.sort()
    for k,x in rnd:
        a=x[0];b=x[-1]
        end=[i for i in range(max(0,b-12),min(len(w),b+13)) if w[i] in done]
        d=dict(**base,day=k,first=ref(a),last=ref(b),positions=pos(x),duration=b-a,
               completion=where(end),nun=where(near(a,ns,500)))
        for tag,zs in [('water',items),('names',props),('body',human)]:
            close=[(i,t)for i,t in zs if abs(i-a)<=500]
            complete=list(run(close,range(1,7),100 if tag=='water'else 1000))
            d[tag]=where(complete[0])if complete else ''
            d[tag+'_near']=''.join(str(t)for i,t in close)
        rows['days'].append(d)


def forecast(old,out):
    words=next(l.split()[2:] for l in old.open()if l.startswith('SK139\t59\t'))
    def hits(q,cap):return [j+1 for j,t in enumerate(words[:cap]) if q in t]
    dst=[]
    for q,n in [('زوال',200),('عقل',1072),('سابع',1072),('قائم',1072),('قايم',1072)]:
        dst.append(dict(term=q,limit=n,at=' '.join(map(str,hits(q,n)))))
    for j in range(1,8):
        dst.append(dict(term=j,limit=200,at=' '.join(str(k)for k,t in enumerate(words[:200],1)
                     if DAY.get(t.replace('ة','ه'))==j)))
    write(out/'water-forecast.csv','term limit at',dst)


def test():
    z=defaultdict(list)
    words='الماء الرقيق ذو الوجهين والماء الابيض الغليظ والماء الابيض الرقيق والماء الاصفر والماء الاحمر والانفحه'.split()
    inspect(words+['الاحد','الاثنين','الثلثا','الاربعاء','الخميس','الجمعه','السبت','الكمال'],str,{},z)
    assert z['labels'][0]['order']=='123456' and z['days'][0]['completion']=='22'
    tricky=[(0,1),(20,2),(30,3),(40,4),(68,5),(90,6),(241,6),(322,7)]
    assert not list(run(tricky,range(1,8),250,100))
    assert list(run(tricky,range(1,8),250,100,True))==[[0,20,30,40,68,241,322]]
    assert len(z['adjectives'])==3 and z['days'][0]['water']=='0 4 7 10 12 14'
    for u,v,n in [(250,100,1),(251,100,0),(250,101,0)]:
        s=[(i,j)for j,i in enumerate([0,4,20,99,200,u,u+v],1)]
        assert len(list(run(s,range(1,8),250,100)))==n


def study(raw,prep,old,out,q=Path('.work/quran.json'),mode=None):
    if not mode:forecast(old,out)
    rows=defaultdict(list)
    for base,w,ref in all_books(raw,prep,old,q):
        inspect([x.replace('ة','ه')for x in w],ref,
                {k:base[k] for k in ('author','work','family')},rows,bool(mode))
    for k,entries in rows.items():
        if mode and k!='days':continue
        write(out/(('again-' if mode else 'water-')+k+'.csv'),' '.join(entries[0]),entries)
        print(k,len(entries),Counter(d['author'] for d in entries))


if __name__=='__main__':
    test()
    if len(sys.argv)>1:study(*map(Path,sys.argv[1:]))
