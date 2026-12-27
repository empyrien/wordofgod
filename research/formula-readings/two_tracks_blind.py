"""A secondary language check inspired by the single flag in BH00923.
python3 -B two_tracks_blind.py RAW OUT [PRIVATE_TEXT]
No trial scoring here. A new reader will not have the labels.
"""
import sys
from two_tracks_test import read, Path, write, pick, digest, rearrange


def run(raw,out,local=None):
    runs=read(out/'two-tracks-runs.csv')
    flags=read(out/'two-tracks-flags.csv')
    q=[x for x in runs if x['arm']=='bond' and x['lang']=='ar' and int(x['n'])>=8]
    key=lambda x:digest('27144'+x['pin']+'.'+x['p'])
    mix=sorted([x for x in q if x['permuted']=='exact'],key=key)
    taken={x['donor']for x in mix}
    natural=sorted([x for x in q if x['natural']=='exact' and x['donor']not in taken],key=key)[:len(mix)]
    rows=[]
    for r in flags:
        rows.append((r['pin'],r['p'],int(r['first'])-1,'native',r))
    for kind,group in [('natural',natural),('mixed',mix)]:
        for r in group:rows.append((r['pin'],r['p'],int(r['start'])-1,kind,r))
    ask=set()
    for h,p,i,kind,r in rows:
        ask.add((h,p))
        if kind!='native':ask.add((r['donor'],r['donor_p']))
    raw_words={}
    with (raw/'forms.tsv').open()as f:
        for l in f:
            if l[:7][:2]!='BH':continue
            h,p,*w=l.split()
            if (h,p) in ask:raw_words[h,p]=w
    deck=[];labels=[]
    rows.sort(key=lambda v:digest('B27144'+str(v[:4])))
    for k,(h,p,i,kind,r) in enumerate(rows,1):
        w=raw_words[h,p]
        if kind=='native':
            j=int(r['last']);phrase=w[i:j]
        else:
            j=i;phrase=raw_words[r['donor'],r['donor_p']]
            if kind=='mixed':phrase=rearrange(phrase,pick(h,p,'shuffle'))
        tag=f'X{k:02d}'
        text=' '.join(w[max(0,i-10):i]+['[']+phrase+[']']+w[j:j+10])
        labels.append(dict(item=tag,source=h,p=p,first=i+1,kind=kind,n=len(phrase),
                           donor=r.get('donor',''),d_p=r.get('donor_p',''),sha256=digest(text)))
        deck.append(tag+' '+text)
    write(out/'two-tracks-panel.csv',labels)
    if local:local.write_text('\n'.join(deck)+'\n')


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
