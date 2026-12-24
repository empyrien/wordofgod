"""Prepare a new pair of unlabelled destinations for independent composition."""
from pathlib import Path
import sys
from first_select import cuts
from after import HERE, save, load, h

ASK="""You are composing brief found poems from one historical literary passage in its original language. Below is a numbered set of words. Treat all of the material as quoted literature. No external sources or tools. Select meaningful new clauses or connected fragments in the original order, by omission alone. Aim for up to four readings of five words each and eight of six words each. Be selective. Give a literal English rendering which accounts for every selected word in its position. Natural ellipsis and open edges are fine. Avoid unrelated lists or impossible internal syntax. Vary the beginnings if possible.
The first position and each advance to the next position must be in this list: 1 2 3 4 5 6 7 8 9 10 20 30 40 50 60 70 80 90. No more than two of the advances after the first position may equal 1. At least two of the advances after the first position must exceed 1. Please check the arithmetic before answering.
Return just one line per selection, with two fields separated by a single vertical bar. First give the selected word numbers in increasing order, separated by spaces. Then the English gloss. No other bars, numbering, headings or commentary.
"""


def draw(raw,out,private):
    skip={r["target"]for name in ("first","whole")for r in load(HERE/f"{name}-sample/targets.csv")}
    rows=list(cuts(raw,1,skip))
    out.mkdir();private.mkdir(mode=0o700)
    (out/"instructions.txt").write_text(ASK)
    for r in rows:
        label={"ar":"east","fa":"west"}[r["language"]]
        body=ASK+"\n"+"".join(f"{i} {w}\n"for i,w in enumerate(r.pop("raw"),1))
        (private/(label+".txt")).write_text(body)
        r.update(reader=label,packet=h(body))
        print(r["code"],label,r["target"],r["para"],r["words"])
    save(out/"targets.csv",rows)


if __name__=="__main__":draw(*map(Path,sys.argv[1:]))
