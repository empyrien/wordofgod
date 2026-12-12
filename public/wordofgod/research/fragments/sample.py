"""Inventory split and conservative language screen for the forward-only fragment study."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from hashlib import sha256
from collections import Counter
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"partial-inventory"))
from inventory import records,normalize,paragraphs,SNAPSHOT,link

EXCLUDED=set((HERE.parent/"imagery/prior.txt").read_text().split())|set("BB00076 BB00049 BB00121 BB00018 BB00059 BH04155 BH00224 BH11130 BH00019 BH00264 BH00611".split())
AR=set("في من الذي الذين علي لا ان يا الي لم لن قد لو انتم الذي كان هو كما ما انك الا تلك جعل".split())
FA=set("از را به در اين انكه است كه شده بود تا گفت فرمود شده باشد شد شود نموده بر مي اگر چه بود چون نيست او هر براي نمود نظر".split())
def lang(words):
    a=sum(w in AR for w in words)
    p=sum(w in FA for w in words)
    if a>=.075*len(words) and p<.03*len(words):return "ar"
    if p>=.075*len(words) and a<.05*len(words):return "fa"
    return "-"
def split(pin):
    return int(sha256(("carry-five/"+pin).encode()).hexdigest(),16)%3
def cases(folder):
    for k,m,b in records(folder):
        if split(k)==0 or k in EXCLUDED:continue
        ps=paragraphs(b)
        words=normalize(' '.join(ps)).split()
        if len(words)>=570:
            code=lang(words[:570])
            if code!='-':yield k,split(k),code,words[:570]
if __name__=="__main__":
    print(Counter((i,code,k[:2]) for k,i,code,w in cases(Path(sys.argv[1]))))
