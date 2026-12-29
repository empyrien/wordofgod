"""Recalculate headlines from public numeric rows, with only the Python standard library."""
import csv,math,statistics,sys
from pathlib import Path

def records(d,name):
    with (d/(name+'.csv')).open()as f:
        return list(csv.DictReader(f))

def test(d):
    cal=records(d,'calibration')
    assert [r['language']for r in cal]==['ar','fa']
    for r in cal:
        for z in ['real','shuffled']:
            a,b,c=[int(r[z+'_'+k])for k in ('forward','ties','reverse')]
            assert a+b+c==int(r['held_words'])-int(r['held_paragraphs'])
            assert round(a/(a+c),6)==float(r[z+'_share'])
        assert float(r['real_share'])>=.60 and float(r['shuffled_share'])<=.55
    proposals=records(d,'nominated')
    trials=records(d,'sensitivity')
    totals=records(d,'power')
    audit=records(d,'audit')
    transfer=records(d,'transfer')
    assert (len(proposals),len(trials),len(totals),len(audit),len(transfer))==(4000,1200,12,364,4)
    for r in transfer:
        lang,case=r['language'],r['condition']
        v=[x for x in proposals if (x['language'],x['condition'])==(lang,case)]
        assert list(map(lambda x:int(x['assignment']),v))==list(range(1000))
        for name in ('discover','transfer','min_after_drop'):assert v[0][name]==r[name]
        values=[int(x['values'])for x in v]
        assert int(r['eligible'])==values[0] and float(r['median_count'])==statistics.median(values)
        assert int(r['coverage_rank'])==sum(x>=values[0]for x in values)
        assert v[0]['chosen']==r['number']
        sides=['BB-ar','BH-ar']if lang=='ar'else['BH-fa-0','BH-fa-1']
        a,b=[[x for x in audit if x['side']==s]for s in sides]
        assert len(a)==len(b)==values[0]
        top=max(a,key=lambda x:(float(x['statistic']),-int(x['number'])))
        assert top['number']==r['number']
        true,=[x for x in b if x['number']==r['number']]
        x=float(r['transfer'])
        assert abs(x-float(true['statistic']))<1e-10 and abs(float(r['min_after_drop'])-float(true['low']))<1e-10
        tail=sum(float(t['transfer'])>=x for t in v)
        assert int(r['rank'])==tail and float(r['p'])==tail/1000 and int(r['out_of'])==1000
        assert tail>5 and r['passes_rank_and_sign']=='0'
        for plant in ('all','quarter','scramble'):
            filt=lambda x:(x['language'],x['reference'],x['plant'])==(lang,case,plant)
            z,=filter(filt,totals)
            runs=list(filter(filt,trials))
            assert sorted(int(y['trial'])for y in runs)==list(range(1,101))
            for t in runs:
                i=int(t['trial'])
                assert t['competing']==v[i]['values']
                if t['unavailable_length']:
                    assert not t['rank'] and not t['success']
                    continue
                # Transfer scores in the sensitivity table are rounded to eight places.
                def rank(cut):
                    return 1+sum(j!=i and float(q['transfer'])>=cut for j,q in enumerate(v))
                b=float(t['transfer'])
                assert rank(b+5.1e-9)<=int(t['rank'])<=rank(b-5.1e-9)
                valid=t['selected']=='1' and min(b,float(t['discover']),float(t['minimum']))>0 and int(t['rank'])<=5
                assert int(t['success'])==valid
            absent=sum(bool(t['unavailable_length']) for t in runs)
            passed=sum(t['success']=='1' for t in runs)
            assert absent==int(z['unavailable']) and passed==int(z['passed'])
            assert sum(t['selected']=='1'for t in runs)==int(z['selected'])
            if plant=='all':assert 94<=passed<=100
            if plant=='quarter':assert 5<=passed<=13
            if plant=='scramble':assert passed<=1 and passed+absent<=2
    spec=records(d,'specific')
    assert len(spec)==6
    for r in spec:
        assert float(r['p'])==int(r['rank'])/5000>.01/3 and r['passes']=='0'
    print(d,'4000 selections, 1200 control conditions and 6 fixed-value tests OK')

def main(d):
    dirs={'primary':d,'replica':d/'replica'}
    for sub in dirs.values():test(sub)
    checks=records(d,'cross')
    assert len(checks)==8
    for r in checks:
        a,b=[x for x in records(dirs[r['scored_by']],'audit')
             if x['language']==r['language']and x['number']==r['number']]
        for x,i,j in ((a,'statistic','first'),(b,'statistic','test'),(b,'low','drop')):
            assert round(float(x[i]),8)==float(r[j])
        assert float(r['drop'])<=0
    print('Cross-checks OK')

if __name__=='__main__':
    main(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).parent/'data')
