"""Check a single marker in a known positive, then extend the comparison.
python3 -B pen.py COLLECTION OUT
No source file is changed. Original readings are the inputs to the new search.
"""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import sys,json,csv
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'constraints'))
import initials
from initials import records,normalize,paragraphs


def fix(raw):
    """Change one la to ya in the comparison copy of just this paragraph."""
    text=raw.decode('utf8')
    assert text.count('يا لطيف لا ملك')==1
    return text.replace('يا لطيف لا ملك','يا لطيف يا ملك').encode('utf8')


def verify(folder):
    old=json.loads((BASE/'constraints/initials.json').read_text())
    first=initials.study(folder)
    assert first==old
    def amend(folder):
        for h,m,t in records(folder):
            yield h,m,fix(t)if h=='BB00468'else t
    try:
        initials.records=amend
        second=initials.study(folder)
    finally:initials.records=records
    new=[z for z in second['rows']if z not in first['rows']]
    assert len(new)==1 and new[0]['pin']=='BB00468'and new[0]['previous']
    assert new[0]['initials']=='قلم'and new[0]['para']==7
    assert all(q in second['rows']for q in first['rows'])
    print('Before and after',first['summary'],second['summary'],new,flush=True)


def texts(folder):
    for h,m,t in records(folder):
        for j,s in enumerate(paragraphs(t),1):
            w=normalize(s).split()
            if 'يا'in ''.join(w):yield h,j,w


def known(folder):
    a=set()
    for h,i,w in texts(folder):
        for x,y in zip(w,w[1:]):
            if x in ('يا','ويا'):a.add(y)
    return a


def calls(w,vocab):
    for i,t in enumerate(w):
        for marker in ('يا','ويا','لا'):
            if not t.startswith(marker):continue
            if marker==t:
                if i+1==len(w):continue
                v=w[i+1];j=i+2
            else:
                if marker=='لا':continue
                v=t[len(marker):];j=i+1
                if v not in vocab:continue
            if v in ('يا','ويا','لا','بك'):continue
            yield i,j,v,marker


def maximal(w,vocab):
    # Calls are deterministic at each beginning. Several can end at one word.
    by={a:(b,z,m)for a,b,z,m in calls(w,vocab)}
    prev=Counter();plain=set()
    for a,(b,z,m)in by.items():
        prev[b]+=1
        if m!='لا':plain.add(b)
    for a in by:
        if a in plain:continue
        b=a;rows=[];errs=0
        while b in by:
            end,z,m=by[b]
            if m=='لا':
                if errs:break
                errs+=1
            rows.append((b,end,z,m));b=end
        if len(rows)<3 or (prev[a]and not errs):continue
        yield a,b,rows


def tests():
    def q(x,v=()):
        return [''.join(z[0]for a,b,z,m in w)for i,j,w in maximal(x.split(),set(v))]
    assert q('قلم يا قدير يا لطيف لا ملك')==['قلم']
    assert q('قلم ياقدير يا لطيف ويا ملك',{'قدير'})==['قلم']
    assert not q('قلم ياقدير يا لطيف ويا ملك')
    assert q('لا اول يا بحر يا جيم لا دال يا هادي')==['ابج','بجده']
    assert not q('يا قدير لا لطيف لا ملك')
    assert q('يا علم يا قدير يا لطيف يا ملك')==['عقلم']
    assert not q('هيا قدير يا لطيف يا ملك')
    assert q('يا يا يا قدير يا لطيف لا ملك')==['قلم']


def scored(h,p,w,vocab):
    for a,b,rows in maximal(w,vocab):
        x=''.join(z[0]for i,j,z,m in rows)
        def matches(x):
            forms={x,'ال'+x}
            return [k+1 for k in (*range(max(0,a-10),a),*range(b,min(len(w),b+10)))if w[k]in forms]
        f=matches(x);r=matches(x[::-1])
        alt=[matches(x[k:]+x[:k])for k in range(1,len(x))]
        yield dict(pin=h,p=p,at=a+1,through=b,n=len(x),
                   joined=sum(j==i+1 for i,j,z,m in rows),la=sum(m=='لا'for i,j,z,m in rows),
                   wa=sum(m=='ويا'for i,j,z,m in rows),previous=int(a in f),
                   near=' '.join(map(str,f)),back=int(a in r),back_near=' '.join(map(str,r)),
                   turn=sum(a in y for y in alt),turn_near=sum(bool(y)for y in alt),
                   initials=x if len(x)<19 else '',digest=sha256(x.encode()).hexdigest())


def run(folder,out):
    tests()
    verify(folder)
    vocab=known(folder)
    rows=[z for h,p,w in texts(folder)for z in scored(h,p,w,vocab)]
    with (out/'pen.csv').open('w',newline='')as f:
        g=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        g.writeheader();g.writerows(rows)
    for h in ['BB00468','BB','BH']:
        y=[z for z in rows if (z['pin']==h or z['pin'].startswith(h)and z['pin']!='BB00468')]
        print(h,len(y),[sum(bool(r[k])for r in y)for k in ('la','wa','joined','previous','near','back','back_near','turn','turn_near')],sum(r['n']>=19 for r in y),max([r['n'] for r in y]or[0]))
    print([(r['pin'],r['p'],r['initials'],r['previous'],r['near'])for r in rows if r['near']][:17])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
