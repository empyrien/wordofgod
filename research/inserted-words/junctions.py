"""python3 -B junctions.py PACKETS NEW_DIR [ANSWERS]
Build the marked, masked follow-up and optionally grade two saved ballots.
"""
from collections import defaultdict, Counter
from pathlib import Path
import sys
from cards import HERE, rows, gaps, address, digest, dump

GUIDE = """Treat each numbered quotation as literary Arabic or Persian. Two slashes are editorial marks only. At each slash decide if the words actually connect in syntax or a coherent transition. Y = yes, U = one doubtful linkage, N = no. Allow ordinary punctuation, idiom, an open beginning or end, coordination and clear grammatical ellipsis. A string of separate titles or phrases, a missing required internal complement, or guessing a word is insufficient. Do not rewrite, transpose or delete. Judge each quotation independently even if some pieces recur. Write ID|first slash Y/U/N|second slash Y/U/N|literal English reading, explaining the grammar or problem at BOTH slashes. No headers or other bars. Do not consult external material or other readers."""


def generate(ready,out):
    paths={address(r):r for r in rows(HERE/'scan/paths.tsv')}
    strings={s.split(' ',1)[0]:s.split(' ',1)[1].split() for f in ready.glob('a[0-9]*.txt')
             for s in f.read_text().splitlines()}
    data=[]
    for r in rows(HERE/'opening/key.tsv'):
        tag,kind,card=r['path'],r['kind'],r['card']
        if tag.split('/')[3][:2]!='BH' or kind not in ('inserts','reverse','prose'):
            continue
        lens=[n for x,n in gaps(paths[tag])[:3]]
        if kind=='reverse':
            lens.reverse()
        w=strings[card]
        assert len(w)==sum(lens)
        w=w[:lens[0]]+['/']+w[lens[0]:-lens[2]]+['/']+w[-lens[2]:]
        data.append((tag,kind,card,' '.join(w)))
    cards=sorted({t[-1] for t in data},key=lambda t:digest('with marks/'+t))
    ids={t:str(i+401) for i,t in enumerate(cards)}
    out.mkdir()
    (out/'instructions.txt').write_text(GUIDE+'\n',encoding='utf8')
    for name in ('x','y'):
        with (out/(name+'.txt')).open('w',encoding='utf8') as f:
            for s in sorted(cards,key=lambda s:digest(name+'/marks/'+s)):
                print(ids[s],s,file=f)
    dump(out/'lookup.tsv','path kind original marked sha256',([t,k,c,ids[s],digest(s)] for t,k,c,s in data))
    print('cards',len(cards))


def report(out,votes):
    data=rows(out/'lookup.tsv')
    records=defaultdict(dict)
    for name in ('x','y'):
        for line in (votes/(name+'.psv')).read_text().splitlines():
            i,u,v,gloss=line.strip().split('|')
            assert i not in records[name] and all(z in ('Y','N','U') for z in (u,v)) and gloss.strip()
            records[name][i]=u+v
        assert set(records[name])=={r['marked'] for r in data}
    count=defaultdict(Counter)
    audit=[]
    paired=defaultdict(dict)
    for r in data:
        i=r['marked']
        x,y=records['x'][i],records['y'][i]
        k=r['kind']
        paired[r['path']][k]=x+y=='YYYY'
        tally=count[k]
        tally['n']+=1
        tally['joint']+=x+y=='YYYY'
        tally['possible']+='N' not in x+y
        tally['x']+=x=='YY'
        tally['y']+=y=='YY'
        audit.append([r['path'],k,i,x,y])
    dump(out/'votes.tsv','path kind card x y',audit)
    dump(out/'counts.tsv','kind n joint possible x y',
         ([k,d['n'],d['joint'],d['possible'],d['x'],d['y']] for k,d in sorted(count.items())))
    print('orig,reverse',Counter((v['inserts'],v['reverse']) for v in paired.values()))


if __name__=='__main__':
    generate(Path(sys.argv[1]),Path(sys.argv[2]))
    if len(sys.argv)==4:
        report(Path(sys.argv[2]),Path(sys.argv[3]))
