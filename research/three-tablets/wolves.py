"""Locate the two images, without using catalogue recipients for retrieval.
python3 -B wolves.py RAW OUTPUT [PRIVATE_NOTES]
"""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from pathlib import Path
import re
import sys

from descriptions import records
from context import fold,write

PFX='[وف]?(?:[بلك]?(?:ال)?|لل)'
# Overinclusive screens. For example, some letters are books, رسل may refer to
# Messengers of God, and منفق / انفاق should not by themselves indicate hypocrisy.
TAG={
    'wood':'(?:ايك|غيض[هة]|غياض|اجام|اجمه|احراش|حرج|غاب[هة]|غابات|بيش[هة]|جنگل|نيستان)',
    'hypocrisy':'(?:منافق|نفاق)',
    'satan':'شيط[ا]?ن|شياطين|ابليس|اهريمن',
    'forms':'(?:مختلف|متعدد|شتي|منقلب|گوناگون|متنوع|رنگارنگ|صور|هيكل|هياكل|شكل|اشكال|لباس|قالب|چهر|تمثل|اشباح|متبدل)',
    'note':'(?:رقع[هة]|رقاع|رقيعه|[هك]رقع|مكاتيب|اوراق|صحيف[هة]|صحايف|الواح|اللوح|مكتوب)',
    'courier':'(?:قاصد|پيك|فرستاد[هة]|رسول|مرسل|رسل|حامل|مبلغ|ساعي|بريد)',
    'letter':'(?:رسال[هة]|رسايل|مراسلات|مكاتيب|مكتوب|كتاب|نام[هة]|الواح|اللوح)',
    'future':'^(?:[وف]?سوف|[وف]?س[تي]|[وف]?ل[تي]ظهر|.*خواه|.*بزودي|.*زودست|.*عنقريب|.*بزود)',
}
# Arabic spellings after
# folding: ذئب → ذيب, ذئاب → ذياب, ذآب → ذاب.
TAG['wolf']='^'+PFX+'(?:ذيب|ذياب|ذءب|ذءاب|ذيبان|ذاب|اذيب|اذاب|گرگ)(?:[اهكي]|هم|ها|ان|اني|هاي)?$'
RX={k:re.compile(s) for k,s in TAG.items()}
ALL=re.compile('|'.join('(?:'+r+')' for r in TAG.values()))
DISPATCH=('note','courier','letter')


def occurrences(t):
    labels=defaultdict(list)
    for i,(_,_,s) in enumerate(t):
        if ALL.search(s):
            for k,rx in RX.items():
                if rx.search(s):labels[k].append(i)
    return labels


def within(a,i,n):
    return a[bisect_left(a,i-n):bisect_right(a,i+n)]


def invitations(o):
    for key,rad in [('wolf',60),('satan',100)]:
        for i in o[key]:
            env={k:within(o[k],i,rad) for k in TAG}
            if key=='wolf':
                broad=bool(env['hypocrisy'])
                spans=[(min(i,j,k),max(i,j,k)) for j in env['hypocrisy'] for k in env['wood']
                       if max(i,j,k)-min(i,j,k)<=rad]
            else:
                deliveries={(k,j) for k in DISPATCH for j in env[k]}
                pairs={(min(j,k),max(j,k)) for a,j in deliveries for b,k in deliveries if a!=b and j!=k}
                broad=bool(env['forms'] and pairs)
                spans=[(min(i,j,l),max(i,k,l)) for j,k in pairs for l in env['forms']
                       if max(i,k,l)-min(i,j,l)<=rad]
            if broad:
                lo,hi=min(spans,key=lambda s:(s[1]-s[0],s)) if spans else (None,None)
                yield i,key,env,lo,hi


def fixture():
    def cases(t):
        return list(invitations(occurrences([(1,i,fold(s)) for i,s in enumerate(t.split())])))
    assert len(cases('ستخرج الذئاب من ايكات النفاق'))==1
    assert len(cases('شيطان بصور مختلفه رقاع قاصدين رسائل'))==1
    assert not cases('شيطان بصور مختلفه مكاتيب')
    assert not cases('گرگ بجنگل آمد')
    assert len(cases('از بيشه نفاق گرگان برخيزند'))==1


def main(raw,out,private=None):
    fixture()
    records_seen=Counter()
    rows=[]
    joined=[]
    counts=Counter()
    f=private.open('w') if private else None
    for h,words in records(raw):
        records_seen[h[:2]]+=1
        o=occurrences(words)
        counts.update({'wolf':len(o['wolf']),'satan':len(o['satan'])})
        group=defaultdict(list)
        for i,kind,env,a,b in invitations(o):
            k=len(rows)+1
            p,t,_=words[i]
            group[kind].append((i,k,p,a,b))
            rows.append(dict(row=k,id=h,paragraph=p,word=t,position=i+1,anchor=kind,
                             tight=int(a is not None),width=b-a if a is not None else '',
                             same_para=int(words[a][0]==words[b][0]) if a is not None else '',
                             **{name:len(v) for name,v in env.items()}))
            if f:
                rad=60 if kind=='wolf' else 100
                u,v=(a,b) if a is not None else (i-rad,i+rad)
                print(k,h,p,t,kind,' '.join(w for _,_,w in words[max(0,u-22):v+23]),file=f)
        for i,k,p,a,b in group['wolf']:
            for j,l,q,c,d in group['satan']:
                both=a is not None and c is not None
                joined.append(dict(id=h,wolf=k,satan=l,distance=abs(i-j),
                                   anchor_paragraph=int(p==q),both=int(both),
                                   joint_span=max(b,d)-min(a,c) if both else '',
                                   one_paragraph=int(words[min(a,c)][0]==words[max(b,d)][0]) if both else ''))
    out.mkdir(parents=True,exist_ok=True)
    write(out/'warnings.csv','row id paragraph word position anchor tight width same_para '+' '.join(TAG),rows)
    write(out/'together.csv','id wolf satan distance anchor_paragraph both joint_span one_paragraph',joined)
    if f:f.close()
    print(records_seen,counts)
    print(Counter((r['anchor'],r['tight']) for r in rows))
    print('Joint records',len(set(r['id'] for r in joined)))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
