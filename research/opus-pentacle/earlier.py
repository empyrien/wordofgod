"""Apply earlier-list-plan.md with the same word coordinates as will_forecast.
Publish only first words, differences and addresses.
"""
from pathlib import Path
import sys
import csv
from will_forecast import epithet, inclusion

PAIR=["من","ذلك"]
MAIN="الرضي الحبيب الشرف السلط الملك العلي".split()
BASE="القول المسائل الشرف السلطان الملك العلاء".split()
INK=MAIN[:1]+["الحبب"]+MAIN[2:]
EXTRA="الكرم الحشم السذج الطرز الكون البدع".split()


def cluster(t,n,w,term):
    a=t.words
    pos=t.locations
    j=pos.index((n,w))
    assert a[j]==term and a[j-2:j]==PAIR
    hits=[k for k,x in enumerate(a) if x=="من" and a[k:k+2]==PAIR and pos[k][0]==pos[k+1][0]]
    valid=lambda x: x+2<len(a) and pos[x+2][0]==pos[x][0]
    i=hits.index(j-2)
    lo=hi=i
    while lo and 3<=hits[lo]-hits[lo-1]<=45 and valid(hits[lo-1]):
        lo-=1
    while hi+1<len(hits) and 3<=hits[hi+1]-hits[hi]<=45 and valid(hits[hi+1]):
        hi+=1
    out={}
    for num,k in enumerate(hits[lo:hi+1],lo):
        out[num-i]=dict(number=num-lo+1,at="{}.{}".format(*pos[k+2]),subject=a[k+2],
                        step=hits[num+1]-k if num<hi else "",
                        )
    fixed={(step,i):a[j+step*i] if j+step*i<len(a) else ""
           for step in (7,8) for i in range(1,7)}
    e=hits[hi]+3
    return out,fixed,[pos[u+1]for u in range(e,min(e+399,len(a)-1))
                 if a[u:u+2]==["ذلك","القلم"] and pos[u][0]==pos[u+1][0]]


def obtain(src):
    d=next(v for pin,fam,v in inclusion.readings(src) if pin=="BB00005")
    parts=list(epithet.primary("BB00005","BB00005",d))
    def series(n):
        target=next(t for t in parts if n in t.locations)
        return cluster(target,*n,"القدر")
    return series((489,20)),series((1216,6))


def table(src,path):
    (a,fixed,later),(b,unused,orig)=obtain(src)
    assert [b[i]["subject"] for i in range(1,13)]==MAIN+EXTRA
    rows=[]
    for i in sorted(a.keys()|b.keys()):
        one,two=a.get(i,{}),b.get(i,{})
        pred=two.get("subject","")
        seen=one.get("subject","")
        ans=seen if seen else "-"
        six=1<=i<=6
        row=dict(offset=i,early=one.get("number",""),late=two.get("number",""),first_at=one.get("at",""),
                 second_at=two.get("at",""),actual=seen,expected=pred,
                 early_distance=one.get("step",""),late_distance=two.get("step",""),
                 matches=int(pred==ans) if pred else "",
                 competitor=BASE[i-1] if six else "",competitor_hit=int(ans==BASE[i-1]) if six else "",
                 print_hit=int(ans==INK[i-1]) if six else "",
                 diverges=int(bool(seen) and seen!="الكرم") if i==7 else "")
        for num in (7,8):
            key="plus"+str(num)
            # The arithmetic is defined even when the pair does not occur.
            row[key]=fixed[num,i] if six else ""
            row[key+"_hit"]=int(pred==fixed[num,i]) if six else ""
        rows.append(row)
    with path.open("x",encoding="utf8",newline="") as f:
        q=csv.DictWriter(f,rows[0].keys(),lineterminator="\n")
        q.writeheader()
        q.writerows(rows)
    print("lengths",len(a),len(b),"pen demonstratives",later,orig)
    for k in ("matches","competitor_hit","print_hit","plus7_hit","plus8_hit"):
        print(k,sum(r[k] for r in rows if 1<=r["offset"]<=6))
    print("Next",[(r["actual"],r["expected"])for r in rows if 1<=r["offset"]<=12])
    print("Additional",sum(r["matches"] for r in rows if r["matches"]!="" and r["offset"]>6))


def test():
    def example(n):
        words=("من ذلك القدر "+"ن "*n+"من ذلك الوحي").split()
        return cluster(epithet.Data("",words,[(9,k+1)for k in range(len(words))]),9,3,"القدر")
    assert len(example(42)[0])==2 and len(example(43)[0])==1


if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        table(Path(sys.argv[1]),Path(sys.argv[2]))
