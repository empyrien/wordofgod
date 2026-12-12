"""Cross-check the address variants and recover long original-language parallels."""
from pathlib import Path
from collections import Counter,defaultdict
from bisect import bisect_right
import argparse,csv,io,re,json,sys,hashlib

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import contents, SNAPSHOT, normalize, paragraphs

LETTERS=str.maketrans('ؤئةء','ويها')
PHRASES={
 'call': ['اصطباري بعد اقتداري ونفسي','يا عبدي جسمي','قبلة الافاق بقلبك',
          'في القران ذكر بالنبا العظيم','البيان ما نزل الا لذكري',
          'يا ملا الدنيا اترون','سلطان الظهور في اخرب البلاد','لو اذكر حلاوة'],
 'royal': ['اصطباري بعد اقتداري وعمري','اعلم جسمي تحت سيوف','قبلة العالم بقلبك',
           'زين باسمي التورية والانجيل كذلك','ما نزلت الكتب الا لذكري',
           'يا ملا الغرور اترون','سلطان الظهور في اخرب البيوت','طوبي لملك ما منعه الملك عن مالكه'],
 'epistle':['اسمع ندائي مرة اخري من شطر سجني','ليخبرك بما ورد علي جمالي','واصطباري بعد اقتداري وعمري','شوقا الي ملكوته العزيز المنيع اعلم جسمي'],
 'answer':['نصرتی که در جمیع الواح','بکلمه جمیع عالم را تصرف میفرمود',
           'سلطنت بسلاطین عنایت فرموده','حکمت بمتفرسین و عرفان بعارفین',
           'حب قلوب عباد خود را مخصوص خود','لا یعلم ذلک الا کل ذی فطن بصیر'],
 'shah':['معنی نصرت که در کتب الهی','دوستان حق ناظر بارض','حق لازال ناظر بقلوب عباد خود',
         'سلطان حقیقی بنفسه لنفسه مستغنی','لا یعلم ذلک الا هو و من عنده علم الکتاب']
}
# The separate readings in the long form of the Sarráj quotation.
ALTS={('answer',1):['بکلمه ئی جمیع عالم را تصرف میفرمود']}


def catalog(folder):
    files=dict(contents(folder,'metadata.tar'))
    blocked={k.upper()for k in json.loads(files['withheld-original-ids.json'])}
    rows=csv.DictReader(io.StringIO(next(v for k,v in files.items()if k.endswith('.csv')).decode('utf-8-sig')))
    db={}
    for r in rows:
        k=r['PIN'].strip()
        if k in blocked or not re.fullmatch('(AB|BB|BH)[0-9]{5}',k):continue
        if not any(r[key].replace(',','').strip()for key in ('Manuscripts','Publications')):continue
        assert k not in db
        db[k]=r
    return db


def load(folder,subset=None):
    db=catalog(folder)
    if subset is not None:db={k:db[k]for k in subset}
    for name in SNAPSHOT['sha256']:
        if not name.startswith('original-'):continue
        for f,raw in contents(folder,name):
            k=f.removesuffix('.txt')
            if k in db:
                yield k,list(paragraphs(raw))
                del db[k]


def clean(p):
    return normalize(p).replace(' ','').translate(LETTERS)


def prepare(folder):
    texts={}
    for k,pars in load(folder):
        seq=[]
        starts=[]
        n=0
        for p in pars:
            s=clean(p)
            starts.append(n)
            n+=len(s)
            seq.append(s)
        texts[k]=(''.join(seq),starts)
    return texts


def locate(row,i):
    return bisect_right(row[1],i)


def output(name,x,write):
    p=HERE/name
    b=(json.dumps(x,ensure_ascii=False,indent=1,sort_keys=True)+'\n').encode()
    if write:p.write_bytes(b)
    if p.read_bytes()!=b:raise ValueError(name+' differs')
    print(name,len(b),hashlib.sha256(b).hexdigest(),flush=True)


def once(a,b):
    if len(a)>len(b):a,b=b,a
    if len(b)-len(a)>1:return False
    i=0
    while i<len(a) and a[i]==b[i]:i+=1
    return a[i+(len(a)==len(b)):] == b[i+1:]


def findall(s,a):
    i=s.find(a)
    while i>=0:
        yield i
        i=s.find(a,i+1)


def candidates(s,a):
    n=len(a)
    h=n//2
    # If one half has been edited the other survives.
    js=set(findall(s,a[:h]))
    for j in findall(s,a[h:]):
        js.update((j-h-1,j-h,j-h+1))
    found=[]
    for j in sorted(js):
        if j<0:continue
        if s.startswith(a,j):found.append((0,j))
        elif any(j+l<=len(s) and once(a,s[j:j+l])for l in (n-1,n,n+1)):found.append((1,j))
    keep=[]
    for e,j in sorted(found):
        if all(abs(j-i)>2 for _,i in keep):keep.append((e,j))
    return keep


def assess(texts):
    probes=[(k,i,clean(q))for k,group in PHRASES.items()for i,x in enumerate(group)
            for q in [x]+ALTS.get((k,i),[])]
    results=[]
    questions=[]
    for k,row in sorted(texts.items()):
        s=row[0]
        items=defaultdict(list)
        for title,i,p in probes:
            for cost,j in candidates(s,p):
                items[title].append([i+1,j+1,locate(row,j),cost])
        for title,v in sorted(items.items()):
            pair=any(i<j and 0<b-a<=900 and not(title=='answer'and(i,j)==(3,4))
                     for i,a,*_ in v for j,b,*_ in v)
            results.append(dict(pin=k,form=title,hits=sorted(v),pair=pair))
        for i in findall(s,'نصرت'):
            near=[j for p in ('سوال','جواب','سايل','پرسيد','پرسش','پاسخ')
                  for j in findall(s[max(0,i-150):i+156],p) if abs(j+max(0,i-150)-i)<=150]
            if near:questions.append([k,locate(row,i),i+1])
    print('pairs',[(v['pin'],v['form'])for v in results if v['pair']])
    print('questions',len(questions),Counter(v[0][:2]for v in questions))
    return dict(hits=results,questions=questions,counts=Counter(k[:2]for k in texts))


def best(spans):
    table=[]
    for h,(i,j,l) in enumerate(spans):
        top=(0,[])
        for t in range(h-1,-1,-1):
            x,y,d=spans[t]
            if 0<=i-x-d<=150 and 0<=j-y-d<=150 and table[t][0]>top[0]:top=table[t]
        table.append((top[0]+l,top[1]+[h]))
    return max(table,key=lambda z:z[0])[1]


def any_wide_chain(spans,size):
    """Check whether even a lower-scoring path can span half the target."""
    for i,(x,_,n) in enumerate(spans):
        dp={i:n}
        for j in range(i+1,len(spans)):
            p,q,d=spans[j]
            preds=[score for k,score in dp.items() if 0<=p-spans[k][0]-spans[k][2]<=150
                   and 0<=q-spans[k][1]-spans[k][2]<=150]
            if preds:
                dp[j]=max(preds)+d
                if dp[j]>=200 and 2*(p+d-x)>=size:return True
    return False


def parallel(texts):
    seeds=defaultdict(list)
    for k,(s,_) in texts.items():
        if k.startswith('AB'):continue
        for i in range(0,len(s)-40,40):seeds[s[i:i+41]].append((k,i))
    out=[]
    for m,(t,_) in texts.items():
        if not m.startswith('AB'):continue
        latest={}
        matches=defaultdict(list)
        for j in range(len(t)-40):
            g=t[j:j+41]
            if g not in seeds:continue
            for k,i in seeds[g]:
                if latest.get((k,i-j),0)>=j+41:continue
                s=texts[k][0]
                a=i
                while a>0 and a-i+j>0 and s[a-1]==t[a-i+j-1]:a-=1
                b=i+41
                while b<len(s) and b-i+j<len(t) and s[b]==t[b-i+j]:b+=1
                latest[k,i-j]=b-i+j
                if b-a>=80:matches[k].append((a,a-i+j,b-a))
        for k,arr in matches.items():
            spans=sorted(arr)
            size=len(texts[k][0])
            ids=best(spans)
            score=sum(spans[i][2]for i in ids)
            width=sum(spans[ids[-1]][::2])-spans[ids[0]][0]
            largest=max(d for i,j,d in spans)
            flag=largest*2>=size or (score>=200 and 2*width>=size)
            if not flag and score>=200:flag=any_wide_chain(spans,size)
            out.append(dict(source=k,other=m,source_size=size,other_size=len(t),matched=score,
                            width=width,longest=largest,flag=flag,selected=[i+1 for i in ids],
                            spans=[[i+1,j+1,l,locate(texts[k],i),locate(texts[m],j)] for i,j,l in spans]))
    out.sort(key=lambda z:(-z['matched'],z['source'],z['other']))
    print('parallels',len(out),sum(r['flag']for r in out),Counter(r['source'][:2]for r in out))
    return out


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('collection',type=Path)
    p.add_argument('--write',action='store_true')
    return p.parse_args()


if __name__=='__main__':
    a=cli()
    texts=prepare(a.collection)
    print('originals',len(texts),flush=True)
    output('probes.json',assess(texts),a.write)
    output('parallels.json',parallel(texts),a.write)
