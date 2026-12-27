"""Compare the selected published paragraphs to the underlying inventory parallels.
python3 -B shift_audit.py COLLECTION BRL_XHTML OUT [NAR_VA_NUR_HTML]
"""
import csv,html,sys,re
from collections import Counter
from xml.etree import ElementTree as ET
from pathlib import Path
from hashlib import sha256
from physician_overlap import lines,stream,index,match,coord
from physician import inv,save

def main(collection,brl,out,nar=None):
    cases=[r for r in csv.DictReader((out/'shift-cases.csv').open())if r['group']=='published']
    needed={r[k]for r in cases for k in ('left','right')}
    raw={p:lines(data)for p,_,data in inv.records(collection,'BH') if p in needed}
    trees=[d for d in ET.fromstring(brl.read_bytes()).iter() if d.get('class')=='xc dd']
    details=[]
    for r in cases:
        ref=r['reference']
        tree=next(d for d in trees if ref in {a.get('id')for a in d.iter()})
        rows=[(next(a.get('id')for a in p.iter()if a.get('class')=='sf'),''.join(p.itertext()))
              for p in tree[0].iter() if p.tag.endswith('}p')]
        assert rows[0][0]==r['work'][1:]
        par=dict(rows)[ref]
        t,_=stream([(ref,par)]);full,_=stream(rows)
        assert len(t)==int(r['length'])
        for side in ('left','right'):
            p=r[side]
            z,ptr=stream(raw[p])
            seg,_,_=match(t,index(t),z)
            matches,_,_=match(full,index(full),z)
            support={i+k for n,i,j in matches for k in range(n)}
            for n,i,j in sorted(seg,key=lambda v:v[1:]):
                details.append(dict(published=r['work'],paragraph=ref,side=side,inventory=p,
                    start=i+1,end=i+n,words=n,other_start=coord(ptr,j),other_end=coord(ptr,j+n-1),
                    covered_in_work=len(support),work_length=len(full),inventory_length=len(z)))
        if ref=='720935756' and nar:
            def forms(x):return re.sub('[\u200c\u200d]','',x).split()
            doc=nar.read_text()
            item=doc.split('id="423929594"></a>')[1].split('</p>')[0]
            excerpt=forms(html.unescape(re.sub(r'<[^>]*>','',item)))
            parent=forms(par)
            assert (len(excerpt),len(parent))==(159,320) and excerpt==parent[:159]
            print('published 159-word selection',sha256(' '.join(excerpt).encode()).hexdigest())
    save(out/'shift-positions.csv',details)
    ctr=list(csv.DictReader((out/'shift-controls.csv').open()))
    for kind in ('joined','whole'):
        trials=[r for r in ctr if r['kind']==kind]
        print(kind,len(trials),'returned',sum(bool(int(r['score']))for r in trials))
        print('correct',*(f"{k}={sum(int(r[k])for r in trials)}"for k in ('ordered','near','exact')))
        print('how many tied cuts?',Counter(len(r['cuts'].split())for r in trials))
        print('wide',sum(int(r['wide'])for r in trials))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
