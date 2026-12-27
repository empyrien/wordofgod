"""Run the submitted test unmodified in an empty folder. No dropped outputs.
python3 -B shape_run.py .work/collection OUT EMPTY_PRIVATE
"""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json,ast,os,sys,tarfile
from hashlib import sha256
import bab_seams as b
from unspaced import write


def sources(folder):
    pins={'BH00002','BH00005'}
    for p in sorted(folder.glob('original-*.tar')):
        with tarfile.open(p)as f:
            for head in f:
                h=Path(head.name).stem
                if h in pins and head.name.endswith('.txt'):
                    a=f.extractfile(head).read()
                    yield h,a
                    pins.remove(h)
    assert not pins


def positions(d,chosen):
    out=[];j=0
    for n,c in enumerate(d,1):
        a=b.select([c])
        if not a or n-j==1 and j:continue
        z=a[0]
        i=next(i for i in range(len(c))if c[i:i+len(z)]==z)
        s=''.join(z)
        assert s[0]==s[-1] and s[0]in b.DARK and len(s)%2 and s[len(s)//2]=='ا'
        j=n
        out.append(dict(unit=n,first=i+1,words=len(z),letters=len(s),end=s[0],digest=sha256(' '.join(z).encode()).hexdigest()))
    assert [d[r['unit']-1][r['first']-1:r['first']-1+r['words']]for r in out]==chosen
    return out


def main(folder,out,priv):
    priv.mkdir(parents=True,exist_ok=True)
    assert not any(priv.iterdir()),"use a fresh scratch folder"
    src=dict(sources(folder))
    target,ref=[b.cola(src[k].decode('utf-8-sig'))for k in ('BH00002','BH00005')]
    log=StringIO()
    cwd=Path.cwd()
    try:
        os.chdir(priv)
        with redirect_stdout(log):
            decision=b.run(target,ref)
    finally:
        os.chdir(cwd)
    pool=dict(target=b.select(target),light=b.select(target,b.LIGHT),
              unlike=b.select(target,like=False),centre=b.select(target,alif=False))
    z=pool['target']
    r=positions(target,z)
    if r:write(out/'shape-positions.csv',r)
    for key,phrases in pool.items():
        (priv/(key+'.txt')).write_text('\n'.join(' '.join(p)for p in phrases)+'\n')
    amounts={k:[len(v),sum(map(len,v))]for k,v in pool.items()}
    save=dict(sha256={h:sha256(t).hexdigest()for h,t in src.items()},units=[len(target),len(ref)],
            words=[sum(map(len,t))for t in(target,ref)],pieces_and_words=amounts,
            p=ast.literal_eval(log.getvalue())if log.getvalue().strip()else {},decision=decision)
    (out/'shape-results.json').write_text(json.dumps(save,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    print(save)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
