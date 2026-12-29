"""Test the observed replacement explicitly. python3 -B two_voices.py RAW PREP PAGE_SEEK OUT"""
from page_words import Path,sys,write,docs,letters,locate,read,defaultdict
from itertools import groupby

SITES={19:[(192,194),(104,106)],32:[(175,177),(96,98)]}

def spans(raw):
    intervals={'BH00028':(39,41),'BH00009':(129,131),'BH09863':(1,99999)}
    query={}
    for h,lines in groupby((l for l in (raw/'forms.tsv').open()if l[:7]in intervals),key=lambda l:l[:7]):
        lo,hi=intervals[h]
        ps={int(p):letters(''.join(w))for _,p,*w in map(str.split,lines)if lo<=int(p)<=hi}
        query[h]=''.join(ps.values())
        if h!='BH09863':
            assert list(ps)==list(range(lo,hi+1))
            query[h+'-prayer']=ps[hi]
    assert len(query)==5
    return dict(sorted(query.items()))


def compare(raw,query):
    pieces=[]
    for h,lines in groupby((l for l in (raw/'forms.tsv').open()if l.strip()),key=lambda l:l[:7]):
        body=''.join(letters(''.join(row[2:]))for row in map(str.split,lines))
        for key,v in query.items():
            prefix=v[:40]
            if prefix in body or v[-40:]in body or v[len(v)//2-20:len(v)//2+20]in body:
                pieces.append(dict(query=key,record=h,left=body.count(prefix),end=body.count(v[-40:]),
                               middle=body.count(v[len(v)//2-20:len(v)//2+20]),complete=body.count(v)))
    return pieces


def run(raw,prep,prog,out):
    q=spans(raw)
    write(out/'page-replace-parallels.csv',compare(raw,q))
    allrows=[];rows=[]
    for v,doc in docs(prep):
        allrows.extend(dict(volume=v,**m)for m in locate(prog,doc,q))
        if v not in SITES:continue
        for a,b in SITES[v]:
            tape=[d for d in doc if a<=d[0]<=b]
            for m in locate(prog,tape,q):
                rows.append(dict(volume=v,lo=a,hi=b,**m))
                print(v,a,m['pin'],m['n'],m['ratio'],m['first'],m['last'],flush=True)
    assert len(allrows)==53*5 and len(rows)==20
    write(out/'page-replace.csv',rows)
    write(out/'page-replace-whole.csv',allrows)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
