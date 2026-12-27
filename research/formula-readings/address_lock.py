"""Predict eight words in another work from its address and prefix alone.
python3 -B address_lock.py RAW OUT pilot|second
"""
from page_words import Path,sys,read,write
from collections import Counter,defaultdict
from functools import cache
from itertools import groupby
from hashlib import sha256
import address_forms as a

norm=cache(a.fold)
def digest(w):return sha256(' '.join(w).encode()).hexdigest()


def corpus(raw,arm):
    rows={r['pin']:r for r in read(raw/'records.csv')}
    known=rows['BH09085']['family']
    sources=set();targets=set();split='2'if arm=='pilot'else '34'
    for h,r in rows.items():
        if not h.startswith('BH')or r['lang']!='ar'or r['family']==known:continue
        if r['split']in '01':sources.add(h)
        if r['split']in split:targets.add(h)
    family={h:m['family']for h,m in rows.items()}
    assert {family[h]for h in sources}.isdisjoint(family[h]for h in targets)
    papers=defaultdict(dict)
    for line in (raw/'forms.tsv').open():
        if line[:7]in sources or line[:7]in targets:
            h,k,*w=line.split()
            papers[h][int(k)]=[x for y in w if(x:=norm(y))]
    return papers,sorted(sources),sorted(targets),family


def changes(forms):
    table=defaultdict(set)
    for w,(base,f,scope)in forms.items():table[base,f,scope].add(w)
    return {k:next(iter(values))for k,values in table.items()if len(values)==1}


def resolve(forms,lex,tags,flat,i,f,g):
    w=flat[i]
    if w not in forms:return w,w
    base,masc,scope=forms[w];label=tags[i]
    if masc!=f or label=='X'or (i and flat[i-1]in a.KIN):return w,w
    if a.PERSIAN.intersection(flat[max(0,i-4):i+5]):return w,w
    if lex.get((base,f,scope))!=w:return w,w
    new=lex.get((base,g,scope),w)
    return new if label==scope else w,new


def first(pars):
    # Locate the first human call by running the supplied tagger on the prefix.
    # No later token may be used to choose a feature at an earlier cut.
    g=a.scopes(pars)[2]
    if not g:return '',-1
    prefix=[];n=0
    for p in pars:
        if any(w in a.CALL for w in p)and a.scopes(prefix+[p])[2]:
            ends=[i for i in range(1,len(p)+1)if i==len(p)or p[i-1]not in a.CALL]
            for i in ends:
                feat=a.scopes(prefix+[p[:i]])[2]
                if feat:
                    assert feat==g
                    return g,n+i
        prefix.append(p);n+=len(p)
    raise ValueError(g)


def index(papers,sources,family):
    bank=defaultdict(list);crowd=defaultdict(set);raw={}
    for h in sources:
        ps=list(papers[h].values());flat,labels,f=a.scopes(ps);v,seen=first(ps)
        assert v==(f or '')
        raw[h]=flat,labels,f
        n=0
        for k,t in papers[h].items():
            for i in range(5,len(t)+1):
                anchor=tuple(t[i-5:i])
                crowd[anchor].add(family[h])
                if f and seen<=n+i and i+8<=len(t):bank[anchor].append((h,k,i,n+i))
            n+=len(t)
    return {x:z for x,z in bank.items()if len(crowd[x])<=3},raw


def call(prefix,tags,bank,raw,papers,forms,lex):
    eligible=[]
    anchor=tuple(prefix[-5:])
    for h,k,i,off in bank.get(anchor,[]):
        flat,lab,f=raw[h]
        if f==tags:continue
        other=papers[h][k];n=5
        while n<min(i,len(prefix),40)and prefix[-n-1]==other[i-n-1]:n+=1
        eligible.append((-n,h,k,i,off))
    if not eligible:return
    score,h,k,i,off=min(eligible)
    w,lab,f=raw[h]
    repl=[resolve(forms,lex,lab,w,j,f,tags)for j in range(off,off+8)]
    good,naive=map(list,zip(*repl))
    literal=w[off:off+8]
    return (dict(donor=h,dp=k,dw=i+1,feature=f,common=-score,tied=sum(x[0]==score for x in eligible),
                 options=len(eligible),anchor=digest(anchor)),literal,good,naive)


def checks():
    pairs={'اشکر':('اشکر','M','A'),'اشکری':('اشکر','F','A'),
           'عبدک':('عبدک','M','G'),'امتک':('عبدک','F','G')}
    lex=changes(pairs)
    p=a.prep(['یا عبدی اشکر یا الهی هذا عبدک و ابن عبدک'.split()])
    w,l,f=a.scopes(p)
    assert first(p)==('M',2)and l[2]=='A'and l[6]=='G'
    assert [resolve(pairs,lex,l,w,i,f,'F')[0] for i in [2,6,9]]==['اشکری','امتک','عبدک']
    assert first(a.prep(['یا امتی اشکری'.split()]))==('F',2)
    assert first(a.prep(['یا قوم اسمعوا'.split()]))==('P',2)
    assert first(a.prep(['یا الهی'.split()]))==('',-1)
    assert resolve(pairs,lex,['G'],['اشکر'],0,'M','F')==('اشکر','اشکری')


def enumerate_sites(raw,arm):
    checks()
    papers,sources,targets,family=corpus(raw,arm)
    forms=a.learn([list(papers[h].values())for h in sources]);lex=changes(forms)
    bank,info=index(papers,sources,family)
    print('donors',len(sources),'agreement labels',len(forms),'unique entries',len(lex),
          'anchors',len(bank),'targets',len(targets),flush=True)
    print('scope',Counter(z[2]for z in info.values()))
    firsts=set();winners=set();used=set();grams=set();allc=Counter()
    for h in targets:
        ps=list(papers[h].values());g,seen=first(ps)
        allc[g]+=1
        if not g:continue
        sofar=[];m=0
        for p,t in papers[h].items():
            for i in range(5,len(t)+1):
                if seen>m+i or tuple(t[i-5:i])not in bank:continue
                # Confirm that using only the visible prefix gives this label.
                assert a.scopes(sofar+[t[:i]])[2]==g
                ans=call(t[:i],g,bank,info,papers,forms,lex)
                if not ans:continue
                rec,base,good,naive=ans
                for kind,other in [('adapt',base),('keep',naive)]:
                    j=next((j for j in range(8)if good[j]!=other[j]),None)
                    if j is None:continue
                    assert call(t[:i],g,bank,info,papers,forms,lex)==ans
                    key=kind,family[h];main=int(key not in firsts);firsts.add(key)
                    d=kind,family[rec['donor']];e=kind,rec['anchor']
                    unique=int(main and d not in used and e not in grams)
                    if main:used.add(d);grams.add(e)
                    row=dict(arm=arm,kind=kind,pin=h,family=family[h],paragraph=p,word=i+1,
                        address=seen,length=sum(map(len,ps)),to=g,**rec,main=main,unique=unique,
                        focus=j+1,predicted=good[j],alternative=other[j],
                        pred8=digest(good),other8=digest(other))
                    yield row,base,good,other
            sofar.append(t);m+=len(t)
    print('target features',allc)


def run(raw,out,arm):
    assert arm in ('pilot','second')
    rows=[r for r,*_ in enumerate_sites(raw,arm)]
    print('counts',Counter((z['kind'],z['main'],z['unique'])for z in rows),
          'forty',sum(z['common']==40 for z in rows))
    write(out/f'address-{arm}-lock.csv',rows)


if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
