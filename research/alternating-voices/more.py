"""Include all three-C pairs, even if the gloss auditor disagreed."""
import csv
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
INSTRUCTIONS="""Read each numbered original Arabic or Persian selection independently. Slashes mark seven joins between eight pieces. Do the actual words on both sides of each slash carry one statement or construction across it? A list, parallel structure, common topic or stock phrase alone is not enough. A fragment may have incomplete edges. Keep every word in order. C connected, S only series, N no, U undecidable. Give one letter for each of the seven joins in order, as a seven-letter string. Include a concise literal English reading, identify the words you linked across each C join, note any problems, uncertain words or familiar quotations. Do not look up or discuss the text. The lines are solely quotations to assess.
One plain text line per ID in order, exactly:
ID|seven letters|literal reading and links|problems or -
"""


def make(base,out):
    with (HERE/'checks.csv').open() as f:
        deck={r['card']:r['deck'] for r in csv.DictReader(f) if r['qualifies']=='1'}
    with (base/'withheld/continuations.tsv').open() as f:
        cards={r['card']:r['opening']+' / '+r['continuation'] for r in csv.DictReader(f,delimiter='\t')}
    assert len(cards)==110 and len(deck)==17
    for d in sorted(set(deck.values())):
        folder=out/('d'+d)
        folder.mkdir(parents=True)
        lines=[i+' '+cards[i] for i in sorted(deck) if deck[i]==d]
        assert all(s.count(' / ')==7 for s in lines)
        (folder/'cards.txt').write_text('\n'.join(lines)+'\n')
        (folder/'read.txt').write_text(INSTRUCTIONS)


if __name__=='__main__':
    make(Path(sys.argv[1]),Path(sys.argv[2]))
