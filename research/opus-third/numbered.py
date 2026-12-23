"""A fixed screen for verse references. Keep the screen separate from checking answers.

python3 -B numbered.py
python3 -B numbered.py screen COLLECTION QURAN_JSON EMPTY_DIR
python3 -B numbered.py quote COLLECTION QURAN_JSON EMPTY_DIR/selection.json CLASSIFIED_TSV NEW_OUT
"""
from collections import Counter, defaultdict, namedtuple
from functools import lru_cache
import csv
from pathlib import Path
import re
import sys
import unicodedata

from actions import inclusion
from order_check import encoded,digest,put,load
import span
import study as s

REF="d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
MAXDIST=20
NUMDIST=12
RADIUS=80
OFFSETS=(-2,-1,0,1)
WIDTH=4
DIGIT=re.compile(r"(\d+)")
Token=namedtuple("Token","par position written normal")

def vocabulary(text):
    return set(s.normalize(text).split())

def marker_forms(words):
    return {a+b+w for w in vocabulary(words) for a in ("","و","ف")
            for b in ("","ال","ب","بال","ك","كال","ل","لل")}

VERSES=marker_forms("آية آيه آیت آیات آيتي آيتان آيتين آيهای آيتيه آياته آياتی آيتها")
CHAPTERS=marker_forms("سورة سوره سورت سورهی سور سورتی سورتين سورتان سورتيه")
# A prompt to inspect a reference. Not a parser for the number itself.
ORDINAL=vocabulary("""
اول اولی اولي اولیٰ اولان اولين یک يكم نخست نخستين احد احدی واحد وحده واحده
دو دوم دويم دویمين ثاني ثان ثانيه اثنين اثنان اثني اثنا اثنتي اثنتان اثنتين
سه سيوم سوم ثالث ثلث ثلاث ثلثه ثلاثه
چهار چهر چار چهارم چارم رابع اربع
پنج پنجم خامس خمس ست سته شش ششم سادس سادسه
هفت هفتم سبع سابع هشت هشتم ثامن ثماني ثمان ثمن نه نهم تاسع تسع
ده دهم عشر عشره عاشر حادي حاد يازده دوازده سيزده چهارده پانزده شانزده هفده هجده هيجده نوزده
بيست بيستم سي سيام چهلم چهل چهلوم چهلين پنجاه شصت هفتاد هشتاد نود صد صدم دويست دويستم
عشرون عشرين ثلاثين ثلاثون ثلثون ثلثين اربعين اربعون خمسين خمسون ستين ستون
سبعون سبعين ثمانون ثمانين تسعين تسعون مائه مايه مئة مائتي مائتين مائتان
يكم دوم سيم چهارم پنجم ششم هفتم هشتم نهم يازدهم دوازدهم سيزدهم چهاردهم پانزدهم شانزدهم هفدهم هجدهم نوزدهم
مئتان مئتي مئتين اخير اخر اخرين
""")
ORDINAL|={s.normalize(x+d) for x in list(ORDINAL) for d in ("م","مين","ة","ه","ی","ين")}
ORDINAL={a+b+w for a in ("","و","ف") for b in ("","ال","بال","لل") for w in ORDINAL}
ALIASES={1:"الحمد|ام الكتاب|فاتحة الكتاب",9:"براءة|برايت",17:"بنی اسرائيل|بني اسرایل",
         32:"الم تنزيل",35:"الملائكة",36:"ياسين",40:"المؤمن",41:"حم السجدة",
         42:"حم عسق",47:"القتال",50:"قاف",59:"بني النضير",62:"جمعه",67:"تبارك",
         68:"نون",70:"سائل",76:"الدهر|هل اتى",78:"عم",81:"اذا الشمس",83:"التطفيف",
         87:"سبح",94:"الانشراح|الم نشرح",96:"اقرأ",98:"لم يكن",99:"الزلزال",
         111:"تبت|ابي لهب",112:"التوحيد|قل هو الله احد"}

def headings(quran):
    aliases=defaultdict(set)
    for c in quran:
        n=c["id"]
        for name in [c["name"]]+ALIASES.get(n,"").split("|"):
            if not name:
                continue
            name=s.normalize(name).replace("ة","ه")
            for title in [name]+([name[2:]] if name.startswith("ال") else []):
                aliases[tuple(title.split())].add(n)
    return dict(aliases)

@lru_cache(maxsize=16384)
def units(chunk):
    result=[]
    for bit in DIGIT.split(unicodedata.normalize("NFKC",chunk)):
        if bit.isdecimal():
            result.append((bit,"".join(str(unicodedata.decimal(c)) for c in bit)))
        elif bit:
            result.extend((w.written,w.normal) for w in span.cached(bit))
    return tuple(result)

def portions(paragraphs):
    seq=[]
    for pn,para in paragraphs:
        pos=0
        for j,part in enumerate(s.OMISSION.split(para)):
            if j and seq:
                yield seq
                seq=[]
            for chunk in part.split():
                for raw,norm in units(chunk):
                    pos+=1
                    if norm==s.END:
                        if seq:
                            yield seq
                        seq=[]
                    else:
                        seq.append(Token(pn,pos,raw,norm))
    if seq:
        yield seq

def hits(seq,titles,stats):
    stats["tokens"]+=len(seq)
    for i,t in enumerate(seq):
        if t.normal not in VERSES:
            continue
        stats["markers"]+=1
        a=max(0,i-MAXDIST)
        b=min(len(seq),i+MAXDIST+1)
        c=[j for j in range(a,b) if seq[j].normal in CHAPTERS]
        nu=[j for j in range(max(a,i-NUMDIST),min(b,i+NUMDIST+1))
            if seq[j].normal.isdecimal() or seq[j].normal in ORDINAL]
        if c:
            stats["explicit_sura"]+=1
        if nu:
            stats["with_number"]+=1
        if not c and not nu:
            continue
        matches=[]
        for start in range(a,b):
            for size in range(1,min(b-start,4)+1):
                words=tuple(v.normal.replace("ة","ه") for v in seq[start:start+size])
                if words in titles:
                    matches.append([start-i," ".join(words),sorted(titles[words])])
        if not c and not matches:
            continue
        # Retain even numberless verse/chapter markers as a missed-number audit.
        typ="sura" if c and nu else "name" if nu else "audit"
        stats[typ]+=1
        r=dict(kind=typ,par=t.par,word=t.position,mark=t.written,
               chapters=[[j-i,seq[j].written] for j in c],
               numbers=[[j-i,seq[j].written] for j in nu],titles=matches)
        yield i,r

def find(base,titles):
    stats={"BB":Counter(),"BH":Counter()}
    found=[]
    source={}
    for pin,fam,paras in inclusion.readings(base):
        count=stats[pin[:2]]
        count["records"]+=1
        for seq in portions(paras):
            for i,r in hits(seq,titles,count):
                k=f"{pin}.{r['par']}.{r['word']}"
                assert k not in source
                e=dict(key=k,pin=pin,family=fam,**r)
                source[k]=(i,seq)
                found.append(e)
    assert (stats["BB"]["records"],stats["BH"]["records"])==(651,11661)
    return dict(stats=stats,found=sorted(found,key=lambda r:r["key"])),source

def show(i,seq,d=25):
    return " ".join(t.written if j!=i else "[["+t.written+"]]"
                    for j,t in enumerate(seq) if abs(j-i)<=d)

def screen(dest,rows,source):
    dest.mkdir(exist_ok=False)
    put(dest/"selection.json",encoded(rows))
    groups=defaultdict(list)
    for r in rows["found"]:
        k=r["key"]
        groups[r["kind"]].append(k+"\t"+show(*source[k]))
    for kind,lines in groups.items():
        put(dest/(kind+".tsv"),("\n".join(lines)+"\n").encode())
    print(rows["stats"])

def windows(words,k=WIDTH):
    for i in range(len(words)-k+1):
        yield i,words[i:i+k]

def compare(i,seq,chapter,number):
    refs={v["id"]:v["text"] for v in chapter["verses"]}
    matches=[]
    votes=[]
    left=max(i-RADIUS,0)
    nearby=seq[left:i+RADIUS+1]
    for delta in OFFSETS:
        verse=number+delta
        if verse not in refs:
            matches.append(dict(offset=delta,verse=verse,available=False,words=[]))
            continue
        q=[w for chunk in refs[verse].split() for w in span.cached(chunk)]
        idx=defaultdict(list)
        for j,part in windows(q):
            idx[tuple(v.normal for v in part)].append(j)
        results=[]
        for x,seg in windows(nearby):
            # The four words must be wholly on one side of the marker.
            if left+x<=i<left+x+WIDTH:
                continue
            for j in idx.get(tuple(v.normal for v in seg),()):
                results.append(dict(distance=left+x-i,at=[[v.par,v.position] for v in seg],
                                    text=" ".join(v.written for v in seg),verse_word=j+1,
                                    reference=" ".join(v.written for v in q[j:j+WIDTH])))
        matches.append(dict(offset=delta,verse=verse,available=True,words=results))
        if results:
            votes.append(delta)
    both=number-1 in refs and number in refs
    return dict(matches=matches,offsets=votes,primary_available=both,
                choice=votes[0] if both and len(votes)==1 else None)

def classify(rows,table):
    data=list(csv.DictReader(table.open(encoding="utf8"),delimiter="\t"))
    cols=["key","status","chapter","number","reason"]
    if not data or list(data[0])!=cols:
        raise ValueError("headings or empty table")
    d={r["key"]:r for r in data}
    if len(data)!=len(d) or set(d)!={r["key"] for r in rows["found"]}:
        raise ValueError("keys")
    for r in rows["found"]:
        z=d[r["key"]]
        if z["status"] not in ("cite","exclude","anchor","unclear","digits","derived") or not z["reason"]:
            raise ValueError(z)
        if bool(z["chapter"])!=bool(z["number"]):
            raise ValueError(z)
        if z["chapter"]:
            assert 1<=int(z["chapter"])<=114 and int(z["number"])>0
        elif z["status"] in ("cite","anchor","derived"):
            raise ValueError(z)
    return d

def score(quran,rows,source,table):
    d=classify(rows,table)
    groups=defaultdict(list)
    observed=[]
    for r in rows["found"]:
        k=r["key"]
        x=d[k]
        if not x["chapter"]:
            continue
        n=int(x["number"])
        c=int(x["chapter"])
        v=quran[c-1]
        assert v["id"]==c
        outcome=compare(*source[k],v,n)
        eligible=x["status"]=="cite" and c not in (1,9) and (c,n)!=(13,3)
        result=dict(key=k,family=r["family"],number=n,chapter=c,eligible=eligible,
                    kind=r["kind"],status=x["status"],**outcome)
        observed.append(result)
        if eligible:
            groups[(k[:2],r["kind"],c,n)].append(result)
    votes=[]
    for (author,kind,c,n),g in sorted(groups.items()):
        opts={z["choice"] for z in g}
        # Strict unanimity, including missing. Keep repeats as an opportunity for conflict.
        vote=next(iter(opts)) if len(opts)==1 else None
        votes.append(dict(author=author,kind=kind,chapter=c,number=n,choice=vote,
                          families=sorted({z["family"] for z in g}),keys=[z["key"] for z in g]))
    decisions={}
    for author in ("BB","BH"):
        votes0=[w for w in votes if w["author"]==author and w["kind"]=="sura"]
        valid=[w for w in votes0 if w["choice"] is not None]
        chapters={w["chapter"] for w in valid}
        families={f for w in valid for f in w["families"]}
        wins=sum(w["choice"]==-1 for w in valid)
        decisions[author]=dict(eligible=len(votes0),total=len(valid),shift=wins,
                               chapters=sorted(chapters),families=sorted(families),
                               sufficient=len(valid)>=6 and len(chapters)>=3 and len(families)>=2)
        decisions[author]["pass"]=decisions[author]["sufficient"] and 6*wins>=5*len(valid)
    return dict(screen=digest(encoded(rows)),table=digest(table.read_bytes()),
                observed=observed,votes=votes,decisions=decisions)

def test():
    def scan(text):
        titles=headings([dict(id=41,name="فصلت"),dict(id=13,name="الرعد")])
        return [r for seq in portions(list(enumerate(text.split("|"),1)))
                for _,r in hits(seq,titles,Counter())]
    for text,typ in [("آية الثالث من سورة الرعد","sura"),("آيهٔ سی‌ام از سورهٔ رعد","sura"),
                     ("آیۀ (۱۲) | سورۀ فصلت","sura"),("الاية في سورة كذا","audit"),
                     ("الاية من سورة كذا ... الثامنة","audit"),("في الاية الحادية من الرعد","name"),
                     ("في الآية بمكة",""),("صورة الثالث آية",""),("آية عدد ٣ انتهى سورة",""),
                     ("آیتین از سورۀ فصلت","audit"),("الثالثه الآية ... سورة النور","")]:
        x=scan(text)
        assert [u["kind"] for u in x]==([typ] if typ else []),(text,x)
    text="هذه كلمات من كتاب جديد ثم الاية الثالث من سوره الريح"
    seq=list(portions([(1,text)]))[0]
    vs=["اسم كتابي","كلمات من كتاب جديد","هذه الكلمات ليست في الكتاب","هذه كلمات في كتاب جديد"]
    chapter={"verses":[{"text":t,"id":j+1} for j,t in enumerate(vs)]}
    assert compare(6,seq,chapter,3)["choice"]==-1
    chapter["verses"][0]["text"]=vs[1]
    assert compare(6,seq,chapter,3)["choice"] is None
    assert not compare(6,seq,chapter,1)["primary_available"]
    chapter["verses"]=chapter["verses"][:1]
    assert compare(6,seq,chapter,2)["choice"] is None
    p=list(portions([(1,"آية ٣ ... آيه‌ (۴) انتهى الآيه الخامسة")]))
    assert len(p)==3 and p[-1][0].position==6 and p[1][1].normal=="4"
    print("Invented forms, omissions, offsets, tied words and end cases passed.")

if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        mode=sys.argv[1]
        base,ref,*opt=map(Path,sys.argv[2:])
        assert digest(ref.read_bytes())==REF
        q=load(ref)
        rows,source=find(base,headings(q))
        if mode=="screen":
            screen(*opt,rows,source)
        elif mode=="quote":
            inventory,labels,out=opt
            assert encoded(rows)==inventory.read_bytes()
            result=score(q,rows,source,labels)
            put(out,encoded(result))
            print(result["decisions"])
        else:
            raise ValueError(mode)
