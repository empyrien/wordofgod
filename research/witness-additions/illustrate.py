"""Rebuild or check the compact data in pages.html from local study tables.
python3 -B research/witness-additions/illustrate.py [--write]
"""
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def build():
    frames={}
    for r in rows('frames.csv'):
        if r['source'] in ('INBA36','Princeton22','Columbia','Princeton23'):
            frames.setdefault(r['source'],{})[r['frame']]=r['url']
    starts={}
    ranks=rows('hidden/ranks.csv')
    for name in ['INBA36','Princeton22','Columbia']:
        order=sorted((int(r[name]),int(r['item'])) for r in ranks if r[name])
        locations=[r for r in rows('starts.csv') if r['witness']==name]
        assert [i for k,i in order]==[int(r['item']) for r in locations]
        assert [k for k,i in order]==list(range(1,len(order)+1))
        starts[name]=[[int(r['item']),int(r['frame']),r['leaf'],r['line']] for r in locations]
        assert all((not r['line'] or int(r['line'])>0) and
                   (name=='INBA36' or r['frame'] in frames[name]) for r in locations)
    pr=rows('hidden/forecasts.csv')
    assert sum(r['exact']=='1' and r['interior']=='1' for r in pr)==55
    a=rows('packet/units.csv')
    blocks={}
    for name in ['19','41','PI']:
        blocks[name]=[[int(r['item']),int(r['first'])] for r in a if r['source']==name]
    q=rows('counsel-cuts.csv')
    p=rows('counsel-hand.csv')
    assert [r['unit'] for r in q]==[str(i+1) for i in range(31)]
    orders=[int(r['unit']) for r in p]
    assert len(orders)==30 and sorted(set(orders))==[i for i in range(1,32) if i not in (9,10)]
    ladder=[r for r in rows('ladder-hands.csv') if r['transition']!='n/a']
    after=next(r for r in rows('../after-nineteen/stream/coordinates.csv') if r['work']=='BB00008')
    hit=[int(s) for s in after['one_based_words'].split()[24:40]]
    persian={r['witness']:[int(x[1:]) for x in r['order'].split() if x.startswith('P')]
             for r in rows('hidden/persian-order.csv') if r['witness'] in ('INBA36','Columbia')}
    return dict(starts=starts,frames=frames,blocks=blocks,persian=persian,hit=hit,
                units=[[int(r['paragraph']),r['cue']] for r in q],
                ordered=[[int(r['unit']),int(r['page']),int(r['line'])] for r in p],
                ladder=[[r['witness'],r['formula'],r['fire'],r['air'],r['water'],r['earth'],r['url']]
                        for r in ladder])


def main():
    file=HERE/'pages.html'
    text=file.read_text()
    begin='<script type="application/json" id="readings">'
    before,part=text.split(begin)
    old,after=part.split('</script>',1)
    new=json.dumps(build(),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    if sys.argv[1:]==['--write']:
        file.write_text(before+begin+new+'</script>'+after)
    elif old!=new:raise SystemExit('Data in pages.html differ. Inspect or use --write.')
    else:print('Page data agree with the source tables.')


if __name__=='__main__':main()
