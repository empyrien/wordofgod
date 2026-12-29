"""Find candidate hidden alif expressions and possible counts. Coordinates only.
python3 -B alif.py RAW OUT PRIVATE_CONTEXTS
"""
import sys,re,json
from pathlib import Path
from itertools import groupby
from collections import Counter
from gather_sites import HERE,letters,write


def norm(s):return letters(s).replace('ة','ه')


PREFIXES=('','و','ف','ب','ك','ل','ال','وال','فال','بال','كال','لل','وب','ول','وبال','ولل','فبال','فلل')
ALIF=re.compile('(?:[وف]?(?:[كبل]?ال|لل|[كبل])?)الف(?:ا|ه|ها|ي|ين|ان|ات|يه)?$')
VEIL=re.compile('غيب|خفي|مخفي|مستتر|مكنون|محذوف|مضمر')
COUNT=re.compile('عدد|يعد$|تعد$|لايعد|احتس[اب]|شمار|محسوب|حساب|يحسب|تحسب|يدخل|داخل|محصي|يحصي|اول$|واحد$|نخست')
NUM={
 2:'اثنان اثنين اثنا اثني ثنتان ثنتين اثنتان اثنتين اثنتا اثنتي دو',
 3:'ثلاث ثلاثه ثلث ثلثه سه',
 4:'اربع اربعه چهار',
 5:'خمس خمسه پنج',
 6:'ست سته شش',
 7:'سبع سبعه هفت',
 8:'ثمان ثماني ثمانيه ثمانيا هشت',
 9:'تسع تسعه نه',
 10:'عشر عشره ده',
 11:'احدعشر احديعشره يازده',
 12:'اثناعشر اثنيعشر اثنتاعشره اثنتيعشره دوازده',
 13:'ثلاثهعشر ثلاثعشره ثلثهعشر ثلثعشره سيزده',
 14:'اربعهعشر اربععشره چهارده',
 15:'خمسهعشر خمسعشره پانزده پنزده',
 16:'ستهعشر ستعشره شانزده',
 17:'سبعهعشر سبععشره هفده',
 18:'ثمانيهعشر ثمانيعشره ثمانعشره هجده هيجده',
 19:'تسعهعشر تسععشره نوزده'
}
LEX={p+s:n for n,t in NUM.items() for s in t.split() for p in PREFIXES}
LEX.update({p+w:1 for p in PREFIXES for w in ('احد','احدي')})
TEN={p+s for p in ('','ال') for s in ('عشر','عشره')}


def find_numbers(seq,x,y):
    j=x
    while j<y:
        n=LEX.get(seq[j],0)
        if 0<n<=9 and j+1<y and seq[j+1] in TEN:
            yield j,n+10
            j+=2
        else:
            if n>=2:yield j,n
            j+=1


def sources(raw):
    with (raw/'forms.tsv').open(encoding='utf8') as f:
        rows=(s.split() for s in f if s[:2] in ('BB','BH'))
        for h,g in groupby(rows,key=lambda r:r[0]):
            yield h,[(int(n),i,s) for _,n,*ws in g for i,s in enumerate(ws,1)]


def hits(words):
    seq=[norm(w[-1]) for w in words]
    for i,a in enumerate(seq):
        if not ALIF.fullmatch(a):continue
        near=[j for j in range(max(i-3,0),min(i+4,len(seq))) if j!=i and VEIL.search(seq[j])]
        if not near:continue
        x,y=max(0,i-180),min(len(seq),i+181)
        nums=list(find_numbers(seq,x,y))
        qualifiers=[j for j in range(x,y) if COUNT.search(seq[j])]
        yield i,near,nums,qualifiers,x,y


def positions(ix):return ' '.join(str(j+1) for j in ix)


def main(raw,out,private):
    out.mkdir(exist_ok=True)
    rows=[]
    total=Counter()
    with private.open('w',encoding='utf8') as f:
        for h,w in sources(raw):
            total[h[:2]]+=1
            for i,near,nums,c,x,y in hits(w):
                p,n,_=w[i]
                tag='seen' if h in ('BB00032','BB00054') else h[:2]
                s=dict(id=len(rows)+1,author=tag,pin=h,paragraph=p,word=n,position=i+1,clues=positions(near),
                       cardinals=positions([j for j,k in nums]),values=' '.join(str(k) for j,k in nums),count_terms=positions(c))
                rows.append(s)
                print(s['id'],h,p,n,' '.join(t for nn,ii,t in w[max(i-6,0):i+7]),'|',
                      ' '.join(str(k)+'-'+w[j][2] for j,k in nums),file=f)
                print(' '.join(t for nn,ii,t in w[x:y]),'\n',file=f)
    write(out/'clues.csv',' '.join(rows[0]),rows)
    tally={}
    for tag in ('BB','BH','seen'):
        g=[r for r in rows if r['author']==tag]
        j=[r for r in g if r['values']]
        tally[tag]=dict(records=len(set(r['pin'] for r in g)),rows=len(g),
                        with_numbers=len(j),number_records=len(set(r['pin'] for r in j)),
                        with_count_terms=sum(bool(r['count_terms']) for r in g))
    stats=dict(scanned=total,screen=tally)
    (out/'counts.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
