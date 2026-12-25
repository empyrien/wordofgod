"""Separate the three versions of each anonymous petition before review."""
import re
import csv
from pathlib import Path
from hashlib import sha256
import sys

def decks(src,out):
    texts={letter:{} for letter in 'ABC'}
    rows=[]
    for block in src.read_text().split('## ')[1:]:
        number=block.split()[0]
        for letter,words in re.findall(r'\*\*([ABC])\*\*\n\n(1\. [^\n]+\n2\. [^\n]+\n3\. [^\n]+)',block):
            sign=sha256(('petition/'+words).encode()).hexdigest()
            key=str(10000+int(sign,16)%90000)
            texts[letter][key]=words
            rows.append([number,letter,key,sign])
    assert len(rows)==24==len(set(t[2] for t in rows))
    assert len({(t[0],t[1]) for t in rows})==24
    out.mkdir()
    with (out/'ids.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['case','letter','card','sha256'])
        w.writerows(rows)
    for letter,items in texts.items():
        d=out/letter.lower()
        d.mkdir()
        (d/'read.txt').write_bytes(Path(__file__).with_name('reading.txt').read_bytes())
        (d/'cards.txt').write_text(''.join(k+'\n'+items[k]+'\n\n' for k in sorted(items)))

if __name__=='__main__':
    decks(Path(sys.argv[1]),Path(sys.argv[2]))
