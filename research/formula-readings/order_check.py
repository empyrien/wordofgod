"""Test score sensitivity to word order with masked breaks. See order-plan.md.
python3 -B order_check.py RAW DATA OUT
"""
import csv,math,sys
from collections import Counter
from pathlib import Path
from itertools import accumulate
from breaks import read,write,digest,rng,clean,split,jumble,data,LANG,permute,letters
from ordered_words import make_scorer
from word_breaks import make_scorer as lexical

SPLIT=[list(range(17)),list(range(17,34))]


def eighty(choices,train):
    screens=set()
    for lines in train.values():
        for row in lines:
            s=row.replace(' ','')
            screens.update(s[i:i+32].encode() for i in range(len(s)-31))
    used=set()
    for _,pin,p,fam,w in sorted(choices):
        if fam in used:continue
        s=''.join(w)
        if any(s[i:i+32].encode() in screens for i in range(len(s)-31)):continue
        used.add(fam)
        yield pin,p,fam,w
        if len(used)==80:break
    assert len(used)==80


def segments(w,a,mid,b):
    """Cut at the original spaces within each half, never at the edges."""
    spans=[(i-len(t),i,t) for i,t in zip(accumulate(map(len,w)),w)]
    s=''.join(w)
    halves=[]
    for lo,hi in ((a,mid),(mid,b)):
        words=[(i,j,t) for i,j,t in spans if lo<=i and j<=hi]
        assert words
        halves.append((s[lo:words[0][0]],[t for i,j,t in words],s[words[-1][1]:hi]))
    return halves


def jumble_halves(halves,r=None,pair=False):
    result=[]
    for start,w,end in halves:
        z=w.copy()
        if r is not None:r.shuffle(z)
        if pair:
            for i in range(1,len(z),2):z[i-1],z[i]=z[i],z[i-1]
        result.extend([start,*z,end])
    return ''.join(result)


def value(f,s):
    x=f(s)
    assert math.isfinite(x)
    return round(x,8)


def tail(truth,foil):
    better=sum(x>=truth for x in foil)
    return (better+1)/(len(foil)+1)


def check(raw,src,out):
    train,choices=data(raw)
    initial={(r['pin'],int(r['paragraph']),r['arm']):r for r in read(src/'breaks-controls.csv')}
    lead=[r for r in read(src/'vertical-letters.csv') if r['reader']=='lead']
    lengths={c:[len(clean(letters(r[k]))) for r in lead] for c,k in zip('DH',['inside_right','inside_left'])}
    controls=[];stats=[];history=[]
    for lang in LANG:
        print(lang,'training',flush=True)
        score=make_scorer(train[lang])
        form=lexical(train[lang])
        if lang=='ar':
            history=historical(src,score)
            write(out/'order-history.csv',history)
        chosen=list(eighty(choices[lang],train))
        for j,(pin,p,fam,w) in enumerate(chosen):
            group='fresh' if j>=40 else 'development'
            c='DH'[j%2]
            L=lengths[c]
            tag=pin+' '+str(p)
            full=''.join(w)
            a=rng('offset '+tag).randrange(1,len(full)-sum(L))
            b=a+sum(L)
            mid=a+sum(L[:17])
            halves=segments(w,a,mid,b)
            real=full[a:b]
            assert jumble_halves(halves)==real
            cuts=split(real,L)
            piece_order=permute(cuts,SPLIT,rng('foil '+tag))
            arms={'genuine':real,'pieces':''.join(piece_order),
                  'words':jumble_halves(halves,rng('words '+tag))}
            assert arms['words']==jumble(w,a,mid,b,'words '+tag)
            others=[];forms=[]
            if group=='fresh':
                arms['pairs']=jumble_halves(halves,pair=True)
                r=rng('order other words '+tag)
                for _ in range(199):
                    z=jumble_halves(halves,r)
                    others.append(value(score,z))
                    forms.append(value(lambda t:form(t,L)[0],z))
            for arm,s in arms.items():
                pr=piece_order if arm=='pieces' else split(s,L)
                assert sorted(s)==sorted(real)
                v=value(score,s)
                lex=value(lambda t:form(t,list(map(len,pr)))[0],s)
                if group=='development':
                    old=initial.pop((pin,p,arm))
                    assert old['digest']==digest(s) and float(old['score'])==lex
                if arm=='genuine':base,baselex=v,lex
                controls.append(dict(lang=lang,group=group,pin=pin,family=fam,paragraph=p,
                    offset=a,lengths=c,arm=arm,whole_words=sum(len(x[1]) for x in halves),
                    digest=digest(s),score=v,lexical=lex,win=int(base>v) if arm!='genuine' else '',
                    lex_win=int(baselex>lex) if arm!='genuine' else '',
                    order_p=tail(v,others) if arm in ('genuine','words') and others else '',
                    lex_p=tail(lex,forms) if arm in ('genuine','words') and forms else ''))
            if j%10==9:print(lang,j+1,flush=True)
        for g in ('development','fresh'):
            for arm in ('genuine','pieces','words','pairs'):
                t=[row for row in controls if (row['lang'],row['group'],row['arm'])==(lang,g,arm)]
                if not t:continue
                assert len(t)==40
                stats.append(dict(lang=lang,group=g,arm=arm,n=len(t),
                    **{k:sum(x[k] for x in t) if t[0][k]!='' else '' for k in ['win','lex_win']},
                    **{k+'_pass':sum(x[k]<=.025 for x in t) if t[0][k]!='' else '' for k in ['order_p','lex_p']}))
        write(out/'order-progress.csv',stats)
        del score,form
    assert not initial
    write(out/'order-controls.csv',controls)
    write(out/'order-summary.csv',stats)


def historical(src,score):
    readings=read(src/'vertical-letters.csv')
    extra=read(src/'order-letters.csv')
    keys=read(src/'vertical-key.csv')
    old={(r['reader'],r['code']):r['digest'] for r in read(src/'breaks-historical.csv')}
    out=[]
    for leaf in ['15','21','47']:
        for trans in (['lead','reserve'] if leaf=='15' else ['new']):
            if leaf=='15':z=[r for r in readings if r['reader']==trans]
            else:z=[r for r in extra if r['leaf'][:-1]==leaf]
            assert len(z)==34 and [int(r['line']) for r in z]==list(range(1,18))*2
            for k in ['inside_right','inside_left']:
                block=[]
                for key in [row for row in keys if row['col']==k]:
                    o=[int(t)-1 for t in key['order'].split()]
                    x=[clean(letters(z[i][k])) for i in o]
                    s=''.join(x)
                    if leaf=='15':assert digest(s)==old[trans,key['code']]
                    sides=[[j for j,i in enumerate(o) if i//17==q] for q in (0,1)]
                    v=value(score,s)
                    r=rng('order history '+leaf+' '+trans+' '+key['code'])
                    others=[value(score,''.join(permute(x,sides,r))) for _ in range(199)]
                    block.append(dict(leaf=leaf,transcription=trans,col=k,code=key['code'],
                        rule=key['rule'],n=len(s),digest=digest(s),score=v,p=tail(v,others)))
                for q in block:
                    q['strict_first']=int(all(q['score']>u['score'] for u in block if q is not u))
                    out.append(q)
                print(leaf,trans,k,[(x['code'],x['p'],x['strict_first']) for x in block],flush=True)
    return out


if __name__=='__main__':check(*map(Path,sys.argv[1:]))
