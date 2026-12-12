"""Catalogue two orders of a promise. See promise.md for earlier exposures."""
from expressions import *
def search(f,article=False):
    good={'خير','خيرا'}
    if article:good.update(('الخير','الخيرا'))
    rows=[]
    quote='انتم في التسع كل خير تدركون'.split()
    for k,m,b in records(f):
        for i,p in enumerate(paragraphs(b),1):
            w=normalize(p).split()
            for j in range(len(w)-2):
                a,v,c=w[j:j+3]
                def stripped(x):return x[1:] if x[0] in 'وفل' else x
                if stripped(a)=='كل' and stripped(v) in good and stripped(c)=='تدركون':order=0
                elif stripped(a)=='تدركون' and stripped(v)=='كل' and stripped(c) in good:order=1
                else:continue
                pre=w[max(0,j-12):j]
                hit=pre[-3:]+w[j:j+3]==quote
                flag=any(any(m in x for m in ('قال','قوله')) for x in pre)
                print(k,i,('!' if hit else ''),('Q' if flag else ''),' '.join(pre),'/',' '.join(w[j:j+3]))
                rows.append([k,i,j+1,order,hit,flag])
    return sorted(rows)
if __name__=='__main__':
    article='--article' in sys.argv
    d=search(Path(sys.argv[1]),article)
    p=HERE/('article.json' if article else 'promise.json')
    if '--create' in sys.argv:
        with p.open('x') as out:out.write(json.dumps(d,separators=(',',':'))+'\n')
    else:assert d==json.loads(p.read_text())
    print(Counter((k[:2],o,h,z) for k,i,j,o,h,z in d))
