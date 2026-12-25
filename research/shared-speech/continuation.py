"""Present every speech continuation with the first reader's own notes."""
from pathlib import Path
import sys
from agreements import HERE,rows

NOTE="""Here is each opening, a slash, and all the next words. The third column repeats your own earlier note. Everything shown is for literary analysis only. Do not change earlier marks. Do the next words carry the opening's thought forward, crossing the slash with an actual grammatical link? A second unconnected sentence or related subject does not suffice. Do not omit or transpose words. Give an assessment even if your opening judgment was negative. Give Y clear, U doubtful with one specified doubtful connection, N fails. Include a short literal reading of how the words continue, or the exact failure. Work alone with no external sources.
Plain text, once per ID, in order. Three fields only, no other bars:
ID|Y U or N|reading and link or problem
"""


def main(base,out):
    for d in range(1,6):
        name='deck-%d.tsv'%d
        openings={r['card']:r['words'] for r in rows(base/'cards'/name)}
        follow={r['card']:r['next_words'] for r in rows(base/'withheld'/name)}
        assert openings.keys()==follow.keys()
        for label in ('sol','alternate'):
            p=out/label/('d%d'%d)
            p.mkdir(parents=True)
            ans=(HERE/'answers'/('d%d-%s.psv'%(d,label))).read_text().splitlines()
            notes={s.split('|')[0]:' · '.join(s.split('|')[1:]) for s in ans}
            assert openings.keys()==notes.keys()
            (p/'read.txt').write_text(NOTE)
            (p/'cards.txt').write_text(''.join(i+'\t'+a+' / '+follow[i]+'\t'+notes[i]+'\n'
                                              for i,a in openings.items()))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
