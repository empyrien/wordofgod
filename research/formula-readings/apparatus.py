"""Keep visible variants and gaps separate from word coordinates.
python3 -B apparatus.py COLLECTION RAW OUT [NEW_PRIVATE_DIR]
"""
import collections,re,sys
from pathlib import Path
from page_words import read,write,letters
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'number-readings'))
from prepare import get,forms

STAR=re.compile(r'\(\*[^*\n]*?\*\)')
MIRROR=re.compile(r'\*\([^()\n]*?\)\*')
ELLIPSIS=re.compile(r'\[\s*(?:\.(?:\s*\.){2,}|…+)\s*\]')
MULTI=re.compile(r'\(\*[^*]*\n[^*]*\*\)')


def audit(source,meta,private=None):
    rows=[];summary=collections.defaultdict(collections.Counter)
    fh=None
    if private:
        private.mkdir(mode=0o700)
        fh=(private/'forms.tsv').open('x')
    try:
        for h,paras in get(source):
            m=meta[h];s=summary[h[:2]]
            s.update(works=1,paragraphs=len(paras),words=int(m['words']))
            total=0;has=set()
            for k,p in enumerate(paras,1):
                matches=[]
                for name,r in [('variant',STAR),('gap',ELLIPSIS),('mirror',MIRROR),('multiline',MULTI)]:
                    for e in r.finditer(p):matches.append((name,e.start(),e.end()))
                rest=MULTI.sub(' ',STAR.sub(' ',p))
                for e in re.finditer(r'\(\*|\*\)',rest):
                    # Coordinates for unmatched markers are deliberately not assigned.
                    matches.append(('unpaired',None,None))
                alt=STAR.sub(' ',p)
                if fh and not ELLIPSIS.search(p):
                    print('\t'.join([h,str(k),*forms(alt)]),file=fh)
                if not matches:continue
                w=forms(p)
                terms=len(w)-len(forms(alt))
                total+=terms
                s.update(affected_paras=1)
                for name,a,b in matches:
                    s.update([name]);has.add(name)
                    start=end=''
                    if a is not None:
                        start=len(forms(p[:a]));end=len(w)-len(forms(p[b:]))
                    rows.append(dict(work=h,family=m['family'],p=k,n=len(w),kind=name,start=start,end=end,
                                     dropped=end-start if name=='variant'else 0))
            if has:
                s.update(affected=1,removed=total)
                s.update(x+'_works'for x in has)
    finally:
        if fh:fh.close()
    return rows,[dict(author=k,**s)for k,s in sorted(summary.items())]


def relay_pool(meta,lang,labels):
    seen=set();out=set()
    for h,m in sorted(meta.items()):
        if not h.startswith('BH')or labels[h]!=lang or m['lang']!={'Ara':'ar','Per':'fa'}[lang]:continue
        if m['family']in seen:continue
        seen.add(m['family'])
        if int(m['paragraphs'])>=18:out.add(h)
    return out


def exposed(lookup,h,k,a,b):
    return [r['kind']for r in lookup[h,k] if r['start']!=''and r['start']<b and r['end']>a]


def compare(raw,out,meta,rows):
    labels={r['PIN']:r['Language']for r in read(raw/'catalog.csv')}
    affected={z['work']for z in rows}
    lookup=collections.defaultdict(list);obs=[]
    for r in rows:lookup[r['work'],r['p']].append(r)
    for lang in ('Ara','Per'):
        for h in sorted(relay_pool(meta,lang,labels)):
            obs.append(dict(test='relay',arm=lang,id=h,member=int(h in affected),direct=''))
    sites=read(out/'insertion-sites.csv')
    for r in sites:
        s=r['short'];t=r['long']
        l,v,a,b,c,n,ps,pl,po=[int(r[k])for k in
             ('left','right','cut','word','other_word','n','ps','pl','other_p')]
        x=exposed(lookup,s,ps,a-l,a+v)
        y=exposed(lookup,t,pl,b-1-l,b-1+n+v)
        z=exposed(lookup,t,po,c-1,c-1+n)
        obs.append(dict(test='insertion',arm=r['lang']+'-'+r['order'],id=s+'-'+t,
                member=int(s in affected or t in affected),direct=int(bool(x+y+z)),
                detail=' '.join(sorted(set(x+y+z)))))
    entries=read(out/'speech-lock.csv')
    names={r['id'][:7]for r in entries if r['id'][:7]in affected}
    doc=collections.defaultdict(list)
    for line in (raw/'forms.tsv').open():
        if line[:7]not in names:continue
        h,p,*w=line.split()
        for j,x in enumerate(w):
            if y:=letters(x):doc[h].append((int(p),j,y))
    for r in entries:
        h,k,a=r['id'].split('-');x=[]
        if h in names:
            words=doc[h]
            t=next(j for j,(p,i,y)in enumerate(words)if(p,i)==(int(k),int(a)-1))
            l=t
            while sum(len(y)for p,i,y in words[l:t+1])<74:l-=1
            assert 0<=l and t+39<=len(words)
            p1,i1,_=words[l];p2,i2,_=words[t+38]
            for j in range(p1,p2+1):
                x+=exposed(lookup,h,j,i1 if j==p1 else -1,i2+1 if j==p2 else 10**9)
        obs.append(dict(test='speech',arm='located'if int(r['hits'])else 'absent',id=r['id'],
                       member=int(h in names),direct=int(bool(x)),detail=' '.join(sorted(set(x)))))
    return obs


def run(source,raw,out,private=None):
    meta={r['pin']:r for r in read(raw/'records.csv')}
    rows,summary=audit(source,meta,private)
    assert sum(z['works']for z in summary)==len(meta)
    assert sum(r['dropped']for r in rows)==sum(z.get('removed',0)for z in summary)
    obs=compare(raw,out,meta,rows)
    write(out/'apparatus.csv',rows)
    write(out/'apparatus-count.csv',summary)
    write(out/'apparatus-exposure.csv',obs)
    for z in summary:print(z)
    for test,arm in sorted({(r['test'],r['arm'])for r in obs}):
        group=[r for r in obs if(r['test'],r['arm'])==(test,arm)]
        print(test,arm,len(group),sum(r['member']for r in group),sum(r['direct']==1 for r in group))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
