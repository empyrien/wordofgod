"""Make local lookup texts from the public comparison sources. Python 3.9+.
The files and the verse concordance stay local. See references.md.
"""
from collections import defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

QURAN="d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
BIBLE="89338970a0d4a7528252d7a885c2ca2800894c089477ba308aac2a4905dfc3ec"
HADITH="7cd0df733916b9a32e4d6785d4d3f8f443905d988eaf1e4b2a5012902032fdd9"
POEMS="02faa21b0c0ec1a3ccc7932555eceba007514dca0f927712b6a775760fce910b"
PRAYERS=Path(__file__).resolve().parents[2]/"order-clues"/"prayer-sources.json"


def digest(b):
    return sha256(b).hexdigest()


def load(f,h):
    b=f.read_bytes()
    if digest(b)!=h:
        raise ValueError("different checksum in "+f.name)
    return b.decode("utf-8-sig")


def scripture(f):
    data=json.loads(load(f,QURAN))
    rows=[("%d.%d"%(x["id"],v["id"]),v["text"])for x in data for v in x["verses"]]
    assert (len(data),len(rows))==(114,6236)
    return rows


def bible(f):
    # A re-packed ZIP must reproduce the *same* numbered verse text, in order.
    books,chapters,rows=set(),set(),[]
    with ZipFile(f) as z:
        for key in sorted(z.namelist()):
            if not key.endswith(".usfm"):
                continue
            book=chapter=None
            for line in z.read(key).decode("utf-8-sig").splitlines():
                if line.startswith("\\id "):
                    book=line.split()[1]
                    books.add(book)
                elif line.startswith("\\c "):
                    chapter=line.split()[1]
                    chapters.add((book,chapter))
                elif line.startswith("\\v "):
                    _,v,s=line.split(maxsplit=2)
                    assert book and chapter and "\\" not in s
                    rows.append((book+"."+chapter+"."+v,s))
                elif line.strip():
                    assert line.startswith("\\")
    if digest(f.read_bytes())!=BIBLE:
        print("Check the archive version. Numbered verse digest still required.",file=sys.stderr)
    assert (len(books),len(chapters),len(rows))==(66,1189,31104)
    return rows


def lines(text):
    assert text.count("#META#Header#End#")==1
    rg=re.compile(r"PageV\d+P\d+[A-Za-z]?")
    for n,line in enumerate(text.split("#META#Header#End#")[1].splitlines(),1):
        if line.startswith("###"):
            continue
        body=rg.sub(" ",line).replace("~~"," ").lstrip("# ").strip()
        if body:
            yield str(n),body


def corpus(root):
    # Retain the order of the named files within each poet. No English glosses.
    folder=root/"txt"
    paths=sorted(folder.rglob("*.txt"))
    h=sha256()
    rows=defaultdict(list)
    for f in paths:
        rel=f.relative_to(root).as_posix()
        raw=f.read_bytes()
        h.update((rel+" "+digest(raw)+"\n").encode())
        author=rel.split("/")[1]
        assert re.fullmatch("[a-z]+",author)
        book=raw.decode("utf-8-sig").splitlines()
        assert len(book)>2 and not book[1].strip()
        rows[author].extend((f"{rel}-{n}",t.strip())for n,t in enumerate(book[2:],3) if t.strip())
    assert len(paths)==13828 and h.hexdigest()==POEMS
    yield from sorted(rows.items())


def make(q,b,k,g,p,out):
    out.mkdir()
    dest=out/"editions"
    dest.mkdir()
    saved=[]
    def store(name,rows,require=None):
        body=[]
        for n,(loc,text) in enumerate(rows,1):
            assert text and "\n" not in text
            body.append(text+"\n")
            writer.writerow([name,n,loc])
        raw="".join(body).encode()
        if require and digest(raw)!=require:
            raise ValueError("verse text differs "+name)
        (dest/(name+".txt")).write_bytes(raw)
        saved.append([name+".txt",digest(raw),len(body)])
    with (out/"positions.csv").open("x",encoding="utf8",newline="") as file:
        writer=csv.writer(file,lineterminator="\n")
        writer.writerow(["name","line","location"])
        store("Quran",scripture(q),"05905855a83f5d9bd0f88945f04467774a2c9f4fcd10dd3e3bb56299ef4bfda5")
        store("VanDyck",bible(b),"24bb8081e81e28f72293196e2b7d476328cd80c1f69243806ed007a624ca449b")
        store("Kafi",lines(load(k,HADITH)))
        for name,entry in sorted(json.loads(PRAYERS.read_text()).items()):
            store(name,lines(load(p/entry["url"].split("/")[-1],entry["sha256"])))
        for author,poems in corpus(g):
            store(author,poems)
    with (out/"manifest.csv").open("x",encoding="utf8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(["name","sha256","lines"])
        writer.writerows(saved)
    print(len(saved),"files",sum(s[-1]for s in saved),"lines")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    make(*(Path(a)for a in sys.argv[1:]))
