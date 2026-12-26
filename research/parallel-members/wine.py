"""Diagnose overlap among the trial cards only. python3 -B wine.py RAW PREP OLDER_TSV DATA"""
from pathlib import Path
from difflib import SequenceMatcher
from itertools import combinations,product,takewhile
from collections import Counter,defaultdict
import sys,re
import stair
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'nineteen-rivers'))
from cry import books,write,read,fold,dictionaries,clauses,lexicon
from positions import raw_text

PAIR={'BH00232':11,'BH00306':93}
ORDERS=(*stair.ORDERS,stair.AS_WRITTEN)
PERSIAN='چه لطيف است اين خمر طهور از'


def parts(raw,b):
    by_work=defaultdict(set)
    for k,x in b.items():by_work[x['id']].add(k)
    store={}
    for line in (raw/'forms.tsv').open():
        if line[:7] in by_work:
            h,q,*ts=line.split()
            store[h,int(q)]=list(map(fold,ts))
    def slice_at(h,span):
        p,i,j=map(int,re.split(r'[.-]',span))
        z=tuple(store[h,p][i-1:j])
        assert len(z)==j-i+1
        return z
    return {k:{o:[slice_at(x['id'],s) for s in x[o].split()] for o in ORDERS} for k,x in b.items()}


def compare(b,labels,cards):
    rows=[]
    counts=Counter()
    shared=defaultdict(list)
    for k,v in cards.items():
        n=sum(labels[k,t] for t in stair.ORDERS)
        counts[b[k]['id'][:2],n,labels[k,'123'],labels[k,'as_written']]+=1
    each={k:{o:sum(x,()) for o,x in z.items()} for k,z in cards.items()}
    for i,j in combinations(cards,2):
        for a,t in product(ORDERS,repeat=2):
            x,y=each[i][a],each[j][t]
            prefix=len(list(takewhile(lambda z:z[0]==z[1],zip(x,y))))
            anyrun=SequenceMatcher(None,x,y,autojunk=False).find_longest_match().size
            side=('control' if stair.AS_WRITTEN in (a,t) else
                  'both123' if a==t=='123' else 'other')
            shared[side].append((prefix,anyrun))
            if max(prefix,anyrun)>=5 or {b[q]['id'] for q in (i,j)}==PAIR.keys():
                rows.append(dict(left=i,first=a,right=j,second=t,start=prefix,longest=anyrun,
                               both_pass=labels[i,a]*labels[j,t]))
    tot=[]
    for k,v in shared.items():
        tot.append(dict(group=k,n=len(v),start7=sum(z[0]>=7 for z in v),
                   longest7=sum(z[1]>=7 for z in v),max_start=max(z[0] for z in v),
                   max_any=max(z[1] for z in v)))
    sums=[dict(author=a,accepted=n,first=f,control=c,cases=v) for (a,n,f,c),v in sorted(counts.items())]
    return dict(similar=rows,overlaps=tot,pattern=sums)


def candidates(b,cards):
    words={}
    for k,x in b.items():
        h=x['id']
        if h not in PAIR:continue
        d=cards[k]
        for s in range(3):
            for j in range(3):
                o=next(o for o in stair.ORDERS if int(o[j])==s+1)
                item=d[o][j]
                if j<2:words[h+'-'+str(j+1)+str(s+1)]=item
                if j==2:
                    # Short ending with a repeated refrain removed, up to three words only.
                    words[h+'-'+str(j+1)+str(s+1)]=item[:3]
        for i,j in product('123',repeat=2):
            words[h+'-'+i+'x'+j]=words[h+'-1'+i]+words[h+'-2'+j]
        assert ' '.join(words[h+'-1x2'])==PERSIAN
    return words


def scan(raw,prep,older,tokens):
    birds=dictionaries(clauses(raw))[2]
    acts=lexicon()
    tests=defaultdict(dict)
    for key,val in tokens.items():tests[val[0]].setdefault(val,[]).append(key)
    sites=[]
    cnt=Counter()
    windows=[]
    for base,w,ref in books(raw,prep,older):
        h=base['work']
        for i,t in enumerate(w):
            if t not in tests:continue
            for target,ids in tests[t].items():
                if tuple(w[i:i+len(target)])!=target:continue
                for key in ids:
                    cnt[key,base['author']]+=1
                    sites.append(dict(query=key,work=h,start=ref(i),end=ref(i+len(target)-1)))
        if h not in PAIR:continue
        idx=[i for i,x in enumerate(w) if ref(i).startswith(str(PAIR[h])+'.')]
        for side,ix in [('before',range(max(0,min(idx)-100),min(idx))),
                        ('after',range(max(idx)+1,min(len(w),max(idx)+101)))]:
            by_tag=lambda c:[i for i in ix if acts.get(w[i])==c]
            peaks=[i for i in ix if birds.get(w[i])=='P']
            rhyme=[i for i in ix if re.fullmatch(r'[وف]?(ال)?[رغ]ن[هة]',w[i])]
            windows.append(dict(work=h,side=side,n=len(ix),first=ref(ix[0]) if ix else '',
                        last=ref(ix[-1]) if ix else '',S=len(by_tag('S')),D=len(by_tag('D')),
                        K=len(by_tag('K')),song_words=len(rhyme),peacocks=len(peaks),
                        near=sum(abs(i-j)<=6 for i in peaks for j in by_tag('S'))))
    stats=[dict(key=k,words=len(z),**{a:cnt[k,a] for a in ('BH','BB','AB','MS','SA','SK')})
           for k,z in tokens.items()]
    assert len(windows)==4 and sum(sum(list(u.values())[2:]) for u in stats)==len(sites)
    return dict(windows=windows,totals=stats,sites=sites)


def main(raw,prep,older,out):
    blocks={int(q['block']):q for q in read(out/'shorter-blocks.csv') if q['use']=='read_now'}
    marks={q['card']:int(q['mark']) for q in read(out/'ratings.csv')}
    labels={(int(q['block']),q['order']):marks[q['card']] for q in read(out/'shorter-key.csv')}
    cards=parts(raw,blocks)
    assert len(blocks)*7==len(labels)
    data=compare(blocks,labels,cards)
    data.update(scan(raw,prep,older,candidates(blocks,cards)))
    for label,rows in data.items():
        write(out/('wine-'+label+'.csv'),' '.join(rows[0]),rows)
        if label in ('overlaps','windows'):print(label,rows)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
