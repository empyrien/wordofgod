"""Can real inscriptions, plain text and jumbled words be separated?
python3 -B breaks.py RAW DATA OUT
See breaks-plan.md. Python 3.12, NumPy 2.3.5.
"""
import csv
from collections import defaultdict, Counter
from pathlib import Path
import sys, random, math
from itertools import accumulate
from unspaced import clean, digest, read, write, LANG, ALPH
from vertical_read import letters
from word_breaks import make_scorer

SEED = 27240


def key(s):
    return digest(str(SEED)+' '+s)


def rng(s):
    return random.Random(int(key(s),16))


def data(raw):
    meta={m['pin']:m for m in read(raw/'records.csv')}
    other={m['family'] for m in meta.values() if m['panel'] in ('BB','BH')}
    choice={}
    for pin,m in meta.items():
        if m['panel'] not in ('AB','BH'):continue
        if m['panel']=='AB' and m['family'] in other:continue
        family=m['panel'],m['family']
        x=(-int(m['words']),pin)
        choice[family]=min(choice.get(family,x),x)
    use={p:meta[p] for _,p in choice.values() if meta[p]['lang'] in LANG}
    train={s:[] for s in LANG}
    can={s:[] for s in LANG}
    with (raw/'forms.tsv').open() as f:
        for line in f:
            if line[:7] not in use:continue
            pin,p,*t=line.rstrip('\n').split('\t')
            if not t: continue
            w=[z for x in t if(z:=clean(x))]
            if not w:continue
            m=use[pin]
            if m['panel']=='AB':
                train[m['lang']].append(' '.join(w))
            elif len(''.join(w))>=150:
                can[m['lang']].append((key(pin+' '+p),pin,int(p),m['family'],w))
    return train,can


def draw(choices,train,lang):
    # Store fixed-width windows as bytes to reduce peak memory.
    screens=set()
    for lines in train.values():
        for row in lines:
            s=row.replace(' ','')
            screens.update(s[i:i+32].encode() for i in range(len(s)-31))
    used=set()
    skips=0
    for _,pin,p,fam,w in sorted(choices):
        if fam in used:continue
        s=''.join(w)
        if any(s[i:i+32].encode() in screens for i in range(len(s)-31)):
            skips+=1
            continue
        used.add(fam)
        yield pin,p,fam,w
        if len(used)==40:break
    print(lang,'selected',len(used),'skipped overlaps',skips,flush=True)
    assert len(used)==40


def split(text,lengths):
    assert sum(lengths)==len(text)
    return [text[i-n:i] for i,n in zip(accumulate(lengths),lengths)]


def jumble(w,a,mid,b,seed):
    # Positions 0-based, upper endpoints exclusive. Keep the ends fixed.
    r=rng(seed)
    f=''.join(w)
    out=[]
    for u,v in ((a,mid),(mid,b)):
        words=[(i-len(s),i,s) for s,i in zip(w,accumulate(map(len,w))) if u<=i-len(s) and i<=v]
        if not words:
            out.append(f[u:v])
            continue
        z=[s for _,_,s in words]
        r.shuffle(z)
        out.append(f[u:words[0][0]]+''.join(z)+f[words[-1][1]:v])
        assert len(out[-1])==v-u
    return ''.join(out)


def permute(x,sides,randomizer):
    ans=x.copy()
    for positions in sides:
        bank=[x[i] for i in positions]
        randomizer.shuffle(bank)
        for i,b in zip(positions,bank):ans[i]=b
    return ans


def compare(scorer,x,sides,tag,n):
    assert len(x)==34 and sorted(sum(sides,[]))==list(range(34))
    def calc(z):
        val=scorer(''.join(z),[len(q) for q in z])[0]
        assert math.isfinite(val)
        return round(val,8)
    truth=calc(x)
    randomizer=rng(tag)
    above=0
    for _ in range(n):
        above+=int(calc(permute(x,sides,randomizer))>=truth)
    p=(above+1)/(n+1)
    return dict(n=sum(map(len,x)),digest=digest(''.join(x)),score=truth,
                draws=n,ge=above,p=p,detected=int(p<=.025))


def checks(model,train,lang):
    assert model('مدرسة',[5])[0]==0
    r=rng('fixed tests '+lang)
    for s in [''.join(z.split())[:60] for z in train[:5]]+[''.join(r.choices(ALPH,k=60)) for _ in range(4)]:
        assert model(s,[len(s)])[0]==0
        assert math.isfinite(model(s,[1]*len(s))[0])


def manuscript(model,folder):
    inputs=read(folder/'vertical-letters.csv')
    keys=read(folder/'vertical-key.csv')
    result=[]
    lengths={}
    for reader in ('lead','reserve'):
        data=[r for r in inputs if r['reader']==reader]
        for q in keys:
            c=q['code']
            order=[int(i)-1 for i in q['order'].split()]
            sides=[[j for j,i in enumerate(order) if i//17==k] for k in (0,1)]
            raw=[letters(data[i][q['col']]) for i in order]
            if reader=='lead':assert digest(''.join(raw))==q['sha256']
            x=[clean(w) for w in raw]
            if reader=='lead' and c in 'DH':lengths[c]=list(map(len,x))
            z=compare(model,x,sides,'ms '+reader+' '+c,19999)
            print(reader,c,z['score'],z['p'],flush=True)
            result.append(dict(reader=reader,code=c,rule=q['rule'],**z))
    return result,lengths


def run(raw,src,out):
    train,candidate=data(raw)
    controls=[]
    for lang in LANG:
        print(lang,len(train[lang]),sum(len(x.split()) for x in train[lang]),flush=True)
        model=make_scorer(train[lang])
        checks(model,train[lang],lang)
        if lang=='ar':
            ms,lens=manuscript(model,src)
            write(out/'breaks-historical.csv',ms)
        sides=[list(range(17)),list(range(17,34))]
        selected=list(draw(candidate[lang],train,lang))
        for i,(h,p,fam,w) in enumerate(selected):
            c='DH'[i%2]
            L=lens[c]
            total=sum(L)
            s=''.join(w)
            tag=h+' '+str(p)
            a=rng('offset '+tag).randrange(1,len(s)-total)
            x=split(s[a:a+total],L)
            scrambled=permute(x,sides,rng('foil '+tag))
            shuffled=split(jumble(w,a,a+sum(L[:17]),a+total,'words '+tag),L)
            for arm,items in [('genuine',x),('pieces',scrambled),('words',shuffled)]:
                ans=compare(model,items,sides,'test '+arm+' '+tag,999)
                controls.append(dict(lang=lang,pin=h,family=fam,paragraph=p,offset=a,lengths=c,arm=arm,**ans))
            if i%10==9:
                print(lang,i+1,Counter(r['arm']for r in controls if r['lang']==lang and r['detected']),flush=True)
    write(out/'breaks-controls.csv',controls)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
