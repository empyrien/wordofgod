"""Compare the proposed readings of BB00014 ¶93 and index the title in the Báb."""
from pathlib import Path
from collections import Counter
import csv
import json
import re
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory as inv
sys.path.insert(0, str(HERE.parent / "number-riddles"))
from score import abjad

# Search both Arabic/Persian word forms after PI normalization. Only the title
# and coordinates are kept. Preserve the distinction between أكبر and أعظم.
HEAD = r"(?:ال)?اسم(?:ه|ها|ك|ي|نا)?"
QUAL = r"(?:ال)?(?:اكبر|اعظم)"
PRE = r"(?<!\S)(?:[وف]?[بك]?)"
TITLE = re.compile(PRE + r"(" + HEAD + r" (?:الل[هة] )?" + QUAL + r")(?= |$)")
FORMULA = re.compile(PRE + r"(الل[هة] (?:ال)?اكبر)(?= |$)")
HUNDRED = r"(?:ما?[ءئي]?[ةه]|ميه|صد|يكصد)"
TEN = r"(?:عشر[هةا]?|ده)"
LIT = re.compile(r"(?<!\S)(?:[وفب]?)(" + HUNDRED + r" *و? *" + TEN + r"|" + TEN + r" *و? *" + HUNDRED + r")(?= |$)")
NUM = re.compile(r"(?<!\d)\d{3}(?!\d)")
NEIGHBOUR = re.compile(r"(?:وجه|ذكر|اسم) الل[هة] الاكبر")
ALIAS = 'اسم الله الاكبر'
NAMES = 'محمد علي فاطمة حسن حسين جعفر موسي'.split()


def calculate():
    single = sorted(set(s for s in json.loads(
        (HERE.parent / "recipient-names/names.json").read_text(encoding="utf-8")
    )["men"].values() if ' ' not in s))
    names = {n: abjad(n) for n in NAMES}
    bits = {w:abjad(w) for w in ('آمنة', 'امنة', 'آمنه', 'علي', 'اعلي', 'العلي',
                                 'العلي العظيم', 'الله', 'اكبر', 'الله اكبر', 'الله الاكبر')}
    assert (bits["آمنة"],bits["علي"],bits["الله اكبر"]) == (96,110,289)
    assert [s for s,v in names.items() if v == 110] == ['علي']
    fits = [w for w in single if abjad(w) == 110]
    pairs = [[a,b] for a in single for b in single if a != b and abjad(a)+abjad(b)==110]
    return dict(values=bits, after_deducting_14={s:bits[s]-14 for s in
                ['الله اكبر','الله الاكبر','علي','اعلي','العلي','العلي العظيم']},
                alternate_readings={'initial_two':97, 'terminal_t':96-5+400, 'both':97-5+400},
                BB00067_paragraph_17_without_articles=names,
                comparison_lexicon=dict(single_forms=len(single), fits=fits, ordered_pairs=pairs))


def candidates(collection):
    rows, scope, parallel, noted = [], Counter(), [], {}
    for pin,meta,raw in sorted(inv.records(collection, "BB"),key=lambda x:x[0]):
        scope['records'] += 1
        for i,p in enumerate(inv.paragraphs(raw),1):
            scope['paragraphs'] += 1
            t = inv.normalize(p)
            if (pin,i) in [('BB00014',93), ('BB00010',162), ('BB00012',92), ('BB00012',93),
                           ('BB00067',17), ('BB00025',120), ('BB00025',129)]:
                noted[pin,i]=(p,t)
            if pin == 'BB00025':
                for m in NEIGHBOUR.finditer(t):
                    parallel.append([pin,i, m.group(), *t[m.end():].split()[:3]])
            # A formula can also be a substring of a title. These screens overlap.
            for kind,pattern in [('name',TITLE), ('formula',FORMULA), ('hundred-ten',LIT)]:
                for m in pattern.finditer(t):
                    following=t[m.end(1):].split()
                    ibn = (len(following)>2 and following[1] in {'ابن','بن'})
                    rows.append([pin,i,kind,1+t[:m.start(1)].count(' '),m[1],
                                 ' '.join(following[:3]) if ibn else ''])
            for m in NUM.finditer(p):
                if int(m[0])==110:
                    rows.append([pin,i,"digits",1+len(inv.normalize(p[:m.start()]).split()),m[0],""])
    assert 'اسم الله اكبر' in noted['BB00014',93][1]
    assert 'نقص منه عدة الحروف الاربعة عشر' in noted['BB00014',93][1]
    assert 'اسم الله الاكبر' in noted['BB00010',162][1]
    assert 'هو علي' in noted['BB00010',162][1]
    assert 'باسم علي' in noted['BB00012',92][1] and '۱۱۰' in noted['BB00012',92][0]
    assert 'الاسم الاكبر' in noted['BB00012',93][1]
    assert 'علي مائة و عشر ثم اعلي مائة و احدي عشر' in noted['BB00067',17][1]
    return rows,scope,parallel


def main(collection):
    rows,scope,parallel = candidates(collection)
    with (HERE/'locations.csv').open('w', encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['PIN','paragraph','screen','normalized_word_or_gap','form','following_if_patronymic'])
        w.writerows(rows)
    counts=Counter(r[4] for r in rows if r[2]=='name')
    out = dict(scope=scope, searches=Counter(r[2] for r in rows), titles=counts,
               exact_title=[[r[0],r[1],r[3],r[5]] for r in rows if r[4]==ALIAS],
               calendar_titles=parallel, arithmetic=calculate())
    (HERE/'result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(scope,out["searches"],len(out['exact_title']))
    print(out["calendar_titles"])
    print(out["arithmetic"]["comparison_lexicon"])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
