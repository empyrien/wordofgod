"""Compare the explicitly labelled verse section in a saved Ocean of Lights page."""
import sys, json, argparse, re, html, hashlib
from pathlib import Path
sys.dont_write_bytecode = True
from orders import SERIES, HERE, clean


def compare(source):
    page = source.read_text(encoding='utf-8')
    body = re.sub('<script[\\s\\S]*?</script>|<style[\\s\\S]*?</style>', '', page)
    text = clean(html.unescape(re.sub('<[^>]+>', ' ', body)))
    x = text.split(clean('شأن الآيات'),1)[1].split(clean('تلك آيات قد نزلناها في عدد الواحدين'),1)[0]
    assert x.startswith(clean('بسم الله الاقدم الاقدم'))
    src = json.loads((HERE/'orders.json').read_text())['series']
    cuts = [x.index(clean(phrase)) for _,_,phrase,_ in SERIES]+[len(x)]
    table = []
    for idx,(_,_,phrase,_) in enumerate(SERIES):
        cols = x[cuts[idx]:cuts[idx+1]].split(clean(phrase))
        assert cols[0]=='' and all(cols[1:])
        a = src[idx]['tails']
        b = cols[1:]
        if idx==2:
            # Insert placeholders, not words, at the four predicted missing positions.
            for i in [7,10,32,33]:
                a.insert(i-1,None)
        assert len(a)==len(b)
        table.append(dict(series=idx+1,starts=len(b),
                     differences=[[n,u,v] for n,(u,v) in enumerate(zip(a,b),1) if u!=v],
                     segment_hash=hashlib.sha256(''.join(cols).encode()).hexdigest()))
    return table


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('page',type=Path)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    data = compare(args.page)
    raw = (json.dumps(data,indent=1,ensure_ascii=False,sort_keys=True)+'\n').encode()
    dest = HERE/'compare.json'
    if args.write:
        dest.write_bytes(raw)
    if dest.read_bytes()!=raw:
        raise ValueError('compare.json differs')
    for t in data:
        print(t['series'],t['starts'],[x[0] for x in t['differences']])
    print(len(raw),hashlib.sha256(raw).hexdigest())
