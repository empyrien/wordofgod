"""Show all nine eligible records, including why five were omitted.

The copy rule is local to the test. It does not adjudicate textual descent.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path
import study as s


def coverage(raw):
    with (raw/'records.csv').open() as f:
        pins={r['pin'] for r in csv.DictReader(f)
              if r['pin']==r['family'] and r['panel'] in s.PANELS
              and (int(r['split'])!=s.RESERVED_SPLIT or r['pin'] in s.EXCLUDED)}
    texts,repeated=s.load(raw/'forms.tsv',pins)
    used=defaultdict(set)
    for pin in sorted(s.EXCLUDED & set(texts)):
        search=[s.search_form(w) for w in s.flatten(texts[pin])[0]]
        for run in s.word_runs(search,0,len(search)):
            used[run].add(pin)
    for pin in sorted((set(texts)-s.EXCLUDED-repeated),key=s.draw_key):
        words,places=s.flatten(texts[pin])
        search=[s.search_form(w) for w in words]
        best=s.best_passage(search,places)
        if not best:
            continue
        periods,length=best
        a,b,_=periods[0]
        matches=[run for run in s.alternations(search,places)
                 if len(run)==length and periods[0] in run]
        assert len(matches)==1
        full=matches[0]
        assert all(r[2]==t[0] for r,t in zip(full,full[1:]))
        runs=s.word_runs(search,a,periods[-1][2])
        overlap=set().union(*(used[r] for r in runs))
        if not overlap:
            for r in runs:
                used[r].add(pin)
        i=full[0][0]
        j=full[-1][2]
        yield [pin,length,full.index(periods[0])+1,
               *places[i],*places[j],i+1,j+1,len(words),
               ' '.join(search[a:a+2]),' '.join(search[b:b+2]),
               sum(search[q:q+2]==search[a:a+2] for q in range(len(search)-1)),
               sum(search[q:q+2]==search[b:b+2] for q in range(len(search)-1)),
               ' '.join(sorted(overlap)) or '-']


if __name__=='__main__':
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow("pin complete_intervals sample_first first_paragraph first_word terminal_paragraph terminal_word first_global terminal_global words left right left_count right_count shares_12_with".split())
    w.writerows(coverage(Path(sys.argv[1])))
