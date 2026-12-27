"""Test the named recipients and check mailing vocabulary throughout BH.
Usage python3 -B jud.py COLLECTION OUT PRIVATE
"""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import re,sys,csv
from physician import inv,save,base,digits
from unnamed import letters,locate

ROUTE={
    'H':r"^(?:Haji Mirza Haydar Ali Isfahani|Haydar Qabl-i-Ali|Haydar qabl 'Ali)(?: et al)?$",
    'J':r"^(?:Aqa )?Muhammad Javad Qazvini(?: et al)?$",
    'possible':r"(?i)^(?:(?:Haji |Aqa |Mirza |Haji Mirza )*Haydar(?: '?(?:Ali)| Khi Alif)?|(?:Ismullah |Ismi |Muhammad )?(?:Javad|Jud))(?: et al)?$"
}
def channel(r):
    return next((label for label,pattern in ROUTE.items()if re.fullmatch(pattern,r['Recipient'])),'-')
def items(m):return sorted(int(x)for x in re.findall(r'INBA42[:.](\d+)',m['Manuscripts']))
def cited(z,s):
    return [m.start() for m in re.finditer('(?='+s+')',z)]
def tag(x):return sha256(x.encode()).hexdigest()

# The decisions below are an editorial reading of the documented contexts, not a new predictor.
NOTICES={
1012:('future','as appropriate','yes','some named and unnamed','next mailing'),
1014:('sent','specified','-','one','special to previously mentioned person'),
1019:('sent','as appropriate','-','some','separate copying direction for surahs'),
1021:('granted','as desired','-','ha','some carried with Amin and some with Aqa Hasan'),
1023:('sent','according to need','yes','group','AB control'),
1025:('sent','as appropriate','yes','Javad?','manuscript difficult'),
1027:('sent','unspecified','-','named and unnamed','requested Tablets'),
1059:('sent','as appropriate','-','several','give to suitable person'),
1061:('interrupted','specified','-','one','taken in haste before head named'),
1073:('sent','as appropriate','-','three','follows another reply'),
1076:('sent','unspecified','-','four','with at least one named item via Mulla Ali Akbar'),
1078:('entrusted','as appropriate','-','four','with a special item via Shaykh Salman'),
1082:('sent','as appropriate','-','part of vahid','named pair immediately before'),
1085:('sent','as appropriate','-','several','decrees'),
1097:('sent','covered draw','yes','nine','roster specified separately'),
1098:('sent','covered draw','yes','nine','same notice as U1097'),
1100:('sent','report required','-','Greatest Name and ha','Jud told to report on distribution')
}
def classify(k,term):
    if k in NOTICES:return NOTICES[k]
    if term=='عدد واحد':
        return ('count','-','-','vahid','unnamed subset U1082'if k==1083 else
                '19 Tablets in BH00089'if k==1026 else 'other context')
    if k in (1054,1071,1086,1095):return ('other','-','-','-','discretion on a different subject')
    if k in (1008,1015,1016,1051,1053,1075,1077):return ('other','-','-','-','names or epithets')
    return ('other','-','-','-','not a distribution notice')

def main(collection,out,private):
    records=base(collection)
    assert channel(records['BH01432'])==channel(records['BH00743'])=='H'
    scope={k:r for k,r in records.items()if channel(r)!='-'or items(r)}
    ledger=[];traces=[];texts=[];cum=Counter()
    for z in csv.DictReader((out/'unnamed-sites.csv').open()):
        k=int(z['id'][1:])
        p=z['work']
        action,method,inscribe,number,remarks=classify(k,z['term'])
        if k in NOTICES:cum[p[:2],action]+=1
        ledger.append(dict(id=z['id'],work=p,location=z['position'],action=action,method=method,
                  inscription=inscribe,count=number,remarks=remarks))
    assert len(ledger)==100 and ledger[24]['work']=='BH01432'and ledger[-1]['work']=='BH00743'
    save(out/'unnamed-allocation.csv',ledger)
    print('sites incl repeated text',cum)
    references={k for k in scope}
    alerts={}
    # Retain every hit on the fixed number strings. Locate additional variants
    # for the hypothesized number, including literal digits, as a separate screen.
    for pin,row,raw in inv.records(collection,'BH'):
        ps=inv.paragraphs(raw)
        u,pos=locate([(i,letters(z))for i,z in enumerate(ps,1)])
        route=channel(row)
        categories={
            'count':r'عدد(?:جواد|جود|هاء?)',
            'literal14':r'(?:چهارده|اربعهعشر|اربعةعشر)(?:عدد|فقره|ال)?(?:لوح|الواح|ورقه|توقيع|مكتوب)',
            'report':r'(?:تفصيل|شرح|بيان|صورت|خبر)(?:اعطا[يء]?|تقسيم|توزيع|تسليم|رساندن)(?:ال)?(?:الواح|لوح|نامه|مكاتيب)|اعطا[ءي]?الواح',
            'assign':r'(?:منغير|بدون|بي)(?:اسم|نام)',
        }
        if route!='-':
            categories.update(other=r'عدد(?:واحد|اسماعظم)|بخط(?:غصن|خادم|تنزيل|اصل)|بخطغصنين|تفصيلا(?:عطا|رسا)|اسما(?:يران|را|يشانرا)?(?:ننوشت|نوشت)|ورقه(?:ي)?اسام|بهر(?:نفس|كس|كه)(?:مص|بخواه)',
                              contact=r'حيدرقبلعلي|حيدرعلي|اسم(?:ال)?جود|محمدجواد')
        tally=Counter()
        for group,pattern in categories.items():
            for m in re.finditer(pattern,u):
                a,b=m.span()
                pre=u[max(0,a-176):a];post=u[b:b+176]
                ctx=pre+m[0]+post
                evidence=int(bool(re.search('لوح|الواح|توقيع|مكاتيب|مكتوب|ارسال|اعطا|بخط|ورقه',ctx)))
                entry=dict(key=f'J{len(traces)+1:03}',work=pin,route=route,site=pos(a),group=group,
                        form=m[0],near=evidence,sha256=tag(ctx))
                traces.append(entry)
                texts.append(entry['key']+' '+pin+' '+pre+' ['+m[0]+'] '+post)
                tally[group]+=1
        for i,p in enumerate(ps,1):
            s=digits(p)
            for m in re.finditer(r'(?<!\d)14(?!\d)',s):
                following=letters(s[m.end():])[:15]
                if re.match('(?:عدد|فقره|ال)?(?:لوح|الواح|ورقه|توقيع|مكتوب)',following):
                    key=f'J{len(traces)+1:03}'
                    traces.append(dict(key=key,work=pin,route=route,site=str(i)+'.digits',group='literal14',
                            form='14',near=1,sha256=tag(s)))
                    texts.append(key+' '+pin+' '+s[max(0,m.start()-76):m.end()+91])
                    tally['literal14']+=1
        if pin in scope:
            alerts[pin]=tally
    table=[]
    for p,r in sorted(scope.items()):
        tally=alerts.get(p,Counter())
        table.append(dict(work=p,route=channel(r),recipient=r['Recipient'],AH=r['Date'].split('[')[0].strip(),
             pages=' '.join(map(str,items(r))),available=int(p in alerts),
             **{k:tally[k]for k in ('count','literal14','report','assign','other','contact')}))
    save(out/'jud-contacts.csv',table)
    save(out/'jud-sites.csv',traces)
    (private/'jud-cases.txt').write_text('\n'.join(texts)+'\n')
    print('all routes',Counter(channel(r)for r in records.values()),'reviewable',Counter((r['route'],r['available'])for r in table))
    print('INBA42',Counter(r['route']for r in table if r['pages']))
    print('matches',Counter((r['group'],r['near']) for r in traces))
    print('specific',[(r['key'],r['work'],r['form'])for r in traces if r['group']in('report','literal14','count')and r['near']][:40])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
