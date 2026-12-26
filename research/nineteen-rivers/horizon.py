"""Rising and setting. Test written continuations, then inventory related clauses.
python3 -B horizon.py RAW PREPARED OLDER_TSV OUT
"""
import re,sys
from pathlib import Path
from collections import Counter,defaultdict
from bisect import bisect_left,bisect_right
from itertools import accumulate
from cry import books,lexicon,dictionaries,clauses,read,write,fold
from positions import raw_text
from two_peacocks import articles

RISE='BB00240'
SET='BB00017'
CITE='BH01771'
AFTER='الورقاء بالثناء و جلت النهار بالضياء و طلع الفجر بالخيط الدري البيضاء و استقام على العرش نور الحمراء'
BEFORE='اذا غن الديك في ارض العماء'
FORECASTS=('نقر الناقور','نقر في الناقور')
WARNING={'اياكم','فاياكم'}
FORMS=['غن','صاح','غنت','تشهق']
COLOUR=re.compile('ابيض|بيضا|حمر|احمر|سفيد|سپيد|سرخ|حمرا')
FIXED={'cry_rise':'تشهق الطاوس عند مطلع السرطان','cry_rise2':'تشهق الطاووس عند مطلع السرطان',
       'sing_rise':'غن الديك في ارض العماء','call_rise':'صاح الديك في ارض العماء',
       'sing_other':'غنت الطيور في جو الهواء','call_other':'صاح الطيور في جو الهواء',
       'setting':'عند افول السرطان','rising':'عند مطلع السرطان','land':'في ارض الظهور',
       'trumpet':'نقر الناقور','trumpet_q':'نقر في الناقور',
       'dove':'غنت الورقاء بالثناء و جلت النهار بالضياء','dark':'اضاء الديجور'}


def match(w,ref,base,rows):
    s=''.join(w)
    ix=None
    for kind,phrase in FIXED.items():
        t=fold(phrase)
        if t not in s:continue
        if ix is None:ix=list(accumulate(map(len,w),initial=0))
        for m in re.finditer(t,s):
            i=bisect_right(ix,m.start())-1
            j=bisect_left(ix,m.end())-1
            rows.append(dict(**base,phrase=kind,first=ref(i),last=ref(j),
                token=i+1,end=j+1,extra_left=m.start()-ix[i],extra_right=ix[j+1]-m.end()))


def before(w,i):
    return 'Q' if i>1 and w[i-1]=='في' and w[i-2].endswith('نقر') else (
           'N' if i and w[i-1].endswith('نقر') else '')


def trials(raw,out):
    w={key:list(map(fold,raw_text(raw,key)[p])) for key,p in ((RISE,8),(CITE,3),(SET,13))}
    rows=[]
    for h in (RISE,CITE):
        t=w[h]
        start=t.index('غنت',t.index('السرطان'))+1
        pred=list(map(fold,AFTER.split()))
        a=''.join(t[start:])
        count=0
        first=None
        for k,x in enumerate(pred,1):
            y=t[start+k-1]
            n=len(x)
            if first is None and x!=y:first=k
            rows.append(dict(work=h,k=k,expected=x,observed=y,ok=int(x==y),
                no_space=int(x==a[count:count+n])))
            count+=n
        if h==CITE:assert first is None
        j=next(i for i,x in enumerate(t) if x=='الديك')
        print(h,'start',start+1,'first miss',first,'earlier match',t[j-2:j+4]==BEFORE.split())
    write(out/'horizon-forecast.csv',' '.join(rows[0]),rows)
    t=w[SET]
    assert t[19:22]==['في','ارض','الظهور']
    print(SET,'end',t[16:19], 'direct',any(t[19-len(k.split()):19]==k.split() for k in FORECASTS),
       'trumpet',any('ناقور' in k for k in t[:19]), 'warning',bool(WARNING.intersection(t[:19])),
       'joined', 'اياكم' in ''.join(t[:19]))


def run(raw,prep,older,out):
    trials(raw,out)
    _,__,birds=dictionaries(clauses(raw))
    pairs={k:name for name in ('ديك','طيور') for k in articles(name)}
    birds.update({x:'B' for q in ('طيور','طير') for x in articles(q)})
    act={x:'G' for x,c in lexicon().items() if c=='G'}
    act.update({p+x:'C' for p in ('','و','ف') for x in 'صاح صاحت يصيح تصيح صياح'.split()})
    data=defaultdict(list)
    periods={r['PIN']:r['Period'] for r in read(raw/'catalog.csv')}
    for base,w,ref in books(raw,prep,older):
        h=base['work']
        info=dict(author=base['author'],work=h,family=base['family'])
        match(w,ref,info,data['text'])
        where=defaultdict(list)
        for i,x in enumerate(w):
            if x in pairs:
                for j in (i-1,i+1):
                    if 0<=j<len(w) and w[j] in act:
                        data['actions'].append(dict(**info,period=periods.get(h,''),
                            pos=ref(i),next_to=ref(j),animal=pairs[x],word=x,
                            action=act[w[j]],form=w[j],offset=j-i))
            if 'سرطان' in x:where['C'].append(i)
            if 'ديجور' in x:where['D'].append(i)
            if 'ناقور' in x:where['T'].append(i)
        if not where:continue
        occ=[(i,x,birds[x]) for i,x in enumerate(w) if x in birds]
        for k,ls in where.items():
            for i in ls:
                nearby=lambda name,dist:[j for j in where.get(name,[]) if abs(j-i)<=dist]
                distance=lambda name,d:' '.join(str(j-i) for j in nearby(name,d))
                group=[(j,y,b) for j,y,b in occ if abs(j-i)<=(100 if k=='C' else 60)]
                light=bool(i and 'ضاء' in w[i-1])
                data['terms'].append(dict(**info,category=k,pos=ref(i),index=i+1,form=w[i],
                   trumpet=before(w,i) if k=='T' else '',light=int(light),T24=distance('T',24),
                   D24=distance('D',24),other=distance('C',100),birds60=sum(abs(j-i)<=60 for j,_,_ in group),
                   birds=len(group),samples=' '.join(str(j-i)+'/'+y for j,y,_ in group)))
                if k!='C':continue
                for j,y,b in group:
                    if b!='P':continue
                    col=[str(t-j)+'/'+w[t] for t in range(max(0,j-50),min(j+51,len(w))) if COLOUR.search(w[t])]
                    data['colour'].append(dict(**info,anchor=ref(i),peacock=ref(j),prev=w[j-1] if j else '',
                            birds=len(group),colours=' '.join(col)))
    for k,rows in sorted(data.items()):
        print(k,len(rows))
        if rows:write(out/('horizon-'+k+'.csv'),' '.join(rows[0]),rows)
    print('caller and singer',Counter((r['author'],r['animal'],r['action']) for r in data['actions']))
    print('pair',[(r['work'],r['pos']) for r in data['terms'] if
                      r['category']=='D' and r['light'] and r['T24']])
    for a in ('BH','BB','AB','MS','SK','SA'):
        print(a,Counter((r['trumpet'] or '-') for r in data['terms'] if r['category']=='T' and r['author']==a))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
