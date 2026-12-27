"""Construct anonymous excerpts before opening the route and date key.
python3 -B physician.py COLLECTION PRIVATE
"""
import csv,io,sys,re,random
from collections import Counter,defaultdict
from pathlib import Path
from itertools import accumulate
from hashlib import sha256
from bisect import bisect_left,bisect_right
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'partial-inventory'))
import inventory as inv
SEED=271186
ANCHOR='BH01319'
TITLE=('طبيب','اطبا','حكيم','دكتر')
SENDING=('ارسل','يرسل','ترسل','نرسل','ارسال','مرسول','ابعث','بعث','انفذ','بفرست','فرست','ايفاد','ابلغ','يوصل','برسان','ارسلت','برسد','مرفق','ضميم','ملفوف','معه','درجوف','بپيوست','لفا')
ANSWER=('جواب','اجاب','پاسخ','ردا','ردّ','جوابي','يجاب')
PAIR=('معا','ترسلهما','ارسلهما','يرسلهما','كليهما','كلاهما','الاثنين','هردو','جفت','معهما','همراه','متفقا','يكجا','توام','باتفاق','هر دو','دو لوح','دو فقره','لوحين','اللوحين','جوابين')
dateprefix=re.compile(r'^1298-(\d\d)(?:-(\d\d))?')
def time(d):
    m=dateprefix.search(d)
    if m:
        month=int(m[1])
        if month==3:return ('in' if int(m[2])>23 else 'outside')if m[2]else 'part'
        return 'in' if 4<=month<=5 else 'outside'
    if d.startswith('1298') or '1297-1299'in d:return 'possible'
    return 'outside' if re.search(r'\b1[23]\d\d\b',d) else 'not_dated_AH'
def hash_(s):return sha256(s.encode()).hexdigest()
def digits(s):return ''.join(str(int(c)) if c.isdecimal()else c for c in s)
def rawyears(s):
    s=digits(s)
    y=list(re.finditer(r'(?<!\d)(1298|98)(?!\d)',s))
    full=sum(x[1]=='1298'for x in y)
    near=0
    for m in y:
        text=inv.normalize(s[max(0,m.start()-42):m.end()+42]).replace(' ','')
        near+=int('ربيع'in text or 'جماد'in text)
    return full,near
def seq(v,p,r=80):
    return v[bisect_left(v,p-r):bisect_right(v,p+r)]
def save(path,rows):
    with path.open('w',newline='')as f:
        c=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        c.writeheader();c.writerows(rows)
def base(collection):
    raw=next(v for k,v in inv.contents(collection,'metadata.tar') if k.endswith('.csv'))
    rows={r['PIN']:r for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
              if re.fullmatch('BH[0-9]{5}',r['PIN'])}
    assert len(rows)==11838
    return rows
def route(r):
    return int(bool(re.search(r'(?i)Muhammad Mustafa Baghdadi',r['Recipient'])))
def locations(r):return re.findall(r'Or15727b\.(\d+[a-z]?)',r['Manuscripts'],re.I)
def meta(r):
    return dict(work=r['PIN'],AH=r['Date'].split('[')[0].strip(),status=time(r['Date']),
                recipient=route(r),register=' '.join(locations(r)))
@cache
def terms(x):
    return ('/'.join(a for a in TITLE if a in x),any(a in x for a in SENDING),
            any(a in x for a in ANSWER),x in PAIR or x.lstrip('وف')in PAIR)
def merge(a):
    out=[]
    for i,j in sorted(a):
        if out and i+21<out[-1][1]:out[-1][1]=max(out[-1][1],j)
        else:out.append([i,j])
    return out
def tests():
    assert time('1298-03-23 [1881-Feb-23]')=='outside'
    assert time('1298-03-24 ')==time('1298-05')=='in'
    assert time('1298-03')=='part'and time('1297-1299')==time('1298 ?')=='possible'
    assert rawyears('في ٢٣ ربیع‌الأوّل سنة ١٢٩٨')==(1,1)
    assert rawyears('سنة ١٢٩٩ في ربيع الاول')==(0,0)
    assert len(merge([(1,112),(15,130),(134,200)]))==2

def main(collection,tmp):
    tests()
    allmeta=base(collection)
    titles=[];keys=[];passages=[];foils=[];obs={}
    for pin,meta_row,raw in inv.records(collection,'BH'):
        info=meta(meta_row)
        doc=raw.decode('utf-8-sig')
        complete,month=rawyears(doc)
        pars=inv.paragraphs(raw)
        w=[];loc=[]
        for n,t in enumerate(pars,1):
            line=inv.normalize(t).split()
            w+=line;loc.extend(f'{n}.{j}'for j,_ in enumerate(line,1))
        def at(i):return loc[i]
        name=[];send=[];answer=[];pair=[];strong=[]
        for i,x in enumerate(w):
            q,s,a,b=terms(x)
            if q:
                name.append(i)
                if x.lstrip('وف')not in ('الحكيم','حكيم'):strong.append(i)
            if s:send.append(i)
            if a:answer.append(i)
            if b or (' '.join(w[i:i+2])in PAIR and i+1<len(w)):pair.append(i)
        has669=int(bool(re.search(r'(?<!\d)669(?!\d)',digits(doc))))
        present=int(bool(re.search(r'عرض.{0,32}?(?:تلقاءالوجه|امامالوجه|حضورساحت|تلقاءوجه|اماموجه)', ''.join(w))))
        note=dict(tokens=len(w),year=complete,month=month,physician=len(name),marked=len(strong),
                sends=len(send),answers=len(answer),pairs=len(pair),blessing=has669,face=present)
        obs[pin]=note
        include=(info['status'] in ('in','part','possible')or info['recipient']or info['register']or complete or month)
        triggers=[]
        for i in name:
            s=seq(send,i);a=seq(answer,i);b=seq(pair,i)
            flag=bool(s and (a or include and i in strong))
            titles.append(dict(work=pin,position=at(i),word=i+1,type=terms(w[i])[0],
                       distinct=int(i in strong),sent=len(s),answer=len(a),pair=len(b),trigger=int(flag)))
            if flag:triggers.append(i)
        for i in pair:
            if include and seq(send,i):triggers.append(i)
        def add(p,q,reason,folder):
            src=' '.join(w[p:q])
            row=dict(work=pin,start=at(p),end=at(q-1),words=q-p,reason=reason,sha256=hash_(src))
            folder.append((row,src))
        for p,q in merge([(max(0,i-80),min(len(w),i+81))for i in triggers]):add(p,q,'notice',passages)
        if info['recipient']and send and not triggers:
            i=max(send,key=lambda j:(int(w[j].startswith(('لترسل','ترسل','برسان','ارسلته'))),j))
            add(max(i-80,0),min(i+81,len(w)),'same_route',foils)
    assert len(obs)==11661 and obs[ANCHOR]['blessing']
    seen={p['work']for p,x in passages}
    assert ANCHOR in seen
    # Include every available non-hit from the same route to avoid picking the most favorable.
    rows=[]
    for pin,t in sorted(allmeta.items()):
        m=meta(t);o=obs.get(pin,{})
        pick=bool(m['status']in ('in','part','possible')or m['recipient']or m['register']or
                 o.get('year') or o.get('month') or pin in seen)
        if pick:
            r=dict(**m,available=int(pin in obs))
            for k in note:r[k]=o.get(k,'')
            rows.append(r)
    r=random.Random(SEED)
    cards=passages+foils;r.shuffle(cards)
    private=[];fingerprints=[]
    for i,(base_,src)in enumerate(cards):
        key='T'+str(2000+i)
        private.append(key+' '+src)
        keys.append(dict(id=key,**base_))
        fingerprints.append(dict(id=key,words=base_['words'],sha256=base_['sha256']))
    tmp.mkdir(mode=0o700)
    save(tmp/'physician-records.csv',rows);save(tmp/'physician-sites.csv',sorted(titles,key=lambda t:(t['work'],t['word'])))
    save(tmp/'physician-key.csv',keys);save(tmp/'physician-cards.csv',fingerprints)
    (tmp/'cards.txt').write_text('\n'.join(private)+'\n')
    print('cards',len(cards),'words',sum(x['words']for x in fingerprints),'all title sites',len(titles),
          'records for coverage',len(rows))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
