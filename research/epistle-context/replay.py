"""Replay the documentary comparisons offline. See README.md for the file manifest.
python3 -B replay.py RAW DOCS NEW_OUT
"""
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
UNITS = HERE.parent/'manuscript-units'


def verify(saved,new):
    names = sorted(f.name for f in saved.iterdir() if f.is_file())
    assert names and names==sorted(f.name for f in new.iterdir()),new
    for name in names:
        if (saved/name).read_text(encoding='utf8') != (new/name).read_text(encoding='utf8'):
            raise ValueError('Different output in '+str(new/name))
    print('verified', saved.name, len(names), 'files', flush=True)


def main(raw,docs,out):
    if not __debug__:
        raise SystemExit('Run without -O to retain the checks')
    for r in csv.DictReader((HERE/'sources.tsv').open(),delimiter='\t'):
        path = docs/r['name']
        if sha256(path.read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError('Different source bytes for '+path.name)
    out.mkdir(parents=True)

    def doc(v):
        return docs/('ms39.docx' if v==39 else 'typed%d.docx'%v)

    def run(folder,script,target,extra=(),prefix=None):
        args = [raw] if prefix is None else list(prefix)
        subprocess.run([sys.executable,'-B',folder/(script+'.py'),*args,out/target,*extra],check=True)
        verify(folder/target,out/target)

    for script,target in [('network','network'),('audit','independent'),('routes','route'),
                          ('prayers','prayers'),('oration','oration')]:
        run(HERE,script,target)
    for script,target,vols in [('typed','transcriptions',[23,39,61]),('yearly','yearly',[92]),
                               ('boundary','boundary',[23,39,61,92]),('unit','shahrud',[15,26])]:
        run(HERE,script,target,list(map(doc,vols)))
    run(HERE,'editions','editions',[docs/'additional-tablets-bahaullah.xhtml',docs/'pm.xhtml',
                                    docs/'wolf.xhtml',doc(18),doc(39),doc(92)],[])
    run(UNITS,'units','screen',list(map(doc,[15,19,30,32,41,65])))
    run(UNITS,'crosswalk','copies',[],[raw,out/'screen'])
    run(UNITS,'identify','index-check',list(map(doc,[15,26,31,51])))


if __name__=='__main__':
    main(*[Path(x).resolve() for x in sys.argv[1:]])
