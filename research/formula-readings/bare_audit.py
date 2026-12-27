"""Rebuild the manual categories for the 50 changed figures and check every source ID.
python3 -B bare_audit.py OUT
"""
from heading import read,write,sys,Path,Counter
from collections import defaultdict

DATES=[0,1,2,8,9,10,11,12,14,18,19,23,24,30,31,32,33,34,35,36,37,40,42,43,44,49]
CAT={'date or date reference':DATES,'boxed date under name':[3,13],'page reference':[6,7,20,21],
     'verse number':[45,46,47,48],'blessing':[4,5,15,16,17,26,27,28,29],
     'at ending':[22,25],'after title':[38,39],'over title':[41]}
# 0-based keys in the ordered file before merging ties, plus photographed page and reading.
# 'moved' means that the same number can be located in the typed book at a small offset.
EVIDENCE={
 0:(16,29,'false match'),1:(16,29,'moved'),2:(18,33,'omitted'),3:(68,132,'omitted'),
 4:(79,155,'omitted'),5:(58,114,'absent'),6:(85,168,'absent'),
 7:(16,28,'moved'),8:(75,150,'omitted'),9:(16,28,'false match'),10:(200,398,'moved'),
 11:(67,128,'omitted'),12:(132,258,'omitted'),13:(154,303,'omitted'),14:(158,310,'omitted'),
 15:(165,324,'omitted'),16:(31,30,'moved'),17:(97,96,'moved'),18:(115,114,'moved'),
 19:(118,117,'moved'),20:(134,133,'uncertain'),22:(184,181,'moved'),
 25:(250,247,'omitted'),26:(260,257,'moved'),27:(264,261,'moved'),
 28:(69,131,'omitted'),29:(70,133,'omitted')}
SKIP={21:20,23:22,24:22}


def run(out):
    r=read(out/'bare-figures.csv')
    a=[x for x in r if x['status']=='different']
    c={i:k for k,idx in CAT.items()for i in idx}
    assert set(c)==set(range(len(a)))and len(a)==50 and a[41]['id']=='41-15'
    write(out/'bare-review.csv',[dict(i=i,category=c[i],**x)for i,x in enumerate(a)])
    b=[x for x in r if x['src']=='152'and x['status']=='no digits'and x['target'].isdecimal()]
    t=read(out/'numbered-sites.csv')
    assert set(SKIP)|set(EVIDENCE)==set(range(len(b)))
    groups=defaultdict(list)
    for i,x in enumerate(b):
        k=SKIP.get(i,i)
        assert b[k]['id']==x['id']and b[k]['target']==x['target']and abs(int(b[k]['at'])-int(x['at']))<=2
        groups[k].append(i)
    rows=[]
    for k,indices in groups.items():
        x=b[k];pdf,p,verdict=EVIDENCE[k]
        assert int(x['first'])==p or(k==14 and x['first']=='309')
        close=[(int(s['at'])-int(x['at']),s['id'])for s in t
            if s['volume']==x['target']and s['value']=='152'and abs(int(s['at'])-int(x['at']))<=40]
        assert bool(close)==(verdict=='moved')
        rows.append(dict(i='|'.join(map(str,indices)),id=x['id'],page=x['page'],target=x['target'],
            first=x['first'],actual=p,pdf=pdf,review=verdict,match='|'.join(h for d,h in close),
            offset='|'.join(str(d)for d,h in close)))
    write(out/'bare-pages.csv',rows)
    print(Counter(c.values()),Counter(x['review']for x in rows))


if __name__=='__main__':run(Path(sys.argv[1]))
