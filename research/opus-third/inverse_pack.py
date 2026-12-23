#!/usr/bin/env python3
"""Pack or verify exact rows without changing the forecast protocol."""
import gzip
from pathlib import Path
import sys
from order_check import digest,load


def main(source, target, stage):
    src=Path(source)
    dst=Path(target)
    assert src.is_dir() and src!=dst
    dst.mkdir(exist_ok=True,parents=True)
    for name,sel in [('forecast','seal.json'),('answers','score.json')]:
        if name=='answers' and stage=='seal':
            break
        meta=load(src/sel)
        raw=(src/(name+'.jsonl')).read_bytes()
        assert digest(raw)==meta['sha256']
        packed=dst/(name+'.jsonl.gz')
        if not packed.exists() and stage!='verify':
            with packed.open('xb') as f:
                with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z:
                    z.write(raw)
            with (dst/sel).open('xb') as f:
                f.write((src/sel).read_bytes())
        assert gzip.decompress(packed.read_bytes())==raw
        assert (dst/sel).read_bytes()==(src/sel).read_bytes()
        print(name,meta['sha256'])


if __name__=='__main__':
    assert sys.argv[-1] in ('seal','record','verify')
    main(*sys.argv[1:])
