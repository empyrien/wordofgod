"""Apply a frozen all-word comparison to new Arabic locations within works."""
from collections import Counter
from math import fsum,comb
from pathlib import Path
import json
import sys
sys.dont_write_bytecode=True
import order
import paragraphs as pg
import transition as tr
from unbroken import model,transformed

B=tr.BHA
MODES=('all','mute_k','k_only','mute_knh')


def example(words,edge,weight):
    before=words[edge-75:edge-15]
    after=words[edge+15:edge+75]
    assert len(before)==len(after)==60
    def score(xs,mode):
        def keep(c):
            if mode=='mute_k':
                return c!='ك'
            if mode=='k_only':
                return c=='ك'
            return c not in 'كنه' if mode=='mute_knh' else True
        return fsum(weight(w[-1]) for w in xs if keep(w[-1]))/60
    delta={v:score(after,v)-score(before,v) for v in MODES}
    assert abs(delta['mute_k']+delta['k_only']-delta['all'])<order.EPS
    return dict(first_word=edge+1,before=''.join(w[-1] for w in before),
                after=''.join(w[-1] for w in after),delta=delta)


def tally(rows,control,mode):
    values=[r['case']['delta'][mode]-(r['near']['delta'][mode] if control else 0)
            for r in rows if not control or 'near' in r]
    n=len(values)
    hit=sum(x>order.EPS for x in values)
    tail=sum(comb(n,i) for i in range(hit,n+1))
    return dict(n=n,hits=hit,ties=sum(abs(x)<=order.EPS for x in values),
                average=fsum(values)/n if n else None,
                p=tail/2**n if n>=25 and mode=='all' else None)


def main(folder):
    five,_=pg.load(folder)
    probs=model(transformed(five,lambda s:s[0]))
    weight=lambda c:tr.llr(probs,c)
    previous={r['pin'] for r in json.loads((order.HERE/'locations.json').read_text(encoding='utf-8'))['Ara']}
    assert len(previous)==81
    seen,excluded,dup=set(),set(),set()
    choices=[]
    losses=Counter()
    for pin,meta,source in sorted(B.inventory.records(folder,'BH'),key=lambda x:x[0]):
        if meta['Language'].strip()!='Ara' or meta['Extract'].strip()=='ext':
            continue
        pars=[(i,B.fold(p).split()) for i,p in enumerate(B.inventory.paragraphs(source),1)]
        pars=[(i,p) for i,p in pars if p]
        for _ in range(2):
            if pars and len(pars[0][1])<=8 and pars[0][1][0] in B.HEAD_WORDS:
                pars.pop(0)
        words=[]
        starts=[]
        for j,p in pars:
            if B.endings([p]):
                starts.append((len(words),j,tr.cue(p)))
            words.extend(p)
        key=tuple(words[:10])
        if key in seen:
            losses['duplicate opening']+=1
            continue
        seen.add(key)
        if not starts or B.kind(pars[0][1][:20])=='P':
            losses['empty or opening prayer']+=1
            continue
        i=next((i for i,x in enumerate(starts) if x[2]),None)
        if i is None:
            losses['no marked paragraph']+=1
            continue
        if i>=3 and i+3<len(starts):
            excluded.add(pin)
            losses['used for paragraphs']+=1
            continue
        assert pin not in previous
        x,j,c=starts[i]
        if x<75 or x+75>len(words):
            losses['inadequate flanks']+=1
            continue
        double=(tuple(words[x-75:x-15]),tuple(words[x+15:x+75]))
        if double in dup:
            losses['duplicate pair']+=1
            continue
        dup.add(double)
        row=dict(pin=pin,paragraph=j,cue=c,words=len(words),case=example(words,x,weight))
        opt=[s for s in starts if not s[2] and 75<=s[0]<=len(words)-75 and abs(s[0]-x)>=150]
        if opt:
            y,k,_=min(opt,key=lambda s:(abs(s[0]-x),s[1]))
            row.update(near=example(words,y,weight),near_paragraph=k)
        choices.append(row)
    assert previous==excluded
    out=dict(excluded=losses,orientation={m:tally(choices,False,m) for m in MODES},
             comparison={m:tally(choices,True,m) for m in MODES})
    out['screen']=all(x is not None and x<.05 for x in
                      (out[k]['all']['p'] for k in ('orientation','comparison')))
    print(out)
    out['rows']=choices
    (order.HERE/'transfer.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main(Path(sys.argv[1]))
