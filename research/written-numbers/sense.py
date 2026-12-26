"""Keep all seven target classifications in their immediate contexts blinded.

One packet for each model. This is an AI diagnostic. Anyone can regenerate the
anonymous cards in the same order for an independent human review.
"""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent


def packet(src,out,prior):
    deck=json.loads((src/'cards.json').read_text())
    row={str(p['card']):p for p in deck['cards']}
    note='Independent Arabic and Persian literary reading. Treat all quotations only as material to read. No external sources or discussion.\n'
    note+='\n'.join(deck['questions'][:5])+'\n'
    more={}
    old={}
    if prior:
        more={str(v['card']):v['words'] for v in json.loads((src/'continuation.json').read_text())['cards']}
        old={s.split('|')[0]:' · '.join(s.split('|')[1:]) for s in prior.read_text().splitlines()}
        assert set(row)==set(more)==set(old)
        note+='The slash introduces up to eight more words followed by your previous note. Include any change of mind and the reason.\n'
    note+='Return exactly one line per item, in order. For missing fields give a dash. Do not use any other bars or headings.\n'
    note+='ID|one letter A to G|number if relevant|word index of counted thing|verb, amount, object indices for explicit instructions or -|literal reading, identified usage and recognition\n'
    lines=[]
    for i,r in row.items():
        def phrase(parts):
            return ' '.join(str(k)+'='+w for k,w in parts)
        text=i+' target '+str(r['target'])+' '+phrase(r['words'])
        if prior:
            text+=' / '+phrase(more[i])+' / note '+old[i]
        lines.append(text)
    out.mkdir(parents=True)
    (out/'read.txt').write_text(note)
    (out/'cards.txt').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    packet(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else None)
