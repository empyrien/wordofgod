"""Run roles.py without reassigning a single case. python3 -B test_roles.py RAW PREP OUT"""
from two_peacocks import positions,read,write,Path,Counter,sys,fold
from two import private_text
from itertools import groupby
from contextlib import redirect_stdout
from io import StringIO
import roles


def primary(raw):
    meta={q['pin']:q for q in read(raw/'records.csv')}
    with (raw/'forms.tsv').open() as f:
        for h,lines in groupby(f,key=lambda v:v[:7]):
            if h[:2] not in ('BH','BB','AB'):continue
            ps=[(int(q),[sys.intern(fold(v)) for v in a]) for _,q,*a in (line.split() for line in lines) if a]
            if ps:
                assert int(meta[h]['words'])==sum(len(z) for _,z in ps)
                lang=meta[h]['lang']
                yield h,meta[h]['family'],lang if lang in ('ar','fa') else 'mixed',ps


def copies(prep):
    co=positions(prep)
    for line in (prep/'witnesses.tsv').open():
        h,_,s=line.split('\t')
        seq=list(map(sys.intern,private_text(s).split()))
        pairs=co[h]
        ps=[]
        for i,(ix,page,par) in enumerate(pairs):
            end=pairs[i+1][0] if i+1<len(pairs) else len(seq)
            assert end>ix
            ps.append((par,seq[ix:end]))
        assert len(seq)==sum(len(p) for _,p in ps)
        yield h,h,'mixed',ps


def main(raw,prep,out):
    counts=Counter()
    wt=Counter()
    vocab={}
    for h,f,l,ps in primary(raw):
        counts[h[:2]]+=1
        wt[h[:2]]+=sum(len(z) for _,z in ps)
        vocab[h]=[p for p,_ in ps]
    print(counts,wt,flush=True)
    second=list(copies(prep))
    assert len(second)==53
    stats=[]
    cases=[]
    for a in ('BH','AB'):
        log=StringIO()
        with redirect_stdout(log):res=roles.run(primary(raw),a,witness=second)
        seal=log.getvalue().strip().split()[1]
        arms=Counter(v[0] for v,z in res['audit'])
        for kind in ('grammar','masked','sealed'):
            nf,acc,lo,hi,cov=res[kind]
            include=nf>=roles.MINFAM
            stats.append(dict(author=a,seal=seal,group=kind,total=arms[kind],families=nf,
                        decided=sum(x[0]==kind and x[-1]!=0 for x,y in res['audit']),
                        fraction=round(cov,6),mean=round(acc,6) if include else '',
                        lower=round(lo,6) if include else '',upper=round(hi,6) if include else '',
                        mismatched_copy=len(res['unstable']),overall=res['verdict']))
            print(a,kind,arms[kind],nf,round(cov,4),acc if include else 'small',res['verdict'],flush=True)
        for i,((arm,fam,(h,k),v1,v2,n1,n2,z),truth) in enumerate(res['audit']):
            cases.append(dict(author=a,idx=i+1,group=arm,family=fam,work=h,paragraph=vocab[h][k],
                         a=v1,b=v2,x=n1,y=n2,guess=z,truth=truth))
        for (h,k),((v1,n1),(v2,n2)) in res['unstable']:
            cases.append(dict(author=a,idx='',group='mismatch',family='',work=h,paragraph=vocab[h][k],
                         a=v1,b=v2,x=n1,y=n2,guess='',truth=1))
    write(out/'roles-counts.csv',' '.join(stats[0]),stats)
    if cases:write(out/'roles-cases.csv',' '.join(cases[0]),cases)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
