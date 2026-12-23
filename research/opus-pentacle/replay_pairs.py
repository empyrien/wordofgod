"""Replay the paired invocation study without contacting a reader or accessing a network.

No inputs: verify the results that require only the included readings.
COLLECTION PLATES NEW_DIR: also replay source-dependent stages, comparing files byte for byte.
The full replay requires Python 3.9+, Pillow, NumPy and pypdfium2. See paired-invocations.md.
Pass ORIGINALS as a fourth argument if PLATES contains the photographs and you
also want to reconstruct the anonymized transcription packets.
"""
from pathlib import Path
import subprocess,sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent


def compare(a,b):
    if not b.exists():
        raise FileNotFoundError(b)
    files=lambda x:{p.relative_to(x)for p in x.rglob("*") if p.is_file()}
    if a.is_dir():
        assert files(a)==files(b),(a,b,files(a)^files(b))
        return sum(compare(a/p,b/p) for p in sorted(files(a)))
    assert a.read_bytes()==b.read_bytes(),(a,b)
    return 1


def execute(script,*args):
    reply=subprocess.run([sys.executable,"-B",script+".py",*map(str,args)],cwd=HERE,
                         stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if reply.returncode:
        print(reply.stdout.decode()[-2000:],file=sys.stderr)
        reply.check_returncode()


def run(out,source=None,base=None,originals=False):
    assert __debug__
    passed=[]
    def check(path):
        count=compare(HERE/path,out/path)
        print(path,count,flush=True)
        passed.append(count)
    def repeat(name,path,*args):
        execute(name,*args,out/path)
        check(path)

    execute("positional")
    repeat("ink_manuscript","ink-check")
    repeat("ink_alignment","ink-alignment")
    repeat("letter_copies","letter-copies")
    repeat("same_leaf","movement")
    repeat("ayn_score","letter-calls","readers")
    if source:
        ocean=base/"panjOOL.pdf"
        repeat("pen_index","pen-index",source)
        repeat("pen_return","pen-reveal",source,out/"pen-index")
        for program,record in [("pen_review","pen-check"),("early_compare","early-check"),
                               ("stem_crossing","stems"),("assimilation","assimilation")]:
            execute(program,source,out/record,ocean)
            check(record)
        repeat("will_forecast","will-guards.csv",source)
        repeat("will_return","will-results",source)
        repeat("after_will","after-will.csv",source)
        repeat("four_stems","other-stanzas",source)
        repeat("ayn_score","letter-pixels","pictures",base)
        repeat("panj_parallel","parallel-pages",source,base)
        repeat("position_checks","position-checks",source,ocean)
        execute("position_lists",source,out/"opportunities")
        for f in ["runs.csv","records.csv","sha256.txt"]:
            count=compare(HERE/"position-runs"/f,out/"opportunities"/f)
            print("position-runs/"+f,count,flush=True)
            passed.append(count)
        repeat("position_transfer","position-trials",out/"opportunities")
        repeat("double_use","double-use",source,out/"opportunities")
    if originals:
        for study,sheet in [("pen","pen"),("early","early"),("ink","ink"),("four","four"),
                            ("echo","echo"),("ayn","ayn")]:
            filename=sheet+"-readings/sheet.json"
            execute(study+("_images" if study=="four" else "_pages"),base,out/(study+"-cards"),out/filename)
            check(filename)
    print("Identical files",sum(passed),"in",len(passed),"comparisons",flush=True)


if __name__=="__main__":
    if len(sys.argv)==1:
        with TemporaryDirectory()as dest:
            run(Path(dest))
    else:
        assert len(sys.argv)in (4,5)
        args=[Path(x).resolve()for x in sys.argv[1:4]]
        assert len(sys.argv)==4 or sys.argv[4]=="ORIGINALS"
        args[2].mkdir()
        run(args[2],args[0],args[1],len(sys.argv)==5)
