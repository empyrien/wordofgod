"""Sensitivity of the registered 152 header study to photographed missing numbers.
python3 -B bare_sensitivity.py RAW OUT
"""
from heading_read import texts,scan,summary,read,write,sys,Path,defaultdict


def reproduce(data,changes):
    families=defaultdict(list)
    for r in data:
        if r['reason']=='eligible':
            families[r['family']].append({**r,'header':int(r['header']=='1'or r['id']in changes)})
    for f,g in sorted(families.items()):
        flagged=[z for z in g if z['header']]
        for arm,r in [('main',(flagged or g)[0]),('earliest',g[0])]:
            yield dict(arm=arm,hits=len(g),marked=len(flagged),conflict=int(0<len(flagged)<len(g)),**r)


def run(raw,out):
    lookup=read(out/'heading-lookup.csv')
    changes=set();log=[]
    for s in read(out/'bare-pages.csv'):
        if s['review']!='omitted':continue
        q=[r for r in read(out/'bare-figures.csv')if s['target']==r['target']and
           s['id']==r['id']and s['first']==r['first']and r['status']=='no digits']
        assert len(q)==1
        v=q[0]
        # On p. 132 the search landed before the address but 152 is after it, on top of the invocation.
        d=57 if (s['target'],s['actual'])==('15','132')else 0
        a=[r for r in lookup if s['target']==r['volume']and int(r['offset'])==int(v['at'])+d]
        if a:
            assert len(a)==1 and a[0]['header']=='0'
            changes.add(a[0]['id'])
        log.append(dict(source=s['id'],volume=s['target'],page=s['actual'],delta=d,id=a[0]['id']if a else '',
                        reason=a[0]['reason']if a else 'other opening'))
    write(out/'bare-amendments.csv',log)
    old=list(reproduce(lookup,set()))
    assert [{k:str(v)for k,v in r.items()}for r in old]==read(out/'heading-lock.csv')
    new=list(reproduce(lookup,changes))
    words=texts(raw,old+new)
    result=[];diff=[]
    for a,b in zip(old,new,strict=True):
        assert (a['family'],a['arm'])==(b['family'],b['arm'])
        if a!=b:
            diff.append(dict(family=a['family'],arm=a['arm'],id=a['id'],now=b['id'],orig=a['header'],revised=b['header'],
                           marks=a['marked'],now_marks=b['marked'],old_conflict=a['conflict'],new_conflict=b['conflict']))
    for name,group in [('original',old),('revised',new)]:
        rows=[scan(words,r)for r in group]
        for arm in ['main','earliest']:
            for s in summary([r for r in rows if r['arm']==arm],arm):
                result.append(dict(replay=name,**s))
                if s['opening']=='both':print(name,arm,s['header'],s['n'],s['last120'],s['conflicts'],s['volume_exact'])
    assert [{k:str(v)for k,v in r.items()if k!='replay'}for r in result if r['replay']=='original']==read(out/'heading-results.csv')
    write(out/'bare-shifts.csv',diff)
    write(out/'bare-sensitivity.csv',result)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
