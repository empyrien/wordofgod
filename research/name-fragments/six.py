"""After the exact 19-letter check, allow an article on each of the six names."""
from pathlib import Path
from collections import Counter
import sys
sys.dont_write_bytecode=True
from model import records,normalize,paragraphs,encode,HERE,abjad
from transfer import NAMES19


def screen(folder):
    names=NAMES19.split()
    nameset=set(names)
    result=[]
    for pin,_,raw in records(folder):
        for n,p in enumerate(paragraphs(raw),1):
            window=[]
            for i,word in enumerate(normalize(p).split(),1):
                bare=word.removeprefix("ال")
                if bare not in nameset:
                    window=[]
                    continue
                window=(window+[(word,bare)])[-6:]
                if len(window)==6 and set(v for w,v in window)==nameset:
                    result.append(dict(pin=pin,paragraph=n,word=i-5,words=" ".join(w for w,v in window),
                        same_order=[v for w,v in window]==names,articles=sum(w!=v for w,v in window)))
    return dict(matches=sorted(result,key=lambda x:(x["pin"],x["paragraph"],x["word"])),
                values={x:abjad(x) for x in names})


if __name__=="__main__":
    report=encode(screen(Path(sys.argv[1])))
    dest=HERE/"six.json"
    if sys.argv[2:]==["--create"]:
        with dest.open("xb") as f:f.write(report)
    else:
        assert dest.read_bytes()==report
    print(report.decode())
