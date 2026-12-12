"""Two specified seven-way comparisons, a praise test, and a document census."""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import permutations
import sys, json, re, hashlib, argparse

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'attestations'))
from quotations import clean, normalize, load

STARTS=[1,6,11,19,25,33,39,44]
DAYS='Saturday Sunday Monday Tuesday Wednesday Thursday Friday'.split()
LABELS=['السبت','الاحد','الاثنين','الثلثاء','الاربعاء','الخميس','الجمعة']
ACTIONS=[s.split() for s in ['تعز تذل تغفر','تصعد تنزل تستجمل','تعز تخذل تنفي','تلطف تعذر تعمل',
                              'تخلص ترزق تميت','تحيي تميت تبقي','تغلب تسلطن تقهر']]
DOMAINS='ملكوت جبروت امر عظموت قدروت قهروت هاهوت'.split()
STAGES=['كتاب','مشي[يئ]?[ةه]','اراد[ةه]','قدر','قضا[ء]?','امضا[ء]?','اجل']
OPENINGS=['خلق السماوات والارض','انزل علي عبده الكتاب','له ما في السماوات وما في الارض',
          'فاطر السماوات والارض','رب العالمين']
N=range(7)
BASMALA=clean('بسم الله الرحمن الرحيم')
DAY_PATTERNS=['السبت','الاحد','الاثنين','الثلا?ثاء?','الاربعاء?','الخميس','الجمع[ةه]']
DROP=re.compile(r'^[وفبل]?(?:يوم|ايام|'+'|'.join(DAY_PATTERNS)+r'|(?:ال)?(?:جلال|جمال|كمال|فضال|عدال|استجلال|استقلال))$')
DAY=re.compile(r'(?:^| )[وفبلك]?يوم ('+'|'.join('('+s+')' for s in DAY_PATTERNS)+r')(?= |$)')
RUBRIC=re.compile('(?:السبت|الجمع[ةه])')
PROBES=['قبل ذلك الدعاء','بعد ذلك الدعاء','فاقرؤها','في كل الايام','في يوم السبت','في يوم الجمعة',
        'ويوم السبت','الجمعة والسبت','السبت والجمعه','في يوم الجلال','في يوم الفضال','في يوم العدال',
        'بيدك عظموت','بيدك قدروت','بيدك قهروت','بيدك هاهوت','ولاشهدنك يا الهي هذا يوم',
        'يا كائن يا مستكون','يا كائن يا متكون','يا جلل يا مستجلل','ويا نظر يا مستنظر',
        'الاله الفرد الاحد الصمد الحي القيوم','الفرد الاحد الصمد الحي القيوم']

def forms(pattern):
    return re.compile('[وفبكل]?(?:ال)?'+pattern+'[كه]?')

def score(m):
    sums=Counter()
    best=-1
    winners=[]
    observed=sum(m[i][i]for i in N)
    for a in permutations(N):
        s=sum(m[i][a[i]]for i in N)
        sums[s]+=1
        if s>best:best=s;winners=[]
        if s==best:winners.append(a)
    shifts=[sum(m[i][(i+j)%7]for i in N)for j in N]
    tail=sum(n for s,n in sums.items()if s>=observed)
    unique=[DAYS[i]for i in N if max(m[i])==m[i][i] and m[i].count(m[i][i])==1]
    return dict(matrix=m,expected=observed,maximum=best,number_max=len(winners),first_max=winners[0],
                tail=tail,permutations=sum(sums.values()),adjusted=min(1,tail*2/5040),
                unique_rows=unique,histogram=sorted(sums.items()),shifts=shifts,
                pass_all=(len(unique)>=5 and tail==1 and tail*2<=.01*5040))

def one(ps):
    block=[' '.join(ps[i:j-1])for i,j in zip(STARTS,STARTS[1:])]
    assert len(ps)==43 and [normalize(ps[i-1])for i in STARTS[1:-1]]==['يوم '+n for n in LABELS[1:]]
    words=[[w for w in normalize(b).split()if not DROP.fullmatch(w)]for b in block]
    lines=[clean(b).removeprefix(BASMALA)for b in block]
    actions=[[[a for a in ACTIONS[i] if any(a in w for w in t)]for t in words]for i in N]
    domain=[[sorted(set(filter(forms(d).fullmatch,t)))for t in words]for d in DOMAINS]
    stages=[[sorted(set(filter(forms(d).fullmatch,t)))for t in words]for d in STAGES]
    predictions=[[len(actions[i][j])+bool(domain[i][j])for j in N]for i in N]
    marks=[[int(bool(t)) for t in row]for row in stages]
    return dict(days=DAYS,paragraphs=[(i+1,j-1)for i,j in zip(STARTS,STARTS[1:])],
                lengths=list(map(len,words)),actions=actions,domain=domain,stages=stages,
                short_cycle=score(predictions),sermon=score(marks),
                opening_positions=[[b[:180].find(clean(a)) for b in lines] for a in OPENINGS],
                praise_end=[b.find(clean('بامره ثم الذين امنوا بالله واياته الي الله يحشرون'))for b in lines])

def main(root):
    final={}
    tallies=Counter()
    rubric_days={}
    clusters={}
    hits={x:[]for x in PROBES}
    weekly={}
    for k,ps in load(root):
        if k[:2]not in ('BB','BH'):continue
        tallies[k[:2]]+=1
        if k=='BB00062':
            final['held_out']=one(ps)
        normalized=[normalize(p)for p in ps]
        text=clean(' '.join(ps))
        for x in PROBES:
            if clean(x) in text:hits[x].append(k)
        daylist=[]
        for j,p in enumerate(normalized,1):
            if 'يوم' not in p:continue
            for m in DAY.finditer(p):
                idx=next(i for i,v in enumerate(m.groups()[1:])if v)
                daylist.append([j,idx])
        if daylist:weekly[k]=daylist
        if 'السبت' in text and 'الجمعه' in text:
            rubric_days[k]=[i for i,p in enumerate(normalized,1) if RUBRIC.search(p)]
        # Context search only. Four distinct domains within one paragraph or
        # any of the last four with a day label in the same record.
        rare={}
        for j,p in enumerate(normalized,1):
            if not re.search('ملكوت|جبروت|عظموت|قدروت|قهروت|هاهوت',p):continue
            ds=[d for d in DOMAINS if d in p and any(forms(d).fullmatch(w)for w in p.split())]
            if len(ds)>=4 or any(x in ds for x in DOMAINS[3:]):rare[j]=ds
        if rare:clusters[k]=rare
    final.update(counts=tallies,phrases=hits,days=weekly,both=rubric_days,domains=clusters)
    return final


def save(name,data,write):
    raw=(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=1)+'\n').encode()
    p=HERE/name
    if write:p.write_bytes(raw)
    if raw!=p.read_bytes(): raise ValueError(name+' differs')
    print(name,len(raw),hashlib.sha256(raw).hexdigest())

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    data=main(args.folder)
    save('matching.json',data,args.write)
    for k in ['short_cycle','sermon']:print(k,data['held_out'][k])
    print(data['held_out']['opening_positions'])
    print({k:len(v)for k,v in data.items()})
