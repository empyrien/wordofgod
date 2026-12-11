"""Check the two position predictions and inspect all seven-stage runs with prefixes."""
from collections import Counter
from pathlib import Path
import argparse
import json
import sys
sys.dont_write_bytecode=True
from lists import STAGES, KEYS, SNAPSHOT, records, paragraphs, normalize


def variants(words):
    table={}
    for word in words:
        forms = [word]
        if word in STAGES[:2]:
            forms.extend([word[:-1]+"ة",word[:-1]+"ت"])
        for w in forms:
            for conjunction in ("","و"):
                for prefix in ("","ب"):
                    for article in ("","ال"):
                        table[conjunction+prefix+article+w]=word
    return table


def task(folder):
    reflex = STAGES[:4]+["امضاء"]
    keys={"29":STAGES, "64":KEYS["stages64"],"weekday5":reflex}
    forms=variants(STAGES+["امضاء"])
    checks={}
    runs=[]
    for pin,m,b in records(folder,"BH"):
        for para, line in enumerate(paragraphs(b),1):
            w=normalize(line).split()
            if pin=="BH00634" and para in (2,11):
                i=20 if para==2 else 33
                actual=w[i-1:i+12]
                checks[para]=dict(at=i, tokens=actual, first=w[i-1] in
                     {p+s for p in ("","و","ب","بال","ال") for s in ("مشية","مشيه","مشيت")},
                     conjunctions=actual[1::2]==["و"]*6,third=actual[4] in ("قدر","القدر"),
                     sequence=[forms.get(x) for x in actual[::2]]==KEYS["stages64"])
            tokens=[(i,forms[x]) for i,x in enumerate(w,1) if x in forms]
            for label,key in keys.items():
                items=tokens if label=="weekday5" else [t for t in tokens if t[1]!="امضاء"]
                vals=[s for i,s in items]
                for j in range(len(vals)-len(key)+1):
                    sequence=vals[j:j+len(key)]
                    if sequence==key or sequence==key[::-1]:
                        runs.append(dict(pin=pin,paragraph=para,order=label,
                                         positions=[i for i,s in items[j:j+len(key)]],reverse=sequence!=key))
    return dict(commit=SNAPSHOT["commit"], checks=checks,keys=keys,
                totals=Counter(t["order"] for t in runs),
                runs=sorted(runs,key=lambda t:(t["pin"],t["paragraph"],t["positions"])))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(task(a.collection),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
