"""Compare the two Arabic stems and gate readings, as specified in gates-plan.md.
python3 -B gate_verse.py .work/quran.json RAW OUT PRIVATE
"""
from five import qwords,spelling,QSUM
from parallel_read import read,write,normalize
from enclosed import generate
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
from bisect import bisect_left,bisect_right
import re,sys,json,hashlib

GATE=re.compile(r'(?:[وف]?(?:[بلك]?ال|[بلك]|لل)?)(?P<b>باب|ابواب|ابوب)(?:ا|ين|ان|ه|ها|هم|هما|هن|ك|كم|كما|نا|ي|وا|يها|يه|ينها|ينهم|ينكم|انها|انهم|هايش|هاي)?')
F='متفرق'
PARTS=('نصف','ثلث','ربع')
PREF=('','و','ف','ك','ب','ل','ال','لل','وال','فال','بال','كال','ولل','وبال','وب','وف','وكل')
SUF=('','ة','ات','ون','ين','ان','ا','ها','ه','ك','نا','هم','كم','كن','هن','يه','اتها','ي','اتكم','اتهم','اهما')


def gate(s):
    m=GATE.fullmatch(s)
    if m:return ('sg' if m['b']=='باب' else 'pl')
    return ''


@lru_cache(maxsize=100000)
def stems(s):
    r=set()
    for a in PREF:
        if not s.startswith(a):continue
        v=s[len(a):]
        for b in SUF:
            if len(v)-len(b)>=4 and v.endswith(b):r.add(v[:len(v)-len(b)])
    return frozenset(r)


def index(q,seed,out):
    rows=[];matches=[]
    step=defaultdict(set)
    for j,w in enumerate(seed,1):
        for t in stems(w):step[t].add((j,w))
    # First as written, then restore the dagger alif when testing words of the passage.
    for typ in ('ink','dagger'):
        vers=defaultdict(list);post=defaultdict(set)
        for w,loc,x in qwords(q,'plain'):
            v,j=loc.rsplit('.',1)
            if typ=='dagger':w=spelling(x.replace('ٰ','ا'),'plain')
            vers[v].append(w)
            for t in stems(w):post[t].add(v)
        for v,ww in vers.items():
            hits=tuple((j,gate(z),z)for j,z in enumerate(ww,1)if gate(z))
            mo=[(j,z)for j,z in enumerate(ww,1) if F in z]
            if not hits and not mo:continue
            def coords(x):return ' '.join('%d-%s'%(i,w)for i,w in x)
            rows.append(dict(mode=typ,verse=v,bare=sum(z=='باب'for z in ww),
                 sg=coords([(j,z)for j,k,z in hits if k=='sg']),pl=coords([(j,z)for j,k,z in hits if k=='pl']),
                 marked=coords(mo),one=coords([(j,z)for j,z in enumerate(ww,1)if 'واحد'in z or 'وحد'in z])))
            if not hits:continue
            for i,z in enumerate(ww,1):
                for t in sorted(stems(z)&step.keys()):
                    for j,w in sorted(step[t]):
                        matches.append(dict(mode=typ,verse=v,qw=i,q_form=z,source_w=j,
                                       source_form=w,match=t,verses=len(post[t]),same=int(w==z)))
    matches.sort(key=lambda r:(r['mode'],r['verses'],r['verse'],r['qw'],r['source_w'],r['match']))
    write(out/'gate-verses.csv',rows)
    write(out/'gate-words.csv',matches)
    return rows


def within(z,i,n):
    return z[bisect_left(z,i-n):bisect_right(z,i+n)]


def main(qpath,raw,out,priv):
    assert hashlib.sha256(qpath.read_bytes()).hexdigest()==QSUM
    q=json.loads(qpath.read_text())
    seed=next([normalize(z)for z in t.split()[2:]]for t in(raw/'forms.tsv').open()if t.startswith('BB00007\t192\t'))
    assert len(seed)==138 and 'المتفرقات'in seed
    index(q,seed,out)
    ids={r['pin']:r['family']for r in read(raw/'records.csv')}
    results=[];details=[];totals=defaultdict(Counter)
    for buf in generate(raw):
        h=buf[0][0];panel=h[:2]
        z=[e[-1]for e in buf]
        idx=[j for j,s in enumerate(z)if F in s]
        gs=[j for j,s in enumerate(z)if gate(s)]
        parts=[[j for j,s in enumerate(z)if x in s]for x in PARTS]
        c=totals[panel];c['docs']+=1;c['words']+=len(z);c['marked']+=len(idx);c['gates']+=len(gs)
        # Additional symmetric screen at each literal half term.
        tri=[i for i in parts[0] if all(within(t,i,40)for t in parts)]
        c['triads']+=len(tri)
        for i in sorted(set(idx+tri)):
            ws=within(gs,i,40)
            ns=[within(a,i,40)for a in parts]
            if i in idx:
                c['marked_with_gate']+=int(bool(ws))
                c['marked_with_all_parts']+=int(all(ns))
                c['both']+=int(bool(ws)and all(ns))
            def coords(p):return ' '.join('%+d'%(j-i) for j in p)
            key=dict(pin=h,family=ids[h],p=buf[i][1],w=buf[i][2],form=z[i],
                 marked=int(F in z[i]),sg=coords([j for j in ws if gate(z[j])=='sg']),
                 pl=coords([j for j in ws if gate(z[j])=='pl']),
                 half=coords(ns[0]),third=coords(ns[1]),quarter=coords(ns[2]))
            results.append(key)
            details.append(dict(**key,words=' '.join(b[3]for b in buf[max(0,i-42):i+43])))
    write(out/'gate-corpus.csv',results)
    write(priv/'gate-verse-context.csv',details)
    counts=[dict(panel=k,**v)for k,v in sorted(totals.items())]
    write(out/'gate-totals.csv',counts)
    for d in counts:print(d)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
