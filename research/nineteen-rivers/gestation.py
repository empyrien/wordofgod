"""Location and timing in the two readings of a gestation.
python3 -B gestation.py RAW PREP OLDER_TSV OUT
"""
from two_times import sys,Path,books,fold,write,Counter,defaultdict,items
from bisect import bisect_right
from itertools import accumulate
from collections import deque
import re

LETTERS=['الف','باء','جيم','دال','هاء','واو','زاي','حاء','طاء','ياء','كاف','لام','ميم','نون',
         'سين','عين','فاء','صاد','قاف','راء','شين','تاء','ثاء','خاء','ذال','ضاد','ظاء','غين']
ALIAS={x:i for i,s in enumerate(LETTERS,1) for x in [s,s.rstrip('ء')]}
ALIAS.update({'زا':7,'زاء':7})
def an(s):
    return {p+q+x for p in ('','و','ف') for q in ('','ال') for x in s.split()}


TIME=an('سنة سنه سنوات عام اعوام شهر اشهر شهور ساعة ساعات يوم ايام')
CUES={'john':an('يحي يحيي يحيا'),'husayn':an('حسين'),'title':an('حجة حجه حجتك حجتي'),
      'birth':an('ولد ولدت ولدا تولد يولد مولود ولاده ولادة ولادتهما ارحام'),
      'two':an('مراتين مراتان اثنان اثنين احدهما'),
      'n':an('تسعة تسعه تسع'),'s':an('ستة سته ست ستته'),
      'third':an('ثلث ثلاثة ثلثه ثلاثه ثلثة ثلاث بثلث بثلاث')}
SIG={p+q+x:LETTERS[i-1] for p in ('','و','ف') for q in ('','ال') for x,i in ALIAS.items()}
for k in ('n','s'):
    for x in CUES[k]:SIG[x]=k
ACT={x:t for t,v in CUES.items() for x in v}
QUERIES={'creation':'كينوني(?:ات|ت)الخلق|كينوناتالخلق',
    'complete':'[تي]كملتسعه','nine':'تسعه|التسع','six':'ستته|سته',
    'new':'احسنالمبدعين','makers':'احسنالخالقين','two':'مراتين','seed':'نطفه','flesh':'لحم',
    'john':'يحي[يا]?','child':'ابنعلي|بنعلي','promise':'وعدناك','answer':'اجبناك','love':'احببناك',
    'patient':'اصبرحتي','term':'عنالبيانتسع','elapsed':'تسع[ه]?فاذاقل'}
QUERIES={k:re.compile(x) for k,x in QUERIES.items()}


def cooccurrences(w,ref,info,report):
    s=''.join(w).replace('ة','ه')
    seeds=[(a,k.start()) for a in ('creation','complete') for k in QUERIES[a].finditer(s)]
    if not seeds and not ('عنالبيانتسع' in s or 'وعدناك' in s):return
    off=list(accumulate(map(len,w),initial=0))
    point=lambda i:bisect_right(off,i)-1
    query={k:[point(m.start()) for m in pat.finditer(s)] for k,pat in QUERIES.items()}
    for a,t in seeds:
        i=point(t)
        adj={k:' '.join(str(j-i) for j in val if abs(j-i)<=200) for k,val in query.items()}
        report['creation'].append(dict(**info,found=a,word=i+1,at=ref(i),**adj))
    for i in query['promise']:
        if not any(0<j-i<70 for j in query['patient']+query['term']):continue
        report['promise'].append(dict(**info,word=i+1,at=ref(i),
              **{k:' '.join(str(j-i) for j in v if 0<=j-i<=70) for k,v in query.items()}))


def explore(w,ref,info,report):
    events=[(i,ACT[t]) for i,t in enumerate(w) if t in ACT]
    events+= [(i,'child') for i,t in enumerate(w) if t in an_child and
              ((i+1<len(w) and w[i+1]=='علي') or t.endswith('بنعلي'))]
    events.sort()
    for i,z in events:
        if z not in ('n','s','third'):continue
        for j in range(i+1,min(i+6,len(w))):
            if w[j] in TIME:
                report['times'].append(dict(**info,number=z,at=ref(i),form=w[i],unit=w[j],distance=j-i))
    for i,z in events:
        if z!='john':continue
        window=[(j,k) for j,k in events if abs(j-i)<120]
        pivot={'john':i}
        for j,k in window:
            if k in ('birth','third','two'):continue
            pivot[k]=j
            if all(t in pivot for t in ('n','s')) and any(t in pivot for t in ('husayn','child','title')):
                if any(max(i,pivot['n'],pivot['s'],pivot[t])-min(i,pivot['n'],pivot['s'],pivot[t])<120
                       for t in ('husayn','child','title') if t in pivot):
                    report['birth'].append(dict(**info,word=i+1,at=ref(i),form=w[i],
                        **{t:' '.join(str(q-i) for q,y in window if y==t) for t in [*CUES,'child']}))
                    break


an_child=an('ابن بن ابنعلي بنعلي')


def run(raw,prep,older,out):
    data=defaultdict(list)
    agg=defaultdict(Counter)
    for base,w,ref in books(raw,prep,older):
        a,h,f,_=base.values()
        key=dict(author=a,work=h,family=f)
        cooccurrences(w,ref,key,data)
        explore(w,ref,key,data)
        arms=Counter()
        for i,t in enumerate(w):
            if t not in SIG:continue
            s=SIG[t]
            arms[s]+=1
            for j in range(max(i-6,0),min(i+7,len(w))):
                if 'ثمر' not in w[j]:continue
                arms[s,'hit']+=1
                data['fruit'].append(dict(**key,at=ref(i),kind=s,sign=t,word=ref(j),fruit=w[j],offset=j-i))
        for signal in LETTERS+['n','s']:
            for flag in (0,1):
                if flag and h in ('BB00005','BB00206'):continue
                z=agg[a,flag,signal]
                z['works']+=arms[signal]>0
                z['tokens']+=arms[signal]
                z['yes']+=arms[signal,'hit']>0
    for (a,flag,s),v in sorted(agg.items()):
        t=dict(author=a,without_two=flag,kind=s,**v)
        data['rates'].append(t)
        if flag and s in ('واو','طاء','n','s') and a in ('BB','BH'):print(*t.values())
    for k,t in data.items():
        if t:write(out/('gestation-'+k+'.csv'),' '.join(t[0]),t)
        print(k,len(t))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
