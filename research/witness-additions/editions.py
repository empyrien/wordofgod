"""Check both public releases, seams and neighboring words at every review site.
python3 -B editions.py BASE NEW RAW PRIVATE REPORTS PRIVATE_NOTES
Reports contain positions only. Keep notes and source transcriptions local.
"""
import json,sys
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
from bisect import bisect_right
from itertools import accumulate,groupby
from gather_sites import HERE,read,write,doc_words,letters
sys.path.insert(0,str(HERE.parent/'long-additions'))
from current import dataset,NEW,inv,forms


def contexts(raw,folder,sites,private):
    wanted={pin for s in sites for pin in s['records'].split('|')}
    local=defaultdict(list)
    for row in (raw/'forms.tsv').open():
        if not row.strip():continue
        h,n,*ws=row.split()
        if h in wanted:local[h].extend((int(n),w) for w in ws if letters(w))
    docs={r['witness']:Path(r['docx']) for r in read(folder/'prep/witness-manifest.tsv')}
    lookup=read(folder/'review.tsv')
    with private.open('w') as f:
        for v,gg in groupby(sites,key=lambda s:s['volume']):
            words=list(doc_words(docs[v]))
            for r in gg:
                row=lookup[int(r['rep'])-1]
                pin=r['pin']
                a,b=int(r['start']),int(r['end'])
                seq=local[pin]
                ends=list(accumulate([len(letters(w)) for n,w in seq],initial=0))
                l,m,n,u=[int(row[k]) for k in ['q1_min','q1_max','q2_min','q2_max']]
                j=bisect_right(ends,l)-1
                k=bisect_right(ends,u)-1
                p1=seq[j-1][0] if j and ends[j]==l else seq[j][0]
                p2=seq[min(k,len(seq)-1)][0]
                added=[letters(w) for w in words[a:b]]
                yield r['site'],pin,p1,p2,l,m,n,u,added
                def quote(pos):return ' '.join(w for t,w in seq[pos])
                print(r['site'],pin,'§'+str(p1)+'–'+str(p2),'vol.',v,r['page1'],r['page2'],'prior',r['prior'] or '-',file=f)
                k+=int(ends[k]<u)
                print('PI',quote(slice(max(0,j-13),j)),'|',quote(slice(j,k)),'|',quote(slice(k,k+13)),file=f)
                print('MS',' '.join(words[max(0,a-13):a]),'|',' '.join(words[a:b]),'|',' '.join(words[b:b+13]),'\n',file=f)


def compare(old,new,raw,folder,out,private):
    sites=read(HERE/'audit/sites.csv')
    oldbytes,oldex,oldinfo=dataset(old,False)
    newbytes,newex,newinfo=dataset(new,True)
    path=HERE.parent/'long-additions/current'
    hashes=json.loads((path/'hashes.json').read_text())
    assert all(sha256((new/n).read_bytes()).hexdigest()==d for n,d in hashes.items())
    assert oldex==newex
    oldset=set(oldbytes)
    newset=set(newbytes)
    added=sorted(newset-oldset)
    changed=sorted(h for h in oldset&newset if oldbytes[h]!=newbytes[h])
    removed=sorted(oldset-newset)
    delta=json.loads((path/'delta.json').read_text())
    assert (added,changed,removed,NEW)==tuple(delta[k] for k in ('added','changed','removed','revision'))
    hosts={pin for s in sites for pin in s['records'].split('|')}
    assert hosts<=oldset&newset
    fresh={h:''.join(letters(w) for p in inv.paragraphs(newbytes[h]) for w in forms(p)) for h in changed+added}
    checks=[]
    for site,pin,p1,p2,l,m,n,u,words in contexts(raw,folder,sites,private):
        windows={''.join(words[j:j+12]) for j in range(len(words)-11)}
        hits=sorted(h for h,s in fresh.items() if any(w in s for w in windows))
        checks.append(dict(site=site,pin=pin,paragraph1=p1,paragraph2=p2,q1_min=l,q1_max=m,q2_min=n,q2_max=u,
                           host_changed=int(pin in changed),new_exact_refs='|'.join(hits)))
    summary=dict(revision=NEW,sites=len(sites),hosts=len(hosts),host_text_changed=sorted(hosts&set(changed)),
                 host_catalogue_changed=sorted(h for h in hosts if newinfo[h]!=oldinfo[h]),
                 exact_matches_in_added_or_changed=[s['site'] for s in checks if s['new_exact_refs']],
                 added=len(added),changed=len(changed),removed=len(removed))
    out.mkdir(exist_ok=True)
    write(out/'contexts.csv',' '.join(checks[0]),checks)
    (out/'editions.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    compare(*(Path(p) for p in sys.argv[1:]))
