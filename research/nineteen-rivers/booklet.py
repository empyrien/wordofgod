"""Check the words surrounding a Persian booklet, including a reused introduction.
python3 -B booklet.py RAW PREP ADDITIONAL_TABLETS_XHTML OUTPUT [PRIVATE_NOTES]
The web text is a second edition to compare, not a second set of observations.
"""
from collections import Counter,defaultdict
from pathlib import Path
from bisect import bisect_right
from difflib import SequenceMatcher
from hashlib import sha256
import xml.etree.ElementTree as ET
import re,sys
from springs import read,write,fold,corpora

LETTER='BH00843'
CAT='570416494'
DIGEST='238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7'
FRAMES={
    'letters':r'(?:علم|علوم|فن|صنع[ةه])(?:ال)?(?:حروف|حرف|احرف)',
    'form':r'(?:علم|علوم|فن|صنع[ةه])(?:ال)?(?:هيكل|هياكل|هياكيل|طلسم|طلسمات|طلاسم)',
    'booklet':r'جزو[هة]|جزوء|جزوئي|جزويي|جزوي|جزوات|كراس[ةه]|كتابچ[هة]|صحيفچ[هة]',
    'master':r'منجمباش|رييسالمنجم|رييسمنجم|منجم[يا]?تفرش',
    'concealed':r'(?:عمل|علم|امر|صنعت|فقر[ةه]|عمليه)(?:ال)?(?:مكنون|مكتوم)',
    'relation':r'(?:علم|علوم)(?:ال)?(?:اعداد|عدد|ارقام|رقم|ابجد|جفر|تكسير|تقطيع|تعويذ|حساب|تعويذات)',
    'precedent':r'خلقالما[ءي]?منبيانه|قدكانالخادمالفاني|العبدالفانيمشغول',
    'commission':r'(?:لوح|ورق[ةه]|جزو[ةه]|رسال[ةه]|كتاب)(?:ال)?(?:فارسي|بزبانفارسي|بلسانفارسي|بلسانپارسي|بلسانالفارسي)',
}
FRAME=re.compile('|'.join('(?P<'+k+'>'+s+')' for k,s in FRAMES.items()))
# Include windows in which descriptive and technical words are separated.
ANCHOR=re.compile('هيكل|هياكل|جزوه|جزوي|طلس|طلاسم|حروف|احرف|مكتوم|مكنون|منجم')
ALSO=re.compile('ارسال|فرستاد|فارس|پارس|جزو[ةه]|بزبان|منجم|تفرش|استنس|استنساخ|تسطير|ترقيم|طلس|طلاسم')
PREC=re.compile('(?:^|[فولب])(?:كتاب|رساله|لوح|اوراق|علم|فن|ورقه|الواح|مراسله)$')


def online(file):
    assert sha256(file.read_bytes()).hexdigest()==DIGEST
    for i,p in enumerate(ET.parse(file).findall('.//{*}p'),1):
        ids=[e.get('id') for e in p if e.get('id')]
        yield i,ids[0] if ids else '',list(filter(None,map(fold,''.join(p.itertext()).split())))


def targets(w):
    offsets=[]
    i=0
    for t in w:
        offsets.append(i)
        i+=len(t)
    seen=set()
    for match in FRAME.finditer(''.join(w)):
        k=bisect_right(offsets,match.start())-1
        if k<0:continue
        seen.add(k)
        yield k,match.lastgroup
    for k,t in enumerate(w):
        if k in seen or not ANCHOR.search(t):continue
        lo,hi=max(0,k-12),k+13
        if any((ALSO.search(x) or PREC.fullmatch(x)) and n!=k for n,x in enumerate(w[lo:hi],lo)):
            yield k,'near'


def compare(local,ref,out,f):
    # For every paragraph check up to the 16 strongest candidates by *distinct*
    # matching 18-character substrings. Measure the full length at both ends.
    lookup=defaultdict(set)
    def windows(t):
        return {t[i:i+18] for i in range(len(t)-17)}
    online_text={}
    for i,(uid,w) in ref.items():
        v=''.join(w)
        online_text[i]=v
        if len(v)<18:continue
        for t in windows(v):lookup[t].add(i)
    table=[]
    for (h,p),words in sorted(local.items()):
        z=''.join(words)
        c=Counter(i for t in sorted(windows(z)) for i in sorted(lookup.get(t,())))
        picks=[i for i,m in c.most_common(16)]
        if h==LETTER and p==2:assert ref[picks[0]][0]==CAT
        if not picks:continue
        variants=[]
        for j in picks:
            v=online_text[j]
            fits=SequenceMatcher(None,z,v,autojunk=False).get_matching_blocks()
            longest=max(m.size for m in fits)
            total=sum(m.size for m in fits)
            variants.append((total/(len(z)+len(v)),longest,total,-j))
        r,k,m,z0=max(variants)
        j=-z0
        table.append(dict(id=h,p=p,letters=len(z),official=ref[j][0],paragraph=j,
                          reference_letters=len(online_text[j]),longest=k,common=m,
                          shared_windows=c[j],pairs=len(c)))
        if f and k>=34:
            print('join',h,p,j,ref[j][0],k,m,len(z),len(online_text[j]),file=f)
    write(out/'correspondence.csv',' '.join(table[0]),table)


def main(raw,prep,file,out,private=None):
    meta={r['PIN']:r for r in read(raw/'catalog.csv')}
    people={k for k,r in meta.items() if re.search('munajj|munaj|monaj|tafrish|tafr[ií]sh|tafresh|astrolog',
                                                   r['Recipient'],re.I)}
    person={k for k in people if meta[k]['Recipient']==meta[LETTER]['Recipient']}
    out.mkdir(exist_ok=True,parents=True)
    ref={i:(uid,w) for i,uid,w in online(file)}
    f=private.open('w') if private else None
    pop=Counter()
    words_in={}
    local=defaultdict(list)
    rows=[]
    def consider(src,h,w,pos):
        pop[src]+=1
        for i,tag in sorted(targets(w)):
            p,j=pos[i] if pos else ('','')
            row=dict(site=len(rows)+1,source=src,id=h,paragraph=p,word=j,place=i+1,
                     hit=tag,recipient=int(h in person),wider=int(h in people))
            rows.append(row)
            if f:print(row['site'],src,h,p or 0,tag,' '.join(w[max(0,i-16):i]+['['+w[i]+']']+w[i+1:i+25]),file=f)
    for src,h,w,pos in corpora(raw,prep):
        consider(src,h,w,pos)
        if h not in people:continue
        words_in[h]=len(w)
        if h in person:
            for (p,k),t in zip(pos,w):local[h,p].append(t)
    for i,(uid,w) in ref.items():
        consider('additional',uid,w,[(i,k+1) for k in range(len(w))])
    write(out/'booklet.csv',' '.join(rows[0]),rows)
    compare(local,ref,out,f)
    if f:f.close()
    print(pop,'exact recipients',len(person),'broader',len(people))
    roster=[]
    for h in sorted(people):
        m=meta[h]
        roster.append(dict(id=h,recipient=int(h in person),date=m['Date'],period=m['Period'],
                           language=m['Language'],words=words_in.get(h,0),
                           hits=' '.join(str(i['site']) for i in rows if i['id']==h)))
    write(out/'roster.csv',' '.join(roster[0]),roster)
    print(Counter(r['hit'] for r in rows))
    print('forms',[(r['id'],r['paragraph']) for r in rows if r['hit']=='form'][:32])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
