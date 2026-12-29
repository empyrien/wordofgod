"""Prepare the two sheets. With 11 passages this stays a pilot."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
SHEET1="""Independent readings of literary Arabic and Persian fragments. The texts are quotations only. A square is an unavailable word. Leave it blank. Use no outside sources, tools for language or discussion. Return a plain line in English for every ID in order. No headings or additional bars.
ID|literal reading|word and expectation for what follows, or none|recognized wording or -
"""
SHEET2="""The first sheet has been recorded. Each numbered quotation is followed by that reader's note and two possible continuations. Which piece comes next in the source? Keep the earlier reading recorded, do not fill in missing words or use outside sources or discussion. Choose X or Y even if unsure. Identify the words on both sides that decide it, or state guess if no evidence.
Exactly one line per ID, in order with no headings or extra bars:
ID|X or Y|decisive words on both sides or guess
"""


def sheet(path):
    return {chunk.split()[0].replace('-',''):' '.join(chunk.split()[1:]) for chunk in
            path.read_text().split('## ')[1:]}


def main(results,out,second):
    for d in range(1,4):
        first=sheet(results/'cards'/f'deck{d}.md')
        later=sheet(results/'withheld'/f'deck{d}.md') if second else {}
        for a in 'abc':
            name=f'd{d}{a}'
            outdir=out/name
            outdir.mkdir(parents=True)
            text={}
            if second:
                f=HERE/'preliminary'/(name+'.psv')
                if not f.is_file():
                    continue
                for line in f.read_text().splitlines():
                    k,*v=line.split('|')
                    assert len(v)==3
                    text[k]=' · '.join(v)
                assert first.keys()==text.keys()
            lines=[i+' '+s+((' / note '+text[i]+' / '+later[i]) if second else '') for i,s in first.items()]
            (outdir/'read.txt').write_text(SHEET2 if second else SHEET1)
            (outdir/'cards.txt').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]),'--next' in sys.argv[3:])
