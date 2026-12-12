"""Audit two readings of digits and the compounds beginning with qāʾim."""
from itertools import chain
letters='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
weights=list(chain(range(1,10),range(10,100,10),range(100,1000,100),[1000]))
assert len(letters)==len(weights)==28
values=dict(zip(letters,weights))
values.update({'ة':5,' ':0})
def digits(n):return sum(map(int,str(n)))
def counts(x,hamza=1):
    v=[hamza if c in 'ءئ' else values[c] for c in x]
    return sum(v),digits(sum(v)),sum(map(digits,v))
def answers():
    rows={x:counts('نقط'+x) for x in letters}
    for i in (1,2):
        print(i,[x for x,v in rows.items() if v[i]==19])
    both=[x for x,v in rows.items() if v[1:]==(19,19)]
    print('both',both)
    assert set(both)=={'م','ت'}
    for w in ('محمد','علي','حسن','حسين','جعفر','موسي','فاطمة','نور','نقطر','نقطه','نقطت','نقطم','محمد رسول الله','الرحمن','احد','واحد','قدر','القدر','هو','العالم','العليم','اعلم','عظيم','اعظم','مستمر','مستقر','فرض','ذكر'):
        a,b,c=counts(w)
        assert (c-b)%9==0 and c>=b
        print(w,a,b,c)
    for w,h in [('القائم',1),('القايم',1),('القائم',6)]:
        a=counts('القيوم')
        b=counts(w,h)
        print(w,h,a,b,'difference',tuple(i-j for i,j in zip(a,b)))
if __name__=='__main__':answers()
