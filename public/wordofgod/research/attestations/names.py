"""Check the proposed Qazvin family connection. Use pypdf 6.21.4 for the history."""
from quotations import *
from difflib import SequenceMatcher
from excerpts import PORTIONS
SURNAMES=['علی زرگر','حسن زرگر','عبدالله بهاج','میرزا عبدالله قزوینی','بهاج قزوینی','بهاج زرگر']


def identify(rows):
    labels=defaultdict(list)
    for k,i,p in rows:
        s=clean(p)
        for w in SURNAMES:
            if clean(w)in s:labels[w].append([k,i])
        # Deliberately overinclusive. Many false positive matches across words.
        for a,b in [('بهاج','زرگر'),('بهاج','قزوین'),('عبدالله','زرگر')]:
            if clean(a)in s and clean(b)in s:labels[a+' + '+b].append([k,i])
    return labels


def histories(folder):
    from pypdf import PdfReader
    for num in (5,6,8):
        f=folder/('zh%d.pdf'%num)
        for i,p in enumerate(PdfReader(f).pages,1):
            t=p.extract_text()
            yield 'V'+str(num),i,t
            if num==6:yield 'V6-reversed',i,clean(t)[::-1]


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('collection',type=Path)
    cli.add_argument('histories',type=Path)
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    tables=list(histories(args.histories))
    # Volume VI has inconsistent reading order. Even the names can cross line breaks.
    zargar=[[k,i]for k,i,p in tables if 'زرگر'in clean(p)]
    letters=dict(load(args.collection,['AB00005']))['AB00005']
    case=''.join(clean(t)for k,i,t in tables if k=='V5'and 157<=i<=166)
    checks={}
    for key,(l,r) in PORTIONS.items():
        section=clean(''.join(letters[l-1:r]))
        if key=='letter':section=section.split(clean('مهر محمد علي'))[0]
        x,y,n=SequenceMatcher(None,section,case,autojunk=False).find_longest_match(0,len(section),0,len(case))
        checks[key]=[x+1,y+1,n]
    result=dict(zargar=zargar,case=checks,originals=identify((k,i,p)for k,pars in load(args.collection)for i,p in enumerate(pars,1)),
                histories=identify(tables))
    print(result)
    output('names.json',result,args.write)
