"""Post-screen audit. Check physical distances and inherited phrases.
python3 -B nearby.py RAW OUTPUT [PRIVATE_CONTEXTS]
"""
from sweep import read
from stream import alphabet, write, words, records, HERE, Path, sys, select, samples
from collections import Counter

def main(raw,out,report=None):
    v,_=alphabet(raw)
    rows=[r for r in read(HERE/'sweep/screen.csv') if r['inspect']=='1'
          and r['kind'] in ('actual','alternative','shuffle')]
    keys={r['key']:r for r in read(HERE/'sweep/key.csv')}
    need={r['work'] for r in rows}
    data={h:w for h,f,lang,b,w in records(raw,('BH','BB')) if h in need}
    ws=words(raw,need)
    candidates=[]
    phrases=set()
    details=[]
    for r in rows:
        h=r['work']
        k=keys[r['keyA']]
        w=data[h]
        assert len(w)==len(ws[h])
        at,value,other=select(v,w)
        q=samples(h,w,at,other)[r['kind']]
        i=int(r['start'])-1
        assert [a+1 for a in q[i:i+int(r['count'])]]==list(map(int,k['one_based_words'].split()))
        joint=int(r['length'])>=6
        if joint:
            a,b=int(r['lo']),int(r['hi'])
        else:
            j=next(j for j in 'AB' if r['grade'+j]=='3')
            a,b=int(r['first'+j]),int(r['last'+j])
        a+=i-1
        b+=i
        idx=q[a:b]
        x=tuple(w[n] for n in idx)
        code=value if r['kind']=='alternative' else 19
        assert all(v[w[n-1]]==code for n in idx)
        tests={x[i:j] for i in range(len(x)) for j in range(i+3,len(x)+1)}
        phrases.update(tests)
        meta=[h,r['kind'],int(joint),code,a+1,b,len(idx),max(idx)-min(idx)+1,
              len({ws[h][n][0] for n in idx}),min(max(g)-min(g)+1 for g in
                  (idx[k:k+4] for k in range(len(idx)-3))),len(q)-b]
        candidates.append((meta,tests))
        def render(indices):return ' '.join(ws[h][n][2] for n in indices)
        details.append(f'{h} {r["kind"]} {a+1}-{b}\n{render(q[max(a-6,0):a])} | {render(idx)} | {render(q[b:b+12])}')
    found=Counter()
    first={}
    beginnings={s[0] for s in phrases}
    triples={s[:3] for s in phrases}
    for h,f,lang,b,w in records(raw,('BH','BB','AB')):
        for i,t in enumerate(w):
            if t in beginnings and tuple(w[i:i+3]) in triples:
                for size in range(3,min(1+max(map(len,phrases)),len(w)-i+1)):
                    x=tuple(w[i:i+size])
                    if x not in phrases:break
                    first.setdefault(x,(h,i+1))
                    found[x]+=1
    result=[]
    for meta,tests in candidates:
        best=sorted((x for x in tests if found[x]),key=lambda t:(-len(t),first[t]))
        match=[len(best[0]),*first[best[0]],found[best[0]]] if best else [0,'','',0]
        result.append(meta+match)
    assert len(result)==12
    out.mkdir(exist_ok=True)
    write(out,'contexts','work kind joint marker first last length source_span distinct_paras tightest_four_span remaining longest_run_at_least3 sample position occurrences_of_sample',result)
    if report:report.write_text('\n'.join(details)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
