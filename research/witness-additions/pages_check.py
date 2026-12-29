"""Verify coverage and, if requested, the 27 initial page sets and further image sources.

This checks identifiers, files and addressability. It can't authenticate a visual reading.
"""
from pathlib import Path
import csv
from hashlib import sha256
import sys
import re
from collections import Counter

HERE=Path(__file__).resolve().parent


def data(file):
    with (HERE/file).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def check(volumes=None, extra=None):
    ledger=data('pages.csv')
    fields=['site','pin','volume']
    assert len(ledger)==len({r['site'] for r in ledger})==104
    assert all(None not in r and all(v is not None for v in r.values()) for r in ledger)
    for first,second,last in zip(data('audit/sites.csv'),data('review.csv'),ledger,strict=True):
        assert all(first[k]==last[k] for k in fields)
        assert all(second[k]==last[k] for k in fields[:2])
        assert last['url'].endswith('#page='+last['frame'])
        assert all(last[x] for x in ['locus','category','note'])
        assert re.fullmatch(r'[a-f0-9]{64}',last['sha256'])
        if last['report']:
            assert (HERE/last['report']).is_file(), last['report']
        if second['study']:
            assert (HERE/second['study']).is_file(), second['study']
    sources = {}
    for r in ledger:
        sources.setdefault(f"inba{r['volume']}.pdf",set()).add((r['url'].split('#')[0], r['sha256']))
    assert all(len(v)==1 for v in sources.values()) and len(sources)==27
    print(len(ledger),'sites in',len(sources),'volumes')
    print(Counter(r['category'] for r in ledger))
    shorter=data('short-pages.csv')
    calls=data('shorter/calls.csv')
    primary=[r for r in shorter if r['verdict'] not in ('parallel','context')]
    assert len(calls)==len(primary)==6
    for a,b in zip(calls,primary,strict=True):
        assert all(a[k]==b[k] for k in ['call','pin','volume'])
        assert b['verdict'] in ('typed loss','marker')
    for b in shorter:
        assert b['pin']==calls[int(b['call'])-1]['pin']
        assert b['url'].endswith('#page='+b['frame'])
        assert re.fullmatch(r'[a-f0-9]{64}',b['sha256'])
    print(len(calls),'shorter sequence checks on',len(shorter),'pages')
    if volumes is None:
        return
    from pypdf import PdfReader
    sizes={}
    def verify(name,url,h,frame):
        if name not in sizes:
            file=volumes/name
            if not file.is_file() and extra:
                file=extra/name
            if not file.is_file() or sha256(file.read_bytes()).hexdigest()!=h:
                raise ValueError('Check local source '+name)
            total=len(PdfReader(str(file)).pages) if name.endswith('.pdf') else None
            sizes[name]=(url,h,total)
        u,s,n=sizes[name]
        assert (u,s)==(url,h)
        if n:
            assert all(1<=int(i)<=n for i in re.findall(r'\d+',frame)),(name,n,frame)
    for r in ledger+shorter:
        verify(f"inba{r['volume']}.pdf",r['url'].split('#')[0],r['sha256'],r['frame'])
    if extra:
        for file in ['list-sources.csv','margin-sources.csv']:
            for r in data(file):
                verify(r['filename'],r['url'],r['sha256'],r.get('frame',r.get('first_frame')))
    print('Files verified',len(sizes))


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
