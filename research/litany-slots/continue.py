"""Keep every nonempty continuation and score short ones separately."""
from pathlib import Path
import sys
MORE="""Independently read each anonymous Arabic or Persian selection. The slash separates the first eight words from subsequent words. Do the exact words in the given order make a connected thought that continues through that point? A fragment may be open at the edges, but a list or repetition alone is insufficient. No discarding or rearranging words, no relying on outside sources or discussion. Mark Y yes, U only one uncertain link, N no. Give a literal reading, the link across the slash or failure and any recognition.
Return one plain line per ID in order with four fields and no other bars or headings.
ID|Y or U or N|literal reading and joins or failure|recognition or -
"""
def data(p):
    return dict(row.split('\t',1) for row in p.read_text().splitlines() if row and row[0].isdigit())


def main(src,out):
    a,b=[data(src/(n+'.txt')) for n in ('cards','continuation')]
    assert len(a)==158 and b.keys()<=a.keys()
    out.mkdir()
    for k in range(6):
        rows=[f'{i} {s} / {b[i]}' for i,s in a.items() if (int(i)-1)%6==k and b.get(i)]
        for letter in 'ab':
            folder=out/f'd{k+1}{letter}'
            folder.mkdir()
            (folder/'read.txt').write_text(MORE)
            (folder/'cards.txt').write_text('\n'.join(rows)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
