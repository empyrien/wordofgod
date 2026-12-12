"""Nearby name and letter pairs. Save addresses only and verify pinned inputs."""
import sys, re, json
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import records,normalize,paragraphs

PAIRS=[('وحيد','واحد'),('وحيد','احد'),('واحد','واحد'),('فريد','واحد'),('حميد','واحد'),
       ('هاء','واو'),('هاء','الف'),('هاء','ياء'),('عدد','هو'),('عدد','واحد')]
WORDS=set(x for pair in PAIRS for x in pair)
WORDS.update('ها يا تسع تسعة تسعه تسعا تسعا نه نهم نهگانه نوزده نوزدهم يازده يازدهم بيست هشت هشتيم هشتم ثماني ثمانيه ثمانية ثمان ثمانيا احد احدا احدی احدي عشر عشرة عشره عشرا عشرين عشرون'.split())
NUMS={'9','11','19','28'}
@lru_cache(maxsize=None)
def forms(t):
    z=set()
    for u in (t,t[1:] if t[0] in 'وف' else t):
        for v in (u,u.removeprefix('ال')):
            if v in WORDS:z.add({'ها':'هاء','يا':'ياء'}.get(v,v))
            if 'ظاهر' in v:z.add('out')
            if 'باطن' in v:z.add('in')
    if t.isdecimal():z.add(str(int(t)))
    if t in ('تسععشر','تسعةعشر','تسعهعشر'):z.add('19')
    if t in ('احدعشر','احديعشر'):z.add('11')
    return frozenset(z)

def tokens(s):
    for n,v in enumerate(re.split(r'(\d+)',s)):
        if n%2:yield str(int(v))
        else:yield from normalize(v).split()

def positions(t):
    d=defaultdict(list)
    a=[forms(w) for w in t]
    for i,u in enumerate(a):
        for k in u:d[k].append(i)
        nxt=i+1
        if nxt<len(t) and t[nxt]=='و':nxt+=1
        v=a[nxt] if nxt<len(t) else set()
        ten=bool(v&{'عشر','عشرة','عشره','عشرا'})
        if u&{'تسع','تسعة','تسعه','تسعا'}:d['19' if ten else '9'].append(i)
        if u&{'نه','نهم','نهگانه'}:d['9'].append(i)
        if u&{'نوزده','نوزدهم'}:d['19'].append(i)
        if u&{'يازده','يازدهم'} or ten and u&{'احد','احدا','احدي'}:d['11'].append(i)
        if ('بيست' in u and v&{'هشت','هشتم'}) or (u&{'ثمان','ثمانيه','ثمانية','ثماني','ثمانيا'} and v&{'عشرون','عشرين'}):d['28'].append(i)
    return d

def rows(t,d):
    for n,(x,y) in enumerate(PAIRS):
        if not d.get(x) or not d.get(y):continue
        for i in d[x]:
            for j in d[y]:
                if i==j or (x==y and i>j) or abs(j-i)>45:continue
                if n>=8 and j!=i+1:continue
                l,r=min(i,j)-20,max(i,j)+20
                def inside(key):return any(l<=k<=r for k in d.get(key,()))
                flags={key for key in NUMS if inside(key)}
                if n<5:
                    if inside('الف') and inside('ياء'):flags.add('AY')
                if n in (5,6,7):
                    for key in ['out','in']:
                        if inside(key):flags.add(key)
                    if any(l<=k<r and k+1 in d.get('هو',()) for k in d.get('عدد',())):flags.add('NH')
                if n in (5,6,7) and (t[i].endswith('ها') or t[j].endswith('يا')):flags.add('short')
                yield n,i,j,flags

def main(f):
    out=[]
    totals=defaultdict(Counter)
    for k,m,b in records(f):
        for p,para in enumerate(paragraphs(b),1):
            if k=='BB00003' and p in (5376,5377):continue
            t=list(tokens(para))
            d=positions(t)
            for n,i,j,flags in rows(t,d):
                a=totals[k[:2]+'-'+str(n)]
                a['pairs']+=1
                a['forward']+=int(j>i)
                a.update(flags)
                full=(n<5 and bool(flags&{'9','28','AY'})) or (n in (5,6,7) and {'in','out'}<=flags and bool(flags&{'NH','11'})) or (n>=8 and '11' in flags)
                if full:a['full']+=1
                if full or (n<5 and '19' in flags) or (n in (5,6,7) and {'in','out'}<=flags):
                    out.append([k,p,n,i+1,j+1,sorted(flags),bool(full)])
    return dict(pairs=PAIRS,totals=totals,hits=sorted(out))
if __name__=='__main__':
    t=list(tokens('تسعة عشر احد عشر هاء و واو ٢٨ بيست و هشت تسع و عشرين'))
    z=positions(t)
    assert z['19']==[0] and z['11']==[2] and z['28']==[7,8]
    d=main(Path(sys.argv[1]))
    p=HERE/'between.json'
    data=json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
    if '--create' in sys.argv:
        with p.open('x') as stream:stream.write(data)
    else:assert data==p.read_text()
    print(len(d['hits']))
    for tag,n in sorted(d['totals'].items()):print(tag,dict(n))
