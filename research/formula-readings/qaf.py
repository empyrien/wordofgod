"""Check the title's putative continuation.
python3 -B qaf.py RAW OUT
Locations are one based in the inventory. Search across paragraph breaks,
never across the ends of works. Preserve both possible starting bounds.
"""
import sys
from pathlib import Path
from difflib import SequenceMatcher
from parallel_read import normalize,read,write


def paragraphs(raw):
    for ln in (raw/'forms.tsv').open():
        if ln[:2]=='BH':
            h,p,*w=ln.split()
            yield h,int(p),[normalize(z)for z in w]


def main(raw,out):
    H='BH00128';T='BH00033'
    family={r['pin']:r['family'] for r in read(raw/'records.csv') if r['panel']=='BH'}
    a=dict((p,w)for h,p,w in paragraphs(raw) if h==H)
    assert len(a[31])==127 and a[31][:5]==['يا','حرف','القاف','بين','الالفين']
    starts=(16,19)
    needle=[a[31][u-1:]+a[32] for u in starts]
    results=[];near=[]
    def flush(h,doc,loc):
        if h is None or h==H:return
        for u,n in zip(starts,needle):
            # Longest run beginning at the stated holdout boundary. No
            # displacement, rejoining or skipping the particles wa and fa.
            best=0;bpos=None
            for i,s in enumerate(doc):
                if s!=n[0]:continue
                k=1
                while k<min(len(n),len(doc)-i) and doc[i+k]==n[k]:k+=1
                if k>best:best=k;bpos=loc[i]
            results.append(dict(pin=h,family=family[h],start=u,length=best,
                                p=bpos[0]if bpos else '',w=bpos[1]if bpos else ''))
        if family[h]==T:
            # Secondary diagnosis using only this one family.
            x=[(p,j,s)for p in sorted(a)for j,s in enumerate(a[p],1)]
            s=SequenceMatcher(None,[w for _,_,w in x],doc,autojunk=False)
            blocks=s.get_matching_blocks()
            covers=sum(m.size for m in blocks if m.size>=10)
            first=max(blocks,key=lambda m:m.size)
            y=SequenceMatcher(None,a[31][18:]+a[32],doc,autojunk=False).find_longest_match()
            near.append(dict(pin=h,family=family[h],host_words=len(x),other_words=len(doc),
                  shared_blocks_min_10=covers,overall_best=first.size,
                  host_p=x[first.a][0],host_w=x[first.a][1],
                  other_p=loc[first.b][0],other_w=loc[first.b][1],
                  quotation_best=y.size,quotation_host_p=31 if y.a<109 else 32,
                  quotation_host_w=y.a+19 if y.a<109 else y.a-108,
                  quotation_other_p=loc[y.b][0],quotation_other_w=loc[y.b][1]))
    prev=None;doc=[];loc=[]
    for h,p,w in paragraphs(raw):
        if prev!=h:flush(prev,doc,loc);prev=h;doc=[];loc=[]
        doc.extend(w);loc.extend((p,j)for j in range(1,len(w)+1))
    flush(prev,doc,loc)
    stats=[]
    for u in starts:
        z=[r for r in results if r['start']==u]
        for k in sorted(set(r['length']for r in z)):
            ys=[r for r in z if r['length']==k]
            stats.append(dict(start=u,length=k,records=len(ys),
                              within_family=sum(r['family']==T for r in ys)))
    write(out/'qaf-counts.csv',stats)
    write(out/'qaf-matches.csv',[r for r in results if r['family']==T or r['length']>=5])
    write(out/'qaf-family.csv',near)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
