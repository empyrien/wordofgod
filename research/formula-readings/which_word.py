"""Known-value masked word controls. Work-family exclusion, fitted separately by author.
python3 -B research/formula-readings/which_word.py RAW OUT
"""
from collections import Counter,defaultdict
from bisect import bisect_right
from pathlib import Path
from itertools import groupby
import re,sys
from numeral_advice import alphabet,records,write
from moon import value

# token to be hidden, fixed neighbor, direction of hidden token from neighbor
MASKS={'dawn':('الفجر','قبل',1),'day':('اليوم','عدة',1),
       'before':('قبل','الفجر',-1),'ranks':('مراتب','من',1)}

def solve():
    q=[value(MASKS[k][0])for k in ('dawn','before','ranks','day')]
    assert q==[314,132,643,87]
    for k,(t,_,_) in MASKS.items():
        known=sum(value(a)*(-1 if j=='day'else 1) for j,(a,b,c)in MASKS.items() if k!=j)
        assert (1002-known)*(-1 if k=='day'else 1)==value(t)

def gather(root,a,v,t):
    # Store families only for the values/words used in the trial via compact counters.
    live={t.index(x):(j,d)for j,(w,x,d)in MASKS.items()}
    extra={i:'prefix'for i,s in enumerate(t)if re.fullmatch('[وف]?[بكل]?قبل',s)}
    extra[t.index('عده')]='day_h'
    attention=set(live)|set(extra)
    frequency=Counter()
    papers=Counter()
    contexts=defaultdict(Counter)
    ctx_docs=defaultdict(Counter)
    occurrences=[]
    for p,f,l,b,w in records(root,(a,)):
        frequency.update(w)
        papers.update(set(w))
        found=set()
        for i,x in enumerate(w):
            if x not in attention:continue
            if x in live:
                k,d=live[x]
            else:
                k,d=extra[x],1
            par=bisect_right(b,i)
            j=i+d
            if j<0 or j>=len(w)or par!=bisect_right(b,j)or v[w[j]]<0:continue
            y=w[j]
            contexts[k][y]+=1
            found.add((k,y))
            occurrences.append((p,f,k,par+1,i+1,j+1,y))
            if x in live and x in extra:
                contexts[extra[x]][y]+=1
                found.add((extra[x],y))
                occurrences.append((p,f,extra[x],par+1,i+1,j+1,y))
        for k,y in found:ctx_docs[k][y]+=1
    return frequency,papers,contexts,ctx_docs,occurrences

def trial(root,o):
    solve()
    v,t=alphabet(root)
    mask=[]
    cand=[]
    examples=[]
    scores=[]
    coverage=[]
    full=[]
    for panel in ('BB','BH'):
        freq,works,cx,cw,occ=gather(root,panel,v,t)
        spec=dict(MASKS, prefix=MASKS['dawn'],day_h=MASKS['day'])
        for tag,(word,_,_) in spec.items():
            target=value(word)
            y=t.index(word)
            pool={i for i in freq if v[i]==target}
            ink={i for i in pool if len(t[i])==len(word)and (not word.startswith('ال')or t[i].startswith('ال'))}
            described=pool&set(cx[tag])
            for key,kset in [('abjad',pool),('length_and_article',ink),('neighbor',described),('both',ink&described)]:
                mask.append((panel,tag,key,target,len(kset),int(y in kset),sum(freq[i]for i in kset),
                             sum(cx[tag][i]for i in kset),sum(cw[tag][i]for i in kset)))
            for i in sorted(pool):
                cand.append((panel,tag,t[i],target,freq[i],works[i],int(i in ink),cx[tag][i],cw[tag][i]))
        # Remove every member of the inventory family containing the sole initially known example.
        drop={f for p,f,k,n,i,j,y in occ if p=='BB00039'}
        for p,f,k,n,i,j,y in occ:
            if v[y]==value(spec[k][0]):
                examples.append((panel,p,f,k,n,i,j,t[y],int(f in drop)))
        for k in spec:
            at=[(p,f,y)for p,f,s,n,i,j,y in occ if k==s and v[y]==value(spec[k][0])]
            for subset,use in (('all',at),('omit_BB00039',[r for r in at if r[1]not in drop])):
                coverage.append((panel,k,subset,len(use),len({p for p,f,y in use}),
                                 len({f for p,f,y in use}),len({y for p,f,y in use}),
                                 sum(t[y]==spec[k][0] for p,f,y in use)))
        # Predict the masked word from a supplied value, its neighbor or both.
        # Work on raw token events and report distinct pairs separately.
        events=defaultdict(Counter)
        families=defaultdict(Counter)
        for p,f,k,n,i,j,y in occ:
            if k in MASKS:
                events[f][k,y]+=1
                families[k,y][f]+=1
        # Only keep family word counts for words with the relevant numeric values.
        local=defaultdict(Counter)
        for p,f,l,b,w in records(root,(panel,)):
            if f in events:local[f].update(w)
        def ranking(q):
            return sorted(q,key=lambda i:(-q[i],t[i]))
        pool=defaultdict(list)
        for x in ranking(freq):
            if v[x]>=0:pool[v[x]].append(x)
        nexts={k:ranking(cx[k])for k in MASKS}
        both=defaultdict(list)
        for k in MASKS:
            for y in nexts[k]:both[k,v[y]].append(y)
            for r,q in groupby(sorted(cx[k],key=lambda x:v[x]),key=lambda x:v[x]):
                members=list(q)
                for y in members:
                    full.append((panel,k,v[y],t[y],cx[k][y],cw[k][y],len(families[k,y]),len(members)))
        def best(candidates,base,omit,tag=None,unique=False):
            winner,top=None,0
            only=None
            for i in candidates:
                if base[i]<top and (not unique or only is False):break
                n=base[i]-omit[(tag,i)if tag else i]
                if n==0:continue
                assert n>0
                if n>top or n==top and t[i]<t[winner]:
                    winner,top=i,n
                only=only is None
            return winner,only
        stats=defaultdict(Counter)
        for f,sub in events.items():
            topcx={k:best(nexts[k],cx[k],sub,k)[0]for k in MASKS}
            topv={}
            for (k,y),n in sub.items():
                target=v[y]
                if target not in topv:topv[target]=best(pool[target],freq,local[f])[0]
                joint,only=best(both[k,target],cx[k],sub,k,True)
                ok=sub[k,y]<cx[k][y]
                for unit,inc in (('tokens',n),('family_pairs',1)):
                    m=stats[k,unit]
                    m['n']+=inc
                    m['seen']+=inc*ok
                    m['value']+=inc*(topv[target]==y)
                    m['context']+=inc*(topcx[k]==y)
                    m['covered']+=inc*(joint is not None)
                    m['one']+=inc*bool(only)
                    m['forced']+=inc*(bool(only)and joint==y)
                    m['both']+=inc*(joint==y)
                    assert (joint!=y or ok)and (joint is not None or not ok)
        for (k,u),m in sorted(stats.items()):
            out=[panel,k,u]+[m[z]for z in 'n seen value context covered one forced both'.split()]
            scores.append(out)
            if u=='tokens':print(*out)
    write(o,'which-candidates','panel question word abjad tokens records ink_shape neighbor_tokens neighbor_records',cand)
    write(o,'which-counts','panel question constraint value types has_target all_tokens adjacent adjacent_word_record_pairs',mask)
    write(o,'which-places','panel work family question paragraph neighbor masked word held_out_family',examples)
    write(o,'which-removal','panel question sample pairs works families types target_tokens',coverage)
    write(o,'which-language','panel question abjad word occurrences records families types_same_value',full)
    write(o,'which-validation','panel question unit trials pair_attested value_top1 neighbor_top1 both_has_candidate both_only_one only_one_correct both_top1',scores)
    for r in mask:
        if r[1]=='dawn':print(*r)

if __name__=='__main__':
    raw,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=True)
    trial(raw,out)
