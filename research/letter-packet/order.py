"""Compare the sequence and the dual expression independently of excerpt matching.
python3 -B order.py BASE DOCS NEW_OUTPUT
"""
from packet import HOST,U,scan,Path,sys
from current import inv
from hashlib import sha256
import json
from bisect import bisect_right
from itertools import accumulate


def main(base,docs,out):
    raw=next(data for name,data in inv.contents(base,'original-d.tar') if name==HOST+'.txt')
    ps=[None]+[U.letters(p) for p in inv.paragraphs(raw)]
    full=''.join(ps[1:])
    assert len(full)==28331 and len(ps)==119
    words=next(w for v,w in scan.sources(docs) if v==42)
    text=''.join(w for w,p,n in words)
    offsets=list(accumulate(len(w) for w,p,n in words))
    loc=text.index(full[:120])
    end=text.index(full[-64:])+64
    assert text.count(full[:120])==text.count(full[-64:])==1
    short=text[loc:end]
    def page(i):return words[bisect_right(offsets,loc+i)][1]
    assert len(short)==20512
    # Locate both summaries by the same words after the dual.
    join=ps[107][:34]
    assert short.count(join)==1 and full.count(join)==1
    where=short.index(join)
    # The last word of p.193 is a catchword repeated at the head of p.194.
    assert short[where-42:where].endswith('الحمدللهنفسينعليهمابهاءاللهباشراقات')
    assert ps[106].endswith('انتهي') and 'نفسين' not in ''.join(ps[95:109])
    assert short[where-8:where]=='باشراقات' and page(where-8)==193 and page(where)==194
    assert ps[107].startswith('باشراقات')
    # Search the whole local passage. Names are anchors, not identities.
    rows=[]
    for name,long,keys in [
        ('First notice',95,['هاديخان','هادخا']),
        ('Husayn',99,['حاجيملاحسين']*2),
        ('Ahmad',103,['ميرزااحمد']*2),
        ('Two people',None,['نفسينعليهما']*2),
        ('Shared clause',107,[join]*2),
        ('Husayn',108,['حاجيملاحسين']*2)]:
        if long is not None:assert keys[0] in ps[long]
        i=short.find(keys[1], max(0,where-500),where+700)
        if long==99:
            assert i>where
            i=-1
        else:assert i>=0
        rows.append([name,long or '',i if i>=0 else '',page(i) if i>=0 else ''])
    assert [i for _,n,i,p in rows if i!='']==sorted(i for _,n,i,p in rows if i!='')
    assert short[where-500:where+700].count('حاجيملاحسين')==1
    assert 'ارسالشد' in ps[108] and 'ارسالشد' in short[where:where+700]
    assert 'درورقتيمخصوص' in short
    a=full.index(ps[4][-38:])+38
    i=short.index(ps[4][-38:])+38
    j=short.index(ps[5][:47])
    assert full[a:a+47]==short[j:j+47] and j-i==150
    assert short[i-12:i].endswith('العليمالحكيم') and short[j-12:j]==short[i-12:i]
    data=dict(record_sha256=sha256(raw).hexdigest(),full_length=len(full),source_length=len(short),
              source_start=loc,source_stop=end,first_page=page(0),last_page=page(len(short)-1),
              prayer_extra_letters=j-i,join_letters=len(join),first_page_of_join=page(where),
              last_page_of_join=page(where+len(join)-1))
    print(data)
    out.mkdir()
    U.write(out,'order.csv','anchor para offset page',rows)
    (out/'order.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    if not __debug__:raise ValueError('Run without -O')
    main(*(Path(x) for x in sys.argv[1:]))
