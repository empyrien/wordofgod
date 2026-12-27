"""Sensitivity of an existing quotation to a witnessed change of order.
python3 -B parallel_variant.py RAW OUT
Change the one slot only. No other letters in this witness are supplied as targets.
"""
import sys
from parallel_read import read, write, Model, score, books, conditional, pc, normalize, Path


def main(raw,out):
    data,_=books(raw)
    model=Model(data)
    catalog=read(out/'parallel-scores.csv')
    old=next(t for t in catalog if t['tag']=='BB00128.14.actual.1')
    duplicate=next(t for t in catalog if t['tag']=='BB00014.196.actual.1')
    n=len(catalog)
    words=next(l.split()[2:] for l in (raw/'forms.tsv').open() if l.startswith('BB00128\t14\t'))
    assert normalize(words[141])=='المهيمن' and normalize(words[142]).startswith('المنش')
    cases=[
        ('base',None,None),
        ('Princeton',143,'والبارئ'),
        ('Berlin-ya',144,'البارى'),
        ('Berlin-dal',144,'الباد'),
    ]
    rows=[]
    for label,at,word in cases:
        v=words.copy()
        if at is not None:v.insert(at-1,word)
        w=list(map(normalize,v))
        [(rule,run)]=[(name,run) for name,run in pc.carrier([w]) if run[0][1]==127]
        assert rule=='al-X | every 1: X'
        z=''.join(w[i][j] for p,i,j in run)
        last=''.join(w[i][-1] for p,i,j in run)
        a=score(model,'actual',old['tag'],'unknown',z,n)
        if label=='base':assert all(str(value)==old[key] for key,value in a.items())
        if label=='Princeton':assert a['sha256']==duplicate['sha256']
        k=a['cut']
        for part,t,f in [('start',z[:k],last[:k]),('last',z[k:],last[k:])]:
            p,count=conditional(model,t,f,old['tag']+part)
            a[part+'_conditional']=p
            a[part+'_orders']=count
        a['powered']=int(a['start_orders']>=20*n and a['last_orders']>=100)
        a['passed']=int(a['pass_both'] and a['powered'] and a['start_conditional']<=.05/n
                        and a['last_conditional']<=.01)
        rows.append(dict(reading=label,before=at or '',word=word or '',initials=z,**a))
        print(label,z,*(a[k]for k in ('start_p','last_p','start_conditional','last_conditional',
                                    'start_orders','last_orders','passed')))
    write(out/'parallel-variant.csv',rows)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
