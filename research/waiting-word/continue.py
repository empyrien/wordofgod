"""Combine an entire masked booklet and its previously withheld second cut."""
from pathlib import Path
import re,sys

MORE="""Read the anonymous Arabic and Persian quotations in order. The slash introduces the rest of the same selection. The square marks show the word to follow and ‖ marks places to inspect. Read all the words in order. A fragment is fine. No outside sources, tools or discussion.
Does the first thought continue into the second part? Does the new join marked ‖ after the slash make sense? Y clear, U one doubtful connection, N fails, X if no continuation was supplied. Give a concise literal interpretation including what links across the join or a specific failure.
One line per ID in order with four fields, no other bars, headings or explanations.
ID|Y U N or X for whole thought|reading or specific failure|Y U N or X for second join
"""


def cards(p):
    out={}
    for piece in re.split(r'\nCard ',p.read_text())[1:]:
        i,s=piece.strip().split('\n',1)
        assert i.isdigit() and i not in out
        out[i]=s.strip()
    return out


def main(src,out):
    out.mkdir()
    for j in range(1,4):
        a=cards(src/'readers'/f'booklet-{j}.txt')
        b=cards(src/'withheld'/f'continuation-{j}.txt')
        assert list(a)==list(b) and len(a)==15
        for letter in 'ab':
            folder=out/f'd{j}{letter}'
            folder.mkdir()
            (folder/'read.txt').write_text(MORE)
            (folder/'cards.txt').write_text(''.join(f'{i} {a[i]} / {b[i]}\n' for i in a))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
