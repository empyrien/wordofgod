"""Split the frozen top 12 into four decks, one version of each per deck."""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent


def packets(results,out):
    key=json.loads((results/'key.json').read_text())['map']
    cards={r['number']:r['words'] for r in json.loads((results/'cards.json').read_text())}
    groups=sorted({r['site'] for r in key})
    arms=sorted({r['arm'] for r in key})
    assert len(groups)==12 and len(arms)==4 and len(cards)==48
    decks=defaultdict(dict)
    for r in key:
        i=r['number']
        d=(groups.index(r['site'])+arms.index(r['arm']))%4+1
        assert len(cards[i])==12 and i not in decks[d]
        decks[d][i]=' '.join(cards[i])
    for d in decks:
        assert len(decks[d])==12
        root=out/('d%d'%d)
        root.mkdir(parents=True)
        (root/'read.txt').write_bytes((HERE.parent/'unbroken-steps/second.txt').read_bytes())
        (root/'cards.txt').write_text(''.join(f'{i} {s}\n' for i,s in sorted(decks[d].items())))


if __name__=='__main__':
    packets(Path(sys.argv[1]),Path(sys.argv[2]))
