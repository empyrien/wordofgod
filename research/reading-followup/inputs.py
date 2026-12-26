"""Verify public manuscript inputs. Opt-in flags fetch missing files and convert legacy .doc.
python3 -B inputs.py NEWER DOCS FURTHER [--fetch] [--convert]
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import urllib.request

HERE=Path(__file__).resolve().parent
REV='3d000ce1471d5a85b8904fcece5e9aa2d7994618'


def check(p,url,digest,fetch):
    if p.name in ('','.','..') or not url.startswith('https://'):
        raise ValueError('Unexpected file reference')
    if p.exists():
        data=p.read_bytes()
    elif fetch:
        with urllib.request.urlopen(url,timeout=160) as r:
            data=r.read()
    else:
        raise FileNotFoundError(f'{p} missing. Supply it locally or use --fetch.')
    if hashlib.sha256(data).hexdigest()!=digest:
        raise ValueError(f'Unexpected bytes in {p.name}. Check the edition or URL.')
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(data)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('newer',type=Path)
    parser.add_argument('docs',type=Path)
    parser.add_argument('further',type=Path)
    parser.add_argument('--fetch',action='store_true')
    parser.add_argument('--convert',action='store_true')
    args=parser.parse_args()
    root=HERE.parent
    hashes=json.loads((root/'long-additions/current/hashes.json').read_text())
    for name,digest in hashes.items():
        assert name==Path(name).name and name.endswith('.tar')
        check(args.newer/name,f'https://raw.githubusercontent.com/portlandiator/PI_browser/{REV}/data/collection/{name}',
              digest,args.fetch)
    seen=set()
    legacy=0
    for manifest,target in [('epistle-context/sources.tsv',args.docs),
                            ('manuscript-extension/sources.tsv',args.docs),
                            ('return-of-titles/catalogue25f.tsv',args.further)]:
        for item in csv.DictReader((root/manifest).open(encoding='utf8'),delimiter='\t'):
            name=item['name']
            if name in ('pm.xhtml','wolf.xhtml'):continue
            if name!=Path(name).name:raise ValueError(name)
            path=target/name
            check(path,item['url'],item['sha256'],args.fetch)
            if path in seen:continue
            seen.add(path)
            if path.suffix=='.doc':
                legacy+=1
                dst=path.with_suffix('.docx')
                if not dst.is_file():
                    if not args.convert or not shutil.which('textutil'):
                        raise FileNotFoundError(f'Please convert {name} to {dst.name} preserving paragraph breaks. On macOS, pass --convert.')
                    subprocess.run(['textutil','-convert','docx','-output',dst.resolve(),path.resolve()],check=True)
    print(len(hashes),'archive hashes and',len(seen),'source hashes matched.',legacy,'conversions present.')
    print('Conversion content is checked indirectly via normalized letters in replay.py.')


if __name__=='__main__':
    if not __debug__:raise ValueError('Run without -O')
    main()
