"""Give all cards six more words. Never load the variants or source labels."""
import json
import sys
from pathlib import Path

INSTRUCTIONS="""Independent literary reading. Each numbered entry contains eight words followed by / and six more. The slash is not punctuation. Is there one connected reading through ALL 14 words, in which the last six carry forward the thought of the first eight? A fragment may begin or end mid-sentence. Keep every word in order. An unrelated fresh sentence, a list or a familiar formula alone is insufficient. No discussion, external sources or additional language tools.
Y clear, U one doubtful link only, N fails. Explain the connection across the slash, including who does what and at least two specific grammatical links in the next six, or give a concrete problem. No further bars, headings or commentary. One line per ID in order:
ID|Y U or N|literal English reading or reason, include uncertainties
"""


def make(base,out):
    more=json.loads((base/'continuation.json').read_text())['cards']
    for n,d in enumerate('AB',1):
        cards=json.loads((base/('cards_deck'+d+'.json')).read_text())['cards']
        rows=[]
        for card in cards:
            i=str(card['card_id'])
            x,y=card['words'],more[i]['words']
            assert len(x)==8 and len(y)==6
            rows.append(i+' '+' '.join(x)+' / '+' '.join(y))
        root=out/('d%d'%n)
        root.mkdir(parents=True)
        (root/'read.txt').write_text(INSTRUCTIONS)
        (root/'cards.txt').write_text('\n'.join(rows)+'\n')


if __name__=='__main__':
    make(Path(sys.argv[1]),Path(sys.argv[2]))
