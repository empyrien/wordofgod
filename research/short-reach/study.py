"""Which natural whole-word sequences can reach inside a short passage?

Usage: python3 -B study.py RAW OUT

Supply-side study of the number-reading instruction set.  For every twelve-word
window in the Bab and Baha'u'llah panels it measures the "reach" (the sum of the
twelve cached written values, i.e. the twelfth cumulative position that has to fit
inside a destination paragraph) and the window's composition by folded word length.
It then reports how the opportunity to move inside a short passage depends on the
number of very short words, controlling for them with a required count of natural
whole words.

Reads RAW/records.csv, RAW/records.tsv, RAW/forms-index.tsv.  The written forms
(RAW/forms.tsv) are not opened.  No reader judgment is used, no destination is chosen
to make a reading, no cached value is recomputed or altered, and nothing in OUT
contains source words.  See short-reach-plan.md for the fixed definitions.

Python 3.9 standard library only.  No network, subprocess, or outside import.
"""
from collections import Counter, defaultdict
from itertools import accumulate
from math import ceil, exp, log
from pathlib import Path
import bisect
import csv
import json
import sys
import unicodedata

SHORT = 12                       # advances that must fit inside the first paragraph
SOURCE_PANELS = ('BH', 'BB')     # instruction panels; AB serves as the scoring text elsewhere
DEST_PANELS = ('BH', 'BB')       # panels whose paragraphs are possible short passages
BANDS = ['0', '1-2', '3-5', '6-8', '9-12']   # very-short-word count bands for the window
BASE_GRID = [12, 15, 18, 21, 24, 30, 36, 42, 48, 60, 72, 90, 110, 130, 160, 200,
             250, 300, 400, 500, 750, 1000]
GRID_PCTS = [0.10, 0.25, 0.50, 0.75, 0.90]   # destination-size percentiles added to the grid

CHANGES = str.maketrans({
    'ى': 'ي', 'ی': 'ي',                       # yeh
    'ک': 'ك',                                  # kaf
    'ة': 'ه', 'ہ': 'ه', 'ھ': 'ه', 'ە': 'ه',   # heh
    'ٱ': 'ا', 'ـ': None})                      # wasla, tatweel


def fold(s):
    """Base letters only, used to count folded length.  Never used for a value."""
    s = unicodedata.normalize('NFKD', s).translate(CHANGES)
    return ''.join(c for c in s if unicodedata.category(c) == 'Lo')


def vsband(c):
    """Band for the number of very short (folded length <= 2) words in a window."""
    if c == 0:
        return '0'
    if c <= 2:
        return '1-2'
    if c <= 5:
        return '3-5'
    if c <= 8:
        return '6-8'
    return '9-12'


def percentile(counter, q):
    """Nearest-rank percentile of a multiset held as value -> count.  Ints in, int out."""
    total = sum(counter.values())
    if not total:
        return 0
    rank = max(1, ceil(q * total))
    seen = 0
    for v in sorted(counter):
        seen += counter[v]
        if seen >= rank:
            return v
    return max(counter)


def cum_near(counter):
    """Sorted reaches and their cumulative counts, for 'reach <= T' lookups."""
    nears = sorted(counter)
    cum = list(accumulate(counter[n] for n in nears))
    return nears, cum


def le(prep, t):
    """Windows with reach <= t from a cum_near() preparation."""
    nears, cum = prep
    k = bisect.bisect_right(nears, t)
    return cum[k - 1] if k else 0


def cum_by_nat(counter):
    """Group a Counter[(natural_words, reach)] by natural_words with per-group cum_near."""
    pernat = defaultdict(Counter)
    for (nat, near), c in counter.items():
        pernat[nat][near] += c
    return {nat: cum_near(ctr) for nat, ctr in pernat.items()}


def windows_le(prep, m, t):
    """Windows with natural_words >= m and reach <= t."""
    return sum(le(p, t) for nat, p in prep.items() if nat >= m)


def spread(counts):
    """Concentration of a count distribution over its units."""
    n = sum(counts)
    k = len(counts)
    if not n:
        return dict(units=0, total=0, largest_share=0.0, inverse_simpson=0.0, exp_entropy=0.0)
    return dict(units=k, total=n, largest_share=round(max(counts) / n, 4),
                inverse_simpson=round(n * n / sum(x * x for x in counts), 3),
                exp_entropy=round(exp(-sum(x / n * log(x / n) for x in counts)), 3))


def table(path, header, rows):
    with path.open('x', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, header.split(), lineterminator='\n', extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def self_check():
    """Invented data with known answers.  A failure here stops the run."""
    assert fold('اللّه') == fold('الله') and len(fold('و')) == 1
    assert len(fold('من')) == 2 and len(fold('قال')) == 3

    # A reference reach/validity check against the prefix-sum version below.
    vals = [3, 5, 4, 10, 2, 1, 6, 7, 8, 2, 2, 2, 0, 9, 4]   # a zero stops at index 12
    f1 = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]       # length-1 flags (invented)
    f2 = [1, 0, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0]       # length<=2 flags (invented)
    got = list(scan(vals, f1, f2, SHORT))
    exp_rows = []
    for i in range(len(vals) - SHORT + 1):
        w = vals[i:i + SHORT]
        if 0 in w:
            continue
        exp_rows.append((sum(w), sum(f1[i:i + SHORT]), sum(f2[i:i + SHORT]),
                         sum(v for v, g in zip(w, f2[i:i + SHORT]) if g),
                         sum(v for v, g in zip(w, f1[i:i + SHORT]) if g)))
    assert got == exp_rows, (got, exp_rows)
    assert vsband(0) == '0' and vsband(2) == '1-2' and vsband(12) == '9-12'


def scan(vals, f1, f2, n):
    """Yield (reach, lone, very_short, value_from_very_short, value_from_lone) per usable
    n-window.  A window is usable only if it contains no zero value."""
    pv = [0] + list(accumulate(vals))
    pz = [0] + list(accumulate(1 if v == 0 else 0 for v in vals))
    p1 = [0] + list(accumulate(f1))
    p2 = [0] + list(accumulate(f2))
    pvs = [0] + list(accumulate(v if g else 0 for v, g in zip(vals, f2)))
    pv1 = [0] + list(accumulate(v if g else 0 for v, g in zip(vals, f1)))
    for i in range(len(vals) - n + 1):
        j = i + n
        if pz[j] - pz[i]:
            continue
        yield (pv[j] - pv[i], p1[j] - p1[i], p2[j] - p2[i], pvs[j] - pvs[i], pv1[j] - pv1[i])


def read_index(raw):
    """Return id->value, id->lone_flag, id->very_short_flag.  Values are taken as given;
    the flags come from the folded length of the normalized form, never from its text."""
    val = {}
    f1 = {}
    f2 = {}
    with (raw / 'forms-index.tsv').open(encoding='utf8') as fh:
        for s in fh:
            if not s.strip():
                continue
            i, n, w = s.rstrip('\n').split('\t')
            val[i] = int(n)
            length = len(fold(w))
            f1[i] = 1 if length == 1 else 0
            f2[i] = 1 if length <= 2 else 0
    return val, f1, f2


def read_panels(raw):
    panel = {}
    lang = {}
    with (raw / 'records.csv').open(encoding='utf-8-sig', newline='') as fh:
        for r in csv.DictReader(fh):
            panel[r['pin']] = r['panel']
            lang[r['pin']] = r['lang']
    return panel, lang


def iter_records(raw):
    """Yield (pin, family, paragraph_ends, ids) from the space-delimited records.tsv."""
    with (raw / 'records.tsv').open(encoding='utf8') as fh:
        for s in fh:
            p = s.split()
            if not p:
                continue
            n = int(p[4])
            ends = [0] + list(map(int, p[5:n + 5]))
            total = int(p[n + 5])
            ids = p[n + 6:]
            assert len(ids) == total == ends[-1], f'record {p[0]} is inconsistent'
            yield p[0], p[1], ends, ids


def main(raw, out):
    self_check()
    out.mkdir(parents=True, exist_ok=True)
    panel, _ = read_panels(raw)

    # Pass A: corpus totals and the destination-paragraph-size distribution.  No ids expanded.
    tokens_total = 0
    paragraphs_total = 0
    records_total = 0
    tokens_panel = Counter()
    records_panel = Counter()
    dsize = defaultdict(Counter)      # panel -> Counter[paragraph size]
    dsize_all = Counter()
    fam_max = defaultdict(int)        # family -> largest destination paragraph it holds
    for pin, family, ends, ids in iter_records(raw):
        records_total += 1
        tokens_total += ends[-1]
        paragraphs_total += len(ends) - 1
        pn = panel.get(pin, '')
        tokens_panel[pn] += ends[-1]
        records_panel[pn] += 1
        if pn in DEST_PANELS:
            for a, b in zip(ends, ends[1:]):
                size = b - a
                dsize[pn][size] += 1
                dsize_all[size] += 1
                if size > fam_max[family]:
                    fam_max[family] = size
    near_max = max(dsize_all) if dsize_all else 0

    pct = {q: percentile(dsize_all, q) for q in GRID_PCTS}
    grid = sorted({t for t in BASE_GRID if t <= near_max} | set(pct.values()) | {near_max})
    grid = [t for t in grid if t > 0]
    t_short, t_med = pct[0.25], pct[0.50]

    # Reference (very_short_max_len d, min_natural_words M, passage T) operating points.
    reference = []
    for t in (t_short, t_med):
        for m in (0, 6, 9):
            reference.append((2, m, t))
    reference.append((1, 11, t_short))
    reference = list(dict.fromkeys(reference))

    # Pass B: every usable twelve-word source window in the instruction panels.
    val, f1map, f2map = read_index(raw)
    near_all = defaultdict(Counter)          # panel -> Counter[reach]
    band_near = defaultdict(Counter)         # (panel, band) -> Counter[reach]
    sel = defaultdict(Counter)               # panel -> Counter[(natural_words, reach)]  (d=2)
    usable = Counter()
    stopped = Counter()                      # windows blocked by a zero value
    v_near = Counter()                       # panel -> summed reach over usable windows
    v_short = Counter()                      # panel -> summed value from very short words
    v_lone = Counter()                       # panel -> summed value from lone letters
    v_near_s = Counter()                     # same, restricted to reach <= t_short
    v_short_s = Counter()
    v_lone_s = Counter()
    short_windows = Counter()                # usable windows with reach <= t_short
    fam_ref = {r: Counter() for r in reference}
    rec_ref = {r: set() for r in reference}

    for pin, family, ends, ids in iter_records(raw):
        pn = panel.get(pin, '')
        if pn not in SOURCE_PANELS:
            continue
        vals = [val[i] for i in ids]
        f1 = [f1map[i] for i in ids]
        f2 = [f2map[i] for i in ids]
        total_windows = max(0, len(vals) - SHORT + 1)
        used = 0
        for reach, lone, short, vshort, vlone in scan(vals, f1, f2, SHORT):
            used += 1
            natural2 = SHORT - short           # words of folded length >= 3
            natural1 = SHORT - lone            # words of folded length >= 2
            near_all[pn][reach] += 1
            band_near[(pn, vsband(short))][reach] += 1
            sel[pn][(natural2, reach)] += 1
            v_near[pn] += reach
            v_short[pn] += vshort
            v_lone[pn] += vlone
            if reach <= t_short:
                short_windows[pn] += 1
                v_near_s[pn] += reach
                v_short_s[pn] += vshort
                v_lone_s[pn] += vlone
            for r in reference:
                d, m, t = r
                natural = natural1 if d == 1 else natural2
                if reach <= t and natural >= m:
                    fam_ref[r][family] += 1
                    rec_ref[r].add(pin)
        usable[pn] += used
        stopped[pn] += total_windows - used

    # Combined 'ALL' views over the source panels.
    def combine(byp):
        c = Counter()
        for p in SOURCE_PANELS:
            c.update(byp.get(p, Counter()))
        return c

    near_all['ALL'] = combine(near_all)
    for band in BANDS:
        band_near[('ALL', band)] = combine({p: band_near[(p, band)] for p in SOURCE_PANELS})
    sel['ALL'] = combine(sel)
    panels_out = ('ALL',) + SOURCE_PANELS

    # reach-by-size.csv : fit counts by very-short band across the passage-size grid.
    reach_prep = {}
    for pn in panels_out:
        reach_prep[(pn, 'all')] = cum_near(near_all[pn])
        for band in BANDS:
            reach_prep[(pn, band)] = cum_near(band_near[(pn, band)])
    rows = []
    for pn in panels_out:
        for band in ['all'] + BANDS:
            prep = reach_prep[(pn, band)]
            base = le(prep, near_max) if prep[0] else 0
            for t in grid:
                rows.append(dict(panel=pn, very_short_band=band, passage_size=t,
                                 windows_fit=le(prep, t), windows_total_at_or_below_max=base))
    table(out / 'reach-by-size.csv',
          'panel very_short_band passage_size windows_fit windows_total_at_or_below_max', rows)

    # selection-curve.csv : windows with reach <= T and >= M natural words (length >= 3).
    sel_prep = {pn: cum_by_nat(sel[pn]) for pn in panels_out}
    rows = []
    for pn in panels_out:
        prep = sel_prep[pn]
        for m in range(SHORT + 1):
            for t in grid:
                rows.append(dict(panel=pn, min_natural_words=m, very_short_max_len=2,
                                 passage_size=t, windows=windows_le(prep, m, t)))
    table(out / 'selection-curve.csv',
          'panel min_natural_words very_short_max_len passage_size windows', rows)

    # passage-supply.csv : destination paragraphs (and families) with room for a reach of T.
    dprep = {pn: cum_near(dsize[pn]) for pn in DEST_PANELS}
    dprep_all = cum_near(dsize_all)
    fam_sizes = sorted(fam_max.values())
    rows = []
    for t in grid:
        total_le = le(dprep_all, t - 1) if t > 0 else 0        # paragraphs smaller than t
        total = sum(dsize_all.values())
        rowd = dict(passage_size=t, dest_paragraphs_ge=total - total_le,
                    dest_families_ge=len(fam_sizes) - bisect.bisect_left(fam_sizes, t))
        for pn in DEST_PANELS:
            tot_p = sum(dsize[pn].values())
            rowd[f'dest_paragraphs_ge_{pn}'] = tot_p - (le(dprep[pn], t - 1) if t > 0 else 0)
        rows.append(rowd)
    table(out / 'passage-supply.csv',
          'passage_size dest_paragraphs_ge ' +
          ' '.join(f'dest_paragraphs_ge_{p}' for p in DEST_PANELS) + ' dest_families_ge', rows)

    # families.csv : how concentrated the controlled selection is at reference points.
    rows = []
    ref_summary = []
    for r in reference:
        d, m, t = r
        sp = spread(list(fam_ref[r].values()))
        row = dict(very_short_max_len=d, min_natural_words=m, passage_size=t,
                   windows=sp['total'], source_records=len(rec_ref[r]),
                   source_families=sp['units'], largest_family_share=sp['largest_share'],
                   inverse_simpson=sp['inverse_simpson'], exp_entropy=sp['exp_entropy'])
        rows.append(row)
        ref_summary.append(row)
    table(out / 'families.csv',
          'very_short_max_len min_natural_words passage_size windows source_records '
          'source_families largest_family_share inverse_simpson exp_entropy', rows)

    # results.json : checks, context and headline, all free of source text.
    def share(num, den):
        return round(num / den, 4) if den else None

    reach_summary = {}
    for pn in panels_out:
        c = near_all[pn]
        reach_summary[pn] = dict(
            usable_windows=sum(c.values()),
            min=min(c) if c else None, max=max(c) if c else None,
            p10=percentile(c, 0.10), p25=percentile(c, 0.25), p50=percentile(c, 0.50),
            p75=percentile(c, 0.75), p90=percentile(c, 0.90),
            reach_le_t_short=le(reach_prep[(pn, 'all')], t_short),
            reach_le_t_med=le(reach_prep[(pn, 'all')], t_med))

    very_short_advantage = {}
    for pn in SOURCE_PANELS:
        very_short_advantage[pn] = dict(
            share_of_reach_from_very_short=share(v_short[pn], v_near[pn]),
            share_of_reach_from_lone_letters=share(v_lone[pn], v_near[pn]),
            share_from_very_short_among_short_reaching=share(v_short_s[pn], v_near_s[pn]),
            share_from_lone_letters_among_short_reaching=share(v_lone_s[pn], v_near_s[pn]),
            short_reaching_windows=short_windows[pn])

    result = dict(
        checks=dict(
            records=records_total, tokens=tokens_total, paragraphs=paragraphs_total,
            records_by_panel=dict(records_panel), tokens_by_panel=dict(tokens_panel),
            index_entries=len(val), grid=grid),
        destination=dict(
            panels=list(DEST_PANELS),
            paragraphs=sum(dsize_all.values()),
            max_paragraph=near_max,
            size_percentiles={str(q): pct[q] for q in GRID_PCTS},
            t_short=t_short, t_med=t_med,
            families_with_a_destination_paragraph=len(fam_max)),
        source=dict(
            panels=list(SOURCE_PANELS),
            usable_windows=dict(usable),
            windows_stopped_by_zero_value=dict(stopped)),
        reach=reach_summary,
        very_short_advantage=very_short_advantage,
        selection_reference=ref_summary)
    with (out / 'results.json').open('x', encoding='utf8') as fh:
        fh.write(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True) + '\n')

    print(json.dumps(dict(checks=result['checks'], destination=result['destination'],
                          source=result['source'], selection_reference=ref_summary),
                     indent=2, sort_keys=True, ensure_ascii=True))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B study.py RAW OUT')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
