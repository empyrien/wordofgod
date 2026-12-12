"""Post-score diagnostic. Give each single boundary the actual missing width."""
from restore import HERE,json,Path,sys,GROUP,segments,choose,defaultdict,Counter
r=json.loads((HERE/'proposals.json').read_text())['rows']
checks=json.loads((HERE/'evaluation.json').read_text())['checks']
queries=defaultdict(list)
for a in checks:
    v=r[a['row']-1]
    for side in ['before','after']:
        queries[tuple(v[side].split())].append((side,len(a['answer'].split())))
queries={k:set(t) for k,t in queries.items()}
cache=defaultdict(set)
for pin,j,parts in segments(Path(sys.argv[1])):
    for words in parts:
        for t in range(3,len(words)+1):
            q=tuple(words[t-3:t])
            if q not in queries:continue
            for side,n in queries[q]:
                i=t if side=='before' else t-3-n
                if 0<=i<=len(words)-n:
                    cache[q,side,n].add((' '.join(words[i:i+n]),GROUP[pin]))
summary=defaultdict(Counter)
for a in checks:
    v=r[a['row']-1]
    n=len(a['answer'].split())
    count=summary[v['pin'][:2]+('_long' if n>=3 else '_short')]
    count['total']+=1
    count['proposal']+=int(v['proposal']==a['answer'])
    for side in ['before','after']:
        key=tuple(v[side].split()),side,n
        pool=[p for p in cache[key] if p[1]!=GROUP[v['pin']]]
        best=choose(pool)[0]
        count[side]+=int(best==a['answer'])
print(summary)
if '--create' in sys.argv:
    with (HERE/'length.json').open('x') as h:
        h.write(json.dumps(summary,indent=1)+'\n')
else:assert json.loads((HERE/'length.json').read_text())==summary
