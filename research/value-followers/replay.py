"""Rebuild both direction tests locally. See README before running.
python3 -B replay.py RAW NEW_DIRECTORY
"""
import sys,subprocess,tempfile
from pathlib import Path
from itertools import zip_longest
import math,csv

HERE=Path(__file__).resolve().parent

def compare(folder):
    def ok(a,b):
        if a==b:return True
        try:return math.isclose(float(a),float(b),rel_tol=0,abs_tol=1e-10)
        except (ValueError,TypeError):return False
    tables=sorted(folder.rglob('*.csv'))
    assert len(tables)==22,len(tables)
    for p in tables:
        q=HERE/'data'/p.relative_to(folder)
        with p.open()as test,q.open()as ref:
            for i,(actual,expected)in enumerate(zip_longest(csv.reader(test),csv.reader(ref)),1):
                assert actual and expected and len(actual)==len(expected)and all(
                    ok(x,y) for x,y in zip(actual,expected)),(p,i,actual,expected)
    print(len(tables),'tables checked')

def run(raw,dst):
    raw=raw.resolve()
    assert (raw/'forms-index.tsv').is_file()
    dst=dst.resolve()
    dst.mkdir(mode=0o700)
    out=dst/'tables'
    out.mkdir()
    def step(name,*args):
        subprocess.run([sys.executable,'-B',HERE/(name+'.py'),*args],check=True)
    with tempfile.TemporaryDirectory(dir=dst)as td:
        tmp=Path(td)
        step('coverage',raw,out,tmp)
        step('long',raw,tmp,out)
        step('long_score',HERE/'data',out)
        step('assign',raw,tmp,out)
        for name in ('links','evaluate'):
            subprocess.run(['c++','-O3','-std=c++17',HERE/(name+'.cpp'),'-o',tmp/name],check=True)
        subprocess.run([tmp/'links','1000'],cwd=tmp,check=True)
        step('fixed',out,tmp)
        subprocess.run([tmp/'links','1000'],cwd=tmp/'fixed',check=True)
        step('pair_ids',tmp)
        for folder,opt in ((out,[]),(out/'replica',['--claude'])):
            folder.mkdir(exist_ok=True)
            step('calibrate',raw,tmp,folder,'--score',*opt)
            for tag in ('.','fixed'):
                subprocess.run([tmp/'evaluate',tag],cwd=tmp,check=True)
            step('transfer',tmp,folder)
            for name in ('specific','sensitivity','audit'):
                step(name,raw,tmp,folder,*opt)
        step('audit','--cross',out)
        step('check',out)
        compare(out)

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
