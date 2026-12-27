"""Screen the complete paragraph inventory for material instructions.
python3 -B cells.py RAW OUT PRIVATE
"""
import sys, re, csv
from pathlib import Path
from functools import lru_cache
from collections import Counter,defaultdict
from unspaced import clean, write

def fold(t):
    return clean(t) or ''.join(str(int(c)) for c in t if c.isdecimal())


form=lru_cache(240000)(fold)
def anyof(w,items):return any(s in w for s in items)
def house(w):return bool(re.fullmatch(r'[وفبلك]*(?:ال)?(?:بيت[ا]?|خانه)',w))
def stem(w,t):return w.endswith(t) and w[:-len(t)] in ('','و','ف','ب','ل','ك','وب','فب','ول','فل','لك')
def quant(w):return stem(w,'كل') or stem(w,'هر')


def nineteen(words,i):
    w=words[i]
    if stem(w,'نوزده') or w=='19':return i+1
    if i+1>=len(words):return
    n=words[i+1]
    if (stem(w,'تسع') or stem(w,'تسعة') or stem(w,'تسعه')) and n in ('عشر','عشرة','عشره','عشرا'):return i+2
    if stem(w,'عدد') and n=='الواحد':return i+2


def matches(words):
    found=set()
    def record(tag,i,j):
        found.add((tag,i,j))
    full=''.join(words)
    if anyof(full,('تسع','نوزده','عددالواحد','19')):
        for i,w in enumerate(words):
            stop=nineteen(words,i)
            if stop:
                j=stop+int(stop<len(words) and house(words[stop]))
                if j+1<len(words) and words[j] in ('في','در') and (end:=nineteen(words,j+1)):
                    record('square',i,end-1)
        markers=[i for i,w in enumerate(words) for _ in w]
        for z in re.finditer('بيتافيتسعةعشربيت',full):
            record('unspaced',markers[z.start()],markers[z.end()-1])
    if anyof(full,('بيت','خانه','عددكلشي','احسنخط','هيكل','داير','مربع','جدول')):
        ink=[i for i,w in enumerate(words) if anyof(w,('كتب','نوشت','نويس'))]
        houses=[i for i,w in enumerate(words) if house(w)]
        for idx,j in enumerate(houses):
            if not j or not quant(words[j-1]):continue
            if anyof(words[j],('بيت',)) and idx and 'بيت' in words[houses[idx-1]]:
                left=houses[idx-1]
                if j-left<=8 and j>=2 and words[j-2] in ('في','در'):
                    record('two_houses',left,j)
            if any(j-1-5<=z<=j+5 for z in ink):record('write_each',j-1,j)
        for i,w in enumerate(words[:-1]):
            if w.endswith('احسن') and words[i+1]=='خط':record('finest_script',i,i+1)
            if w.endswith('عدد') and words[i+1]=='كل' and i+2<len(words) and words[i+2] in ('شيء','شي','شيي'):
                if any(i-8<=z<=i+10 for z in ink):record('write_all',i,i+2)
        for i,w in enumerate(words):
            if anyof(w,('هيكل','داير','مربع','جدول')):
                near=words[max(0,i-12):i+13]
                if any('سطر' in t for t in near) and any(anyof(t,('تسع','خمس','واحد','نوزده','پنج','يك')) or t in ('نه','يك','5','9','19') for t in near):
                    record('layout',i,i)
    return sorted(found,key=lambda r:(r[1],r[0]))


def tests():
    for passage,req in [('تسعة عشر بيتا في تسعة عشر بيت وليكتبن في كل بيت الله اكبر على احسن خط',
                         {'square','unspaced','write_each','two_houses','finest_script'}),
                        ('نوزده در نوزده بنویس در هر خانه',{'square','write_each'}),
                        ('سطر پنج جدول',{'layout'}),('۱۹ فی ۱۹',{'square'}),
                        ('وليكتبن عدد كلّ شيء',{'write_all'}),('وبلغه الكتاب فى كلّ بيت',set())]:
        assert {q[0] for q in matches([form(t) for t in passage.split()])}==req


def run(raw,out,private):
    tests()
    rows=[];seen=Counter()
    with (private/'cells-excerpts.txt').open('w') as f, (raw/'forms.tsv').open() as g:
        for line in g:
            if not line.strip():continue
            h,p,*t=line.rstrip('\n').split('\t')
            if h[:2] not in ('BB','BH','AB'):continue
            seen[h[:2]]+=1
            z=[(i,v) for i,w in enumerate(t) if (v:=form(w))]
            if not z:continue
            coords,words=zip(*z)
            for tag,i,j in matches(words):
                mark,stop=coords[i],coords[j]
                rows.append(dict(panel=h[:2],pin=h,paragraph=p,first=mark+1,last=stop+1,rule=tag))
                before=' '.join(t[max(0,mark-14):mark])
                after=' '.join(t[stop+1:stop+15])
                print(h,p,mark+1,tag,before,'|',' '.join(t[mark:stop+1]),'|',after,file=f)
    write(out/'cells-screen.csv',rows)
    summary=[]
    for panel in ['BB','BH','AB']:
        for tag in ('square','unspaced','two_houses','write_each','finest_script','write_all','layout'):
            x=[q for q in rows if q['panel']==panel and q['rule']==tag]
            summary.append(dict(panel=panel,paragraphs=seen[panel],rule=tag,occurrences=len(x),
                works=len({q['pin'] for q in x})))
    print(len(rows),seen,Counter((q['panel'],q['rule']) for q in rows))
    write(out/'cells-totals.csv',summary)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
