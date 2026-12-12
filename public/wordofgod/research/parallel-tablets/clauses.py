"""Audit phrase coverage and possible other sources of the Arabic and Persian readings."""
from addresses import *

PROBES = """
ان استمع ندائي من شطر سجني
استمع ندائي مرة اخرى
اسمع ندائي مرة اخرى
ليطلعك بما ورد علي جمالي
ليخبرك بما ورد علي جمالي
وتعرف صبري بعد قدرتي واصطباري بعد اقتداري
واصطباري بعد اقتداري ونفسي
واصطباري بعد اقتداري وعمري
يا عبدي جسمي
فاعلم جسمي
اعلم جسمي
قبلة الافاق بقلبك
قبلة العالم بقلبك
وفي القرآن ذكر بالنبإ العظيم
قل البيان ما نزل الا لذكري
قل ما نزلت الكتب الا لذكري
قل يا ملأ الدنيا اترون
قل يا ملأ الغرور اترون
وسلطان الظهور في اخرب البلاد
وسلطان الظهور في اخرب البيوت
لو اذكر حلاوة
لا خير في حيوة يأتيها الموت
لا خير في حيوة يأتيه الموت
غرد لك القلم الاعلى باذن ربك الابهى
ذكرتني في سجنك العظيم
طوبى لملك ما منعه الملك عن مالكه
هذا كفي قد جعله الله بيضاء للعالمين
هذه يدي قد جعلها الله بيضاء للناظرين
لو نلقيها لتبلغ كل الخلايق
لو نلقيها لتبتلع كل الخلائق
لو نلقيها لتبلع الارض
قدرنا يوم اللقاء يوم الاحد
ليأتيهم الغلام
سلطنت بسلاطین عنایت فرموده
حکمت بمتفرسین و عرفان بعارفین
بکلمه جمیع عالم را تصرف میفرمود
بکلمه ئی جمیع عالم را تصرف میفرمود
نه از حب ممکنات نفعی باو راجع
""".strip().splitlines()


def find_all(x,t):
    i=x.find(t)
    while i>=0:
        yield i
        i=x.find(t,i+1)


def audit(root):
    texts=dict(data(root))
    checks=[]
    for p in PROBES:
        z=''.join(tokens(p))
        occurrences=[]
        for k,row in texts.items():
            for i in find_all(row[0],z):
                occurrences.append([k,i+1,loc(row,i),loc(row,i+len(z)-1)])
        print(p,' '.join(k for k,*_ in occurrences)[:135])
        checks.append(dict(probe=p,normalized=z,hits=sorted(occurrences)))
    # Exhaustive, including formulas and repeated matches within source and target.
    # A hit must intersect paragraphs 3 onwards by at least 24 letters.
    k='BH08663'
    row=texts[k]
    x=row[0]
    seed=defaultdict(list)
    for i in range(row[1][2],len(x)-D+1):seed[x[i:i+D]].append(i)
    others=[]
    for m,r in texts.items():
        if m==k:continue
        y=r[0]
        z=[]
        for j in range(len(y)-D+1):
            g=y[j:j+D]
            if g in seed:z.extend((i,j) for i in seed[g])
        if not z:continue
        spans=extend(x,y,z)
        others.append(dict(target=m,forward=chain(spans)[0],reverse=chain(spans,True)[0],
                           longest=max(n for i,j,n in spans),
                           spans=[[i+1,j+1,n,loc(row,i),loc(r,j)] for i,j,n in spans]))
    others.sort(key=lambda a:(-a['forward'],a['target']))
    print(len(others),[(a['target'],a['forward'],a['longest']) for a in others[:10]])
    return dict(clause_hits=checks,other_matches=others,units=len(texts))


if __name__=='__main__':
    a=cli()
    save('clauses.json',audit(a.collection),a.write)
