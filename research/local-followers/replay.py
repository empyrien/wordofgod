"""Regenerate both model comparisons. python3 -B replay.py RAW NEW_DIRECTORY
Includes packet identities but does not call either AI reader or use the internet.
"""
import csv,math,shutil,subprocess,sys,tempfile
from pathlib import Path
from itertools import zip_longest
HERE=Path(__file__).resolve().parent

def compare(dst):
    def equal(a,b):
        if a==b:return True
        if '.' not in a or '.' not in b:return False
        try:return math.isclose(float(a),float(b),rel_tol=0,abs_tol=1e-10)
        except ValueError:return False
    found=sorted(dst.rglob('*.csv'))
    assert len(found)==22,len(found)
    for name in found:
        with name.open()as f,(HERE/'data'/name.relative_to(dst)).open()as g:
            for n,(r,s)in enumerate(zip_longest(csv.reader(f),csv.reader(g)),1):
                assert r and s and len(r)==len(s)and all(equal(a,b)for a,b in zip(r,s)),(name,n,r,s)
    print(len(found),'regenerated tables match')

def run(raw,dst):
    raw,dst=raw.resolve(),dst.resolve()
    dst.mkdir(mode=0o700)
    def step(name,*args):
        subprocess.run([sys.executable,'-B',HERE/(name+'.py'),*args],check=True)
    with tempfile.TemporaryDirectory(dir=dst)as td:
        tmp=Path(td)
        for stem in ('windows','rank'):
            subprocess.run(['c++','-std=c++17','-O3',HERE/(stem+'.cpp'),'-o',tmp/stem],check=True)
        for stem in ('scope','maps'):step(stem,raw,tmp,dst)
        for name in ('words','letters'):
            subprocess.run([tmp/'windows',name],cwd=tmp,check=True)
            shutil.copy(tmp/(name+'-counts.csv'),dst)
        step('rebuild',raw,tmp,dst)
        for name in ('primary','second'):
            for mode in ('calibrate','cache'):step('calibration',raw,tmp,name,mode)
            subprocess.run([tmp/'rank',name],cwd=tmp,check=True)
            for stem in ('selection','supply'):step(stem,raw,tmp,name)
            (dst/name).mkdir()
            for filename in (tmp/name).glob('*.csv'):shutil.copy(filename,dst/name)
        step('panels',raw,tmp,dst)
    compare(dst)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
