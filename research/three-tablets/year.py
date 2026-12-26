"""Compare both entire quotations after the recipient test. No passages exported.

python3 -B year.py RAW PREP TEST OUTPUT
"""
from bisect import bisect_right
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
import sys

from context import fold,write,read
from refrains import private_text
from novelty import read as encoded,edit_substring
from twins import seeds,lookup,sanity


def compare(raw,test,out):
    m,=[r for r in read(test/'pairs.csv') if r['trial']=='52' and r['arm']=='pointer'
        and r['representative']=='1' and r['score']=='29']
    spans=[(m['source'],int(m['paragraph']),int(m['x'])),(m['target'],int(m['section']),int(m['y']))]
    text={}
    for l in (raw/'forms.tsv').open():
        if l[:7] not in (m['source'],m['target']):continue
        h,p,*w=l.split()
        text[h,int(p)]=[fold(x) for x in w]
    a,b=[text[h,p][start-1:] for h,p,start in spans]
    assert (len(a),len(b))==(57,58)
    checked=set()
    for x,y,length in [('x','y','first'),('u','v','second')]:
        i,j,n=int(m[x])-int(m['x']),int(m[y])-int(m['y']),int(m[length])+3
        assert len(a[i:i+n])==n and a[i:i+n]==b[j:j+n]
        checked.update(range(i,i+n))
    result=[]
    for tag,i,j,k,t in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if tag=='replace':
            tag='spacing' if ''.join(a[i:j])==''.join(b[k:t]) else 'change'
        selected=sum(z in checked for z in range(i,j))
        result.append(dict(status=tag,printed_start=i+1,printed_stop=j,manuscript_start=k+1,
                           manuscript_stop=t,matched_words=selected,other_words=j-i-selected))
    write(out/'alignment.csv','status printed_start printed_stop manuscript_start manuscript_stop matched_words other_words',result)
    print('Included by matcher',len(checked),'of',len(a))
    return {'print':''.join(a),'manuscript':''.join(b)}


def check(prep,queries,out):
    # Preserve distinct neighborhoods even when a location matches both wordings.
    # Semi-global edit distance can end on any letter of the candidate.
    rows=[]
    for group,name in [('inventory','records'),('companion','witnesses')]:
        counts=Counter()
        plan={kind:(s,len(s)*12//100,seeds(s,len(s)*12//100)) for kind,s in queries.items()}
        for h,f,packed,offsets in encoded(prep/f'{name}.tsv'):
            counts['records']+=1
            s=private_text(packed)
            for label,(q,k,pieces) in plan.items():
                best=min(lookup(q,pieces,s,k),default=k+1)
                if best>k: continue
                sites=[]
                for offset,seed in pieces:
                    u=0
                    while (u:=s.find(seed,u))>=0:
                        left=u-offset
                        if left>=-k and left+len(q)-k<=len(s):
                            sites.append((max(0,left-k),min(len(s),left+len(q)+k)))
                        u+=1
                areas=[]
                for u,v in sorted(sites):
                    if areas and u<=areas[-1][1]:
                        areas[-1][1]=max(areas[-1][1],v)
                    else: areas.append([u,v])
                distances=[]
                for u,v in areas:
                    window=s[u:v]
                    d=edit_substring(q,window)
                    if d>k:continue
                    distances.append(d)
                    rows.append(dict(collection=group,id=h,query=label,letters=len(q),
                                     limit=k,edits=d,exact=window.count(q),
                                     scan_first_word=bisect_right(offsets,u),
                                     scan_last_word=bisect_right(offsets,v-1)))
                assert min(distances)==best
                counts[label]+=1
        print(group,dict(counts))
    write(out/'locations.csv','collection id query letters limit edits exact scan_first_word scan_last_word',rows)


def main(raw,prep,test,out):
    sanity()
    out.mkdir(exist_ok=True,parents=True)
    check(prep,compare(raw,test,out),out)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
