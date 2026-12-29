"""Check manuscript references around the gaps. All outputs are positions and costs.
python3 -B neighbours.py RAW PREP PAGE_SEEK OUT
"""
from page_words import read,letters,Path,sys,write,docs,locate,defaultdict,get
from itertools import combinations
KEYS=('BH01063','BH00382','BH00276','BH00178','BH00554')


def run(raw,prep,prog,out):
    works=defaultdict(dict)
    for s in (raw/'forms.tsv').open():
        if s[:7]not in KEYS:continue
        h,p,*w=s.split()
        works[h][p]=letters(''.join(w))
    queries={}
    for h in KEYS:
        body=''.join(works[h].values())
        queries[h]=body
        queries[h+'-A']=body[:150]
        queries[h+'-Z']=body[-150:]
        queries.update({h+'-'+k:w for k,w in works[h].items()if len(w)>=100})
    pairs=[]
    for a,b in combinations(KEYS,2):
        for h,j in [(a,b),(b,a)]:
            for r in locate(prog,[(0,0,queries[j])],{h+y:queries[h+y]for y in ('','-A','-Z')}):
                pairs.append(dict(in_work=j,**r))
    write(out/'speech-related.csv',pairs)
    rows=[]
    # Search shorter openings first, including page 8 separately.
    for v,doc in docs(prep):
        ref=[x for x in doc if x[0]==8]
        if ref:
            for r in locate(prog,ref,{h+'-A':queries[h+'-A']for h in KEYS}):
                rows.append(dict(volume=v,scope='page8',**r))
        for r in locate(prog,doc,queries):
            rows.append(dict(volume=v,scope='volume',**r))
            if r['pass80'] and '-'not in r['pin']:print(v,r['pin'],r['ratio'],r['first'],r['last'],flush=True)
    assert sum(r['scope']=='volume'for r in rows)==53*len(queries)
    write(out/'speech-volumes.csv',rows)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
