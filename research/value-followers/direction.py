"""Directed adjacent words with shrinkage toward observed class order.

Independent fallback by Codex if the requested external implementation has
not returned. No language labels, numerical values, directions of extracted
pairs or test results enter training. Input is normalized words in paragraphs.
"""
from collections import Counter
from functools import cache
from itertools import pairwise

def make_direction(paragraphs):
    if not isinstance(paragraphs,list):paragraphs=list(paragraphs)
    unigram=Counter(w for line in paragraphs for w in line.split())
    @cache
    def classes(w):
        # Group 1 isolates common function words. The rest go by first/last affix.
        a=w[:2] if w.startswith(('ال','با','لا','مي','به','در','بر','وا')) else w[:1] if w[:1]in 'وبيفاتم' else ''
        b=w[-2:] if w.endswith(('ان','ين','ها','ون','ات','هم','كم','ند','نا','ست','ية')) else w[-1:] if w[-1:]in 'يهتاة' else ''
        k=w if unigram.get(w,0)>=128 else (a,b)
        return (k,(a,min(len(w),6)),(b,min(len(w),6)))
    whole=Counter()
    by=[Counter()for _ in range(3)]
    for line in paragraphs:
        row=line.split()
        whole.update(pairwise(row))
        forms=list(map(classes,row))
        for j in range(3):by[j].update(pairwise(q[j]for q in forms))
    # Precompute shrunk conditional imbalance on coarse classes.
    def tilt(table):
        out={}
        for a,b in table:
            i=table[a,b];j=table[b,a]
            t=(i-j)/(i+j+8)
            out[a,b]=t
            out[b,a]=-t
        return out
    c0,c1,c2=map(tilt,by)
    def d(x,y):
        if x==y:return 0.
        a,b,c=classes(x)
        e,f,g=classes(y)
        coarse=(2*c0.get((a,e),0.)+c1.get((b,f),0.)+c2.get((c,g),0.))*.25
        u=whole.get((x,y),0);v=whole.get((y,x),0)
        return (u-v+3*coarse)/(u+v+3)
    return d

if __name__=='__main__':
    d=make_direction(['واحد اثنان ثلاثة']*4+['اثنان واحد'])
    assert d('واحد','اثنان')>0
    assert d('واحد','اثنان')==-d('اثنان','واحد')
    assert d('مجهول','مجهول')==0
