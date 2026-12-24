"""Check the earlier two readings and the control in second-copy-orders.md.
python3 -B copy_score.py EMPTY_DIR
"""
from collections import Counter
from pathlib import Path
import csv,sys
import copy_pages
from reader_check import load,save,normalize
from delivery_score import assess

ADD="عدد الراء و الباء"
NUMBER="عدد الوتر في ارض الصاد بعد نقص الدال"
CLOSE="فاكتب بمثل ذلك الكتاب بخطك"
THREE=[ADD,"الراء والباء","اسم الاسف","وهذا اخته"]
FOUR=[NUMBER,"عدد الوتر","في ارض الصاد","بعد نقص الدال","فاكتب",CLOSE,"بخطك عدد كل",
      *["بخطك عدد كل "+x for x in ("شيء","شئ","شيئ","شييء")],"بلغه الي العالمين"]
FIVE=THREE+["في بيان اسم الاسف","من لم يكن هنالك","من يكن هنالك","فلتحفظنهما كعينيك",
            "كعينيك","واستنسخ من الاسف","لم تستنسخ","وبلغه الي الذين هم يحسبون انهم يحسنون"]
X={0:THREE,1:FOUR,2:FIVE,3:["الباب الخامس عشر","الارعي","النهري"],4:THREE,5:FOUR,
   6:["الباب الخامس","اسم المنتقم","بسم الله الانقم الانقم","النهري"],7:FIVE}


def main(d):
    d.mkdir()
    data=load(d,"copy",copy_pages)
    assess(data,X,d)
    notes=[]
    for i in range(8):
        for tag,s,a,b in data[i]:
            main,_,margin=s.partition("MARGIN")
            m=normalize(margin).replace(" ","")
            notes.append(dict(index=i,tag=tag,margin=margin.strip(),
                   sad=int("صاد"in m),ta=int("التا"in m),nahr=int("نهري"in m),pair=int("الراءوالباء"in m)))
    save(d,"margins",notes)
    print("controls",Counter((q["literal"],q["clear"])for q in csv.DictReader((d/"readers.csv").open())))
    for i in (0,1,2,3,4,5,6,7):
        print(i," / ".join("%s %s:%s"%(q["phrase"],q["read"],q["clear"])for q in csv.DictReader((d/"words.csv").open())
               if q['index']==str(i)and int(q["read"])>0))


if __name__=="__main__":main(Path(sys.argv[1]))
