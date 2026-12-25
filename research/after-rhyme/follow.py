"""Follow the candidate, shift, observed permutations and ordinary text equally.

Infer the fixed shift from its opening coordinates. Repeat each permutation
of the nine positions on the next nine. Keep a record of any shortfall.
"""
from pathlib import Path
import json
from collections import defaultdict
import csv
import sys
import study as s

HERE=Path(__file__).resolve().parent
NOTE="""Independent reading of anonymous literary Arabic and Persian material. Each quotation contains an opening of nine words, /, then nine more. Can the last eight or nine opening words AND the next nine be read as one connected passage? Explain what links the two parts across the slash. A fragment may be open at the edges. No omission, invention or transposition. Parallel formulas or a series of names alone are insufficient.
Y clear, U one doubtful internal link, N fails. Supply the literal reading, who does what and the most important connections, or name a specific failure with the later words. No outside sources or discussion. No additional bars, header or explanations. Give one line per ID in order:
ID|Y U or N|start 1 or 2 if Y or U otherwise 0|reading and links, or concrete problem
"""


def make(raw,results,out):
    key=json.loads((results/'key.json').read_text())
    pos={r['pin']:r['idx'] for r in key.values() if r['kind']=='candidate'}
    original=s.load_forms_tsv(raw/'forms.tsv',set(pos))
    index=s.load_forms_index(raw/'forms-index.tsv')
    norm={p:[index[i][1] for i in ids] for p,_,_,_,_,ids in s.parse_records_tsv(raw/'records.tsv') if p in pos}
    votes=defaultdict(list)
    for f in sorted((HERE/'answers').glob('*.psv')):
        for line in f.read_text().splitlines():
            i,m,begin,_=line.split('|')
            assert m in ('Y','U','N') and i in key
            votes[i].append(m)
    assert set(key)==set(votes) and all(len(v)==2 for v in votes.values())
    out.mkdir()
    decks=defaultdict(list)
    with (out/'follow.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['card','deck','pin','kind','votes','next_zero_based'])
        for i,r in key.items():
            p=r['pin']
            kind=r['kind']
            x=r['idx']
            v=''.join(votes[i])
            if 'Y' not in v and v!='UU':
                continue
            assert len(x)==9 and len(original[p])==len(norm[p])
            if kind=='prose_positive':
                assert x==list(range(x[0],x[0]+9))
                y=list(range(x[0]+9,min(x[0]+18,len(norm[p]))))
            elif kind=='rotation_control':
                candidates=set()
                for offset in range(s.GAP_MIN,s.GAP_MAX+1):
                    shifted=s.rotate(r['stops'],offset,len(norm[p]))
                    if shifted is not None:
                        a=s.onsets_from_stops(shifted,norm[p],18)
                        if a[:9]==x:
                            candidates.add(tuple(a[9:]))
                assert len(candidates)==1,(p,i,candidates)
                y=list(candidates.pop())
            else:
                a=s.onsets_from_stops(r['stops'],norm[p],18)
                assert a[:9]==pos[p] and sorted(x)==a[:9] and len(a)==18
                y=[a[9+a[:9].index(z)] for z in x]
            d=r['deck']+1
            w.writerow([i,d,p,kind,v,' '.join(map(str,y))])
            if len(y)==9:
                decks[d].append(i+' '+' '.join(original[p][a] for a in x)+' / '+' '.join(original[p][a] for a in y))
    for d,lines in sorted(decks.items()):
        t=out/('d%d'%d)
        t.mkdir()
        (t/'cards.txt').write_text('\n'.join(sorted(lines))+'\n')
        (t/'read.txt').write_text(NOTE)


if __name__=='__main__':
    make(*map(Path,sys.argv[1:]))
