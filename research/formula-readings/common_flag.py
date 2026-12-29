"""Find independent support or counterexamples at the shared alert.
python3 -B common_flag.py RAW PREP PAGE_SEEK OUT
"""
from page_words import load,locate,docs,letters,Path,sys,write
from clause import inspect,norm
from itertools import groupby

NEED={'BH08436','BH10527'}
terms={t:letters(z)for t,z in {
    'short':'على التوجه على ما',
    'prediction':'على التوجه اليك و',
    'work':'على التوجه اليك والعمل على ما',
    'steadfast':'على التوجه اليك والاستقامة على ما',
    'right':'على ما امرتهم به في كتابك',
    'left':'ان تؤيد عبادك على التوجه',
    'shared':'عبادك على التوجه',
    'preference':'عبادك على التوجه اليك و',
    'lead':'على التوجه',
    'opening':'لك الحمد يا الهي بما ماج بحر بيانك بين عبادك',
    'right_ext':'على ما امرتهم به',
    'double':'التوجه على ما',
    'around_loss':'في كل حين و حان اما تنصرني يا الهي بعد الذي',
    'lost':'حان اما تنصرني يا الهي بعد الذي تمسكت بذيل عطاياك اما'
}.items()}


def run(raw,prep,prog,out):
    qs=load(raw,NEED)
    both=load(raw,{'BH02402'})['BH02402']
    assert both.count(terms['shared'])==both.count(terms['right'])==1
    z=both.split(terms['shared'])[1].split(terms['right'])[0]
    assert z==letters('اليك و الانقطاع عن دونك و وفقهم على الامانة و الديانة و')
    assert terms['short'] in qs['BH08436']
    assert terms['lost'] in qs['BH10527']
    allvol=[];matches=[];hands=[]
    for v,doc in docs(prep):
        for a in locate(prog,doc,qs):
            allvol.append(dict(volume=v,**a))
        data=[s for p,j,s in doc]
        ix=[(p,j)for p,j,s in doc]
        for r in inspect(terms,str(v),data,ix):
            if r['kind']!='anchors':
                hands.append(dict(volume=v,kind=r['kind'],page=r['p'],paragraph=r['w'],
                                  last=r['endp'],end_paragraph=r['endw']))
    for h,lines in groupby((l for l in(raw/'forms.tsv').open()if l.strip()),key=lambda l:l.split()[0]):
        vals=[];loc=[]
        for s in lines:
            _,p,*w=s.split()
            for j,t in enumerate(w,1):
                a=norm(t)
                if a:vals.append(a);loc.append((int(p),j))
        matches.extend(r for r in inspect(terms,h,vals,loc)if r['kind']!='anchors')
    write(out/'page-flag-whole.csv',allvol)
    write(out/'page-flag-hands.csv',hands)
    write(out/'page-flag-other.csv',matches)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
