"""Prepare the second reading order without consulting any returns."""
from pathlib import Path
import sys
from study import S


def reverse(src,out):
    out.mkdir()
    rows=[]
    for k,p in enumerate(sorted(src.glob('d[0-9][0-9][0-9]')),1):
        folder=out/p.name
        folder.mkdir()
        (folder/'read.txt').write_bytes((p/'read.txt').read_bytes())
        lines=[]
        for number,line in enumerate(reversed((p/'cards.txt').read_text().splitlines()),1):
            old,s=line.split(' ',1)
            rows.append([p.name,number,old,S.h(s)])
            lines.append(f'{number} {s}')
        (folder/'cards.txt').write_text('\n'.join(lines)+'\n')
    S.dump(out/'key.csv','deck local card sha256',rows)


if __name__=='__main__':
    reverse(*map(Path,sys.argv[1:]))
