"""Check ranks, recovery, panel decisions and the position audit without local originals."""
import math,csv
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent/'data'
def rows(name):
    with (D/(name+'.csv')).open()as f:return list(csv.DictReader(f))
def value(r,n):
    return max(int(r['ar']),int(r['fa']))/1e6/math.sqrt(n)
def eq(a,b):return abs(float(a)-float(b))<=1e-10

def check(method):
    def read(k):return rows(method+'/'+k)
    for r in read('calibration'):
        items=[x for x in read('contrast')if x['language']==r['language']and x['reader']==r['reader']]
        assert len(items)==int(r['n'])==1000
        for tag in ('stride','shuffle'):
            yes=sum(int(x['original'])>int(x[tag])for x in items)
            assert yes==int(r['beats_'+tag])>=800
            assert sum(int(x['original'])==int(x[tag])for x in items)==int(r['ties_'+tag])
    selected=read('selected')
    pubs=read('maxima')
    assert len(selected)==15 and len(pubs)==4000
    for r in read('test'):
        tag=r['family']
        mx=[x for x in pubs if x['family']==tag]
        assert [int(x['map']) for x in mx]==list(range(2000))
        scores=[]
        for t in mx:
            n=int(t['qualified'])
            assert 12<=n<=15
            q=value(t,n);assert eq(q,t['score'])
            scores.append(q)
        assert eq(r['best'],scores[0])
        rank=sum(x>=scores[0]-1e-12 for x in scores)
        assert rank==int(r['rank'])>20 and int(r['passes'])==0 and eq(rank/2000,r['p'])
        for z in selected:
            if z['family']==tag and z['rank']=='1':
                assert all(z[k]==v for k,v in mx[int(z['map'])].items())
        supplied=[t for t in read('supplied')if t['reference']==tag]
        assert len(supplied)==600
        for t in supplied:
            trial=int(t['trial'])
            q=value(t,int(t['mask']).bit_count())
            assert eq(t['score'],q) and eq(t['best_unchanged'],scores[trial])
            rank=1+sum(x>=q-1e-12 for j,x in enumerate(scores)if j!=trial)
            win=q>scores[trial]+1e-12
            assert int(t['rank'])==rank and int(t['won'])==win
            assert int(t['passed'])==int(q>0 and win and rank<=20)
        for t in read('recovery'):
            if t['reference']!=tag:continue
            subset=[x for x in supplied if x['language']==t['language']and x['condition']==t['condition']]
            assert sorted(int(x['trial'])for x in subset)==list(range(1,101))
            for col in ['won','passed']:assert sum(int(x[col])for x in subset)==int(t[col])
            assert (int(t['passed'])<80 and t['valid']=='0') if t['condition']=='prose' else (int(t['passed'])==0 and t['valid']=='1')
    return [r for r in selected if r['map']=='0']

def main():
    sizes=[t for t in rows('sizes')if t['side']=='BH']
    assert sum(int(t['positions'])for t in sizes)==4273084
    assert sum(int(t['works'])for t in sizes)==11414
    for r in rows('exposures'):
        k=r['comparison'];counts=rows(k+'-counts')
        assert len({t['sha256']for t in rows('maps')if t['family']==k})==len(counts)==2000
        assert int(counts[0]['windows'])==int(r['observed'])==3014 and int(counts[0]['works'])==114
        assert sum(int(t['windows'])for t in counts)==int(r['windows'])
    leaders=check('primary');check('second')
    cards=rows('cards')
    assert Counter(r['condition']for r in cards)==dict.fromkeys(('selected','shuffle','stride','intact','words','letters'),5)
    for t in ['16','24']:
        votes=rows('votes-'+t)
        by={r['id']:r for r in votes}
        assert len(votes)==len(by)==30 and set(by)=={r['t'+t]for r in cards}
        assert len({r['sha'+t]for r in cards})==30
        for r in cards:
            v=by[r['t'+t]]
            assert v['Claude_Code']==v['Codex']==('Y'if r['condition']=='intact'else 'N')
            assert v['codex_note'].strip()and v['claude_note'].strip()
    for j,r in enumerate(leaders,1):
        cards_for_group={z['condition']:list(map(int,z['global_indices'].split()))for z in cards if int(z['group'])==j}
        orig=cards_for_group['selected']
        for n in [16,24]:assert sorted(orig[:n])==sorted(cards_for_group['shuffle'][:n])
        for k,d in [('stride',2),('intact',1)]:
            x=cards_for_group[k]
            assert x==[x[0]+i*d for i in range(24)]and set(x).isdisjoint(orig)
        z=[h for h in rows('positions')if h['work']==r['work']]
        assert len(z)==24 and sum(int(h['scored'])for h in z)==int(r['qualified'])
        assert orig==[int(h['word'])-int(r['start'])+orig[0]-1 for h in z]
    assert [int(r['initial_same'])for r in rows('marks-leaders')]==[20,24,24,24,24]
    assert [r['shared']for r in rows('marks')]==['2842','2842','2796','2796']
    assert sum(int(r['selected'])for r in rows('sarraj-places'))==24
    assert Counter(r['source']for r in rows('sarraj'))=={'PI':24,'BRL':24,'35':25,'73':25}
    print('Both models, 8,000 maxima, 2,400 supplied sequences, 120 judgments and four Sarráj streams checked.')
if __name__=='__main__':main()
