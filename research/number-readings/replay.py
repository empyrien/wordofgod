"""Offline replication. Build a new directory for each run. No network or model calls.

python3 -B replay.py /absolute/path/to/PI_browser/data/collection NEW_DIRECTORY
Pass --reference LOCAL_HTML for the official Arabic edition comparisons.
Optional positional arguments choose stages, e.g. setup reverse.
A later stage uses only the published inputs whose names it cites and the new cache.
"""
from pathlib import Path
from subprocess import run
from time import monotonic
import argparse,gzip,os,sys

HERE=Path(__file__).resolve().parent
start=monotonic()
stages="readers setup reverse opening weighted whole transfer reduced divisions phrases sections paragraphs details editions".split()
engines="train opening sensitivity mass_scan distance whole transfer phrases sections paragraphs".split()


def progress(*args):
    print("REPLAY",round(monotonic()-start),*args,flush=True)


def runall(a):
    if not __debug__ or os.getenv("PYTHONOPTIMIZE"):
        raise ValueError("Assertions must be enabled")
    D=a.dest.resolve()
    src=a.collection.resolve()
    raw=D/"raw"
    if D==HERE or HERE in D.parents:
        raise ValueError("Choose a private directory outside the study")
    D.mkdir(parents=True,exist_ok=True)
    nfiles=0
    def shell(*args):
        progress(*map(str,args))
        run(args,check=True,cwd=HERE)
    def py(name,*args):shell(sys.executable,"-B",name+".py",*args)
    def check(name,out=None):
        nonlocal nfiles
        ref=HERE/name
        p=out or D/name
        todo=sorted(ref.rglob("*")) if ref.is_dir()else [ref]
        good=0
        for f in todo:
            if not f.is_file():continue
            q=p/f.relative_to(ref) if ref.is_dir()else p
            old,new=f.read_bytes(),q.read_bytes()
            if f.suffix==".gz":old,new=gzip.decompress(old),gzip.decompress(new)
            if old!=new:raise ValueError("Mismatch for "+str(f)+" and "+str(q))
            good+=1
        assert good
        progress("MATCH",name,good)
        nfiles+=good

    def readers():
        py("rehearsal_check")
        for name in ("edit","forward"):
            out="aqdas-review"if name=="edit"else "forward-review"
            py("grade",name,D/out)
            check(out)
        for name in ("whole","extra","transfer","reduced","phrase","section"):
            out=name+"-review"
            py("reading_panels",name,D/out)
            check(out)
        py("fragment_grade",D/"fragment-review")
        check("fragment-review")
        for kind in ("adjacent","ranked"):
            name=kind+"-review"
            py("paragraph_grade",kind,D/name)
            check(name)

        for kind in ("clause","library","neighbors"):
            py(kind+"_grade",D/(kind+"-review"))
            check(kind+"-review")

    def setup():
        for name in engines:
            shell(os.environ.get("CXX","c++"),"-std=c++17","-O3","-pthread",name+".cpp","-o",D/name)
        py("test_opening",D)
        py("prepare",src,raw)
        check("prepared.json",raw/"prepared.json")
        py("layout",raw)
        shell(D/"train",raw)

    def packets(kind):
        name=kind+"-cards"
        py(kind+"_cards",raw,D/name,D/(kind+"-private"))
        check(name)

    def reverse():
        py("aqdas_pool",raw,D/"aqdas-forms",D/"edits-private")
        check("aqdas-forms")
        py("reverse")
        py("test_reverse")
        out=D/"reverse-results"
        py("reverse",raw,out)
        py("reverse","ties",raw,out)
        py("reverse_next",raw,out)
        py("copy_order",raw,out)
        check("reverse-results")
        py("capacity",raw,D/"capacity")
        check("capacity")
        py("audit_literal",src,D/"audit")
        py("audit_one")
        py("audit_one",raw,D/"audit")
        check("audit")
        py("distance",raw,D/"distance",D/"distance-input",D/"distance-out")
        check("distance",D/"distance-out")
        for k in ("scales","short","witness"):
            py(k,raw,D/k)
            check(k)

    def opening():
        out=D/"starts"
        out.mkdir()
        shell(D/"opening",raw,out,str(200),str(a.threads))
        py("positions",raw,out,out)
        py("opening_ranks",out)
        py("tails",raw,out)
        check("opening",out)
        py("opening_more",raw,D/"opening-more.csv")
        check("opening-more.csv")
        py("placement",raw,D/"planted")
        shell(D/"sensitivity",raw,D/"planted")
        check("sensitivity",D/"planted")
        packets("forward")

    def weighted():
        out=D/"mass-results"
        py("mass","verify",raw,D/"mass_scan")
        py("mass","prepare",raw,out)
        shell(D/"mass_scan",raw,out,str(a.threads))
        py("mass","follow",raw,out)
        check("mass-results")
        py("continue_mass",raw,D/"more")
        check("more")
        packets("extra")

    def whole():
        out=D/"numbered"
        py("whole","make",raw,out)
        shell(D/"whole",raw,out,str(a.threads))
        py("whole","inspect",raw,out)
        check("whole",out)
        packets("whole")

    def transfer():
        out=D/"transfer-work"
        py("transfer_setup",raw,out)
        shell(D/"transfer",raw,out,str(a.threads))
        py("transfer",raw,out,D/"transferred")
        check("transfer",D/"transferred")
        packets("transfer")

    def shorter(out,over=None):
        for m in ("middle","small"):
            args=[D/"whole",raw,out/m,str(a.threads),out/m/"steps.tsv"]
            if over:args.append(over/(m+".tsv"))
            shell(*args)

    def reduced():
        out=D/"reduced-work"
        py("reduced","setup",raw,out)
        shorter(out)
        py("reduced","results",raw,out,D/"reduced")
        check("reduced")
        packets("reduced")

    def divisions():
        out=D/"division-work"
        py("hamza","prepare",raw,out,D/"divisions")
        shell(D/"transfer",raw,out/"long",str(a.threads),out/"full.tsv")
        shorter(out/"short",out)
        py("hamza","assess",raw,out,D/"divisions")
        check("divisions")

    def phrases():
        out=D/"phrase-work"
        py("phrases","setup",raw,out)
        shell(D/"phrases",raw,out)
        py("phrases","results",raw,out,D/"phrase-out")
        check("phrases",D/"phrase-out")
        packets("phrase")

    def sections():
        scratch=D/"section-work"
        out=D/"section-out"
        py("sections","prepare",raw,out,scratch)
        shell(D/"sections",raw,scratch)
        py("sections","results",raw,out,scratch)
        check("sections",out)
        packets("section")
        py("sweep","assign",raw,D/"inspection.txt")
        py("sweep","show",raw,D/"sweep.csv")
        check("sweep.csv")
        packets("fragment")

    def paragraphs():
        py("origins",raw,D/"origins")
        check("origins")
        out=D/"paragraph-results"
        scratch=D/"paragraph-work"
        py("paragraphs","prepare",raw,out,scratch)
        shell(D/"paragraphs",raw,scratch)
        py("paragraphs","results",raw,out,scratch)
        check("paragraphs",out)
        py("space",raw,D/"space")
        check("space")
        py("six","scores",raw,D/"six")
        check("six")
        for k in ("long","more"):
            py("long_readings","assign",k,raw,D/(k+".txt"))
            py("long_readings","reveal",k,raw,D/(k+"-reads.csv"))
            check(k+"-reads.csv")
        for k in ("adjacent","ranked"):
            py("paragraph_cards",k,raw,D/(k+"-cards"),D/(k+"-private"))
            check(k+"-cards")

    def details():
        packets("clause")
        out=D/"provenance"
        py("provenance",raw,out)
        check("provenance")
        html=a.reference.resolve().parent if a.reference else None
        have=html is not None and (html/"bh00031.html").exists()
        py("endings",raw,html if have else "-",D/"endings")
        if have:check("endings")
        else:
            # Verify the inventory rows even when the live website is unavailable.
            import csv
            for f in (HERE/"endings").glob("*.csv"):
                with f.open(encoding="utf8")as source,(D/"endings"/f.name).open(encoding="utf8") as actual:
                    expected=[r for r in csv.DictReader(source) if
                           r.get("group")!="reference" and r.get("paragraph")!="765819249"]
                    assert list(csv.DictReader(actual))==expected,f.name
            progress("MATCH endings inventory rows only")
        if html is not None and (html/"bh02222.html").exists():
            py("provenance",raw,html,D/"other-witness")
            check("other-witness")
        else:
            progress("SKIP other-witness, additional Library text absent")

    def editions():
        html=a.reference.resolve()
        py("editions",raw,html,D/"editions",D/"edit-readings.txt")
        check("editions")
        py("edition_reads",raw,html,D/"editions",D/"edition-reads.csv")
        check("edition-reads.csv")
        py("fragment_checks",raw,html,D/"fragments")
        check("fragments")
        if all((html.parent/(k+".html")).is_file()for k in ("bh00031","bh00431","bh00746")):
            py("six","witness",raw,html.parent,D/"nearby")
            check("nearby")
        else:
            progress("SKIP nearby, additional reference texts are absent")

        volume=html.parent/"additional-tablets-bahaullah.xhtml"
        if volume.is_file():
            py("library",raw,volume,D/"library",D/"library-private")
            check("library")
            py("neighbors",volume,D/"neighbors",D/"neighbors-private")
            check("neighbors")
        else:
            progress("SKIP library, XHTML volume is absent")

    funcs={fn.__name__:fn for fn in (readers,setup,reverse,opening,weighted,whole,transfer,reduced,divisions,phrases,sections,paragraphs,details,editions)}
    assert list(funcs)==stages
    queue=a.stage or stages
    if "editions"in queue and not a.reference:
        if a.stage:raise ValueError("editions needs --reference LOCAL_HTML")
        progress("SKIP editions, use --reference to include the reference edition checks")
        queue=queue[:-1]
    for name in queue:
        progress("BEGIN",name)
        funcs[name]()
        progress("END",name)
    progress("PASS",nfiles,"reference files",*queue)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection",type=Path)
    parser.add_argument("dest",type=Path)
    parser.add_argument("stage",nargs="*",help=", ".join(stages))
    parser.add_argument("--threads",type=int,default=4)
    parser.add_argument("--reference",type=Path)
    args=parser.parse_args()
    if any(name not in stages for name in args.stage)or args.threads<1:parser.error("invalid stage or thread count")
    runall(args)
