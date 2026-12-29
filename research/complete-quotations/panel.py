"""Run the registered complete-quotation panel and save only coordinates and scores.
python3 -B panel.py RAW OUT [--research PATH/TO/wordofgod/research]
"""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, groupby, permutations
import json
from math import comb, factorial, log10
from pathlib import Path
from random import Random
import re
import sys

import inline

HERE = Path(__file__).resolve().parent
CONTROL = 'BH00101'
MODELS = 'GCJ'
SPLITS = {1, 2, 3, 4}


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))


def write(out, name, fields, rows):
    with (out / name).open('x', newline='', encoding='utf8') as sink:
        writer = csv.writer(sink, lineterminator='\n')
        writer.writerow(fields.split())
        writer.writerows(rows)


def digest(words):
    return sha256(' '.join(words).encode()).hexdigest()


def metadata(raw):
    records = {}
    with (raw / 'records.tsv').open(encoding='utf-8-sig') as source:
        for line in source:
            pin, family, _, arm, _ = line.split(maxsplit=4)
            if not re.fullmatch(r'BH[0-9]+', pin):
                continue
            assert pin not in records
            records[pin] = (family, int(arm))
    reference = {r['pin']: (r['family'], int(r['split'])) for r in table(raw / 'records.csv')
                 if re.fullmatch(r'BH[0-9]+', r['pin'])}
    assert reference == records
    return records


def forms(raw, meta, selected=None):
    """One host at a time, in frozen parser coordinates, with no filtering of words."""
    seen = set()
    with (raw / 'forms.tsv').open(encoding='utf-8-sig') as source:
        for pin, lines in groupby((line for line in source if line.strip()),
                                  key=lambda line: line.split(maxsplit=1)[0]):
            if pin not in meta or (selected is not None and pin not in selected):
                continue
            assert pin not in seen
            seen.add(pin)
            tokens, paragraphs = [], {}
            last_para = -1
            for line in lines:
                _, para, *words = line.split()
                p = int(para)
                assert p > last_para
                last_para = p
                a = len(tokens)
                tokens.extend(inline.Token(p, i, inline.letters(word))
                              for i, word in enumerate(words, 1))
                paragraphs[p] = (a, len(tokens))
            yield pin, tokens, paragraphs


def previous(raw, research, meta):
    slots = table(research / 'notice-order/samples/slots.csv')
    benchmark = table(research / 'notice-replies/cases/inclusions.csv')
    screen = [r for r in table(research / 'manuscript-extension/screen/queries.csv')
              if r['shift'] == '0']
    assert len(screen) == 780
    order_families = {meta[r['host']][0] for r in slots}
    reply_families = {meta[r['report']][0] for r in benchmark}
    order_pool_excluded = {meta[r[key]][0] for r in benchmark for key in ('report', 'block')}
    order_pool_excluded.update(meta[p][0] for p in ('BH00027', 'BH00139'))
    # Old order matching scored some passage candidates outside the reports
    # retained in slots.csv. Record all previously screened unshifted bodies as
    # a separate exposure flag, as well as the old listed candidate bodies.
    spans = defaultdict(list)
    full = set()
    for r in slots:
        if r['panel'] == 'transfer':
            spans[r['host']].append(('order_span', int(r['gap_start']), int(r['gap_end'])))
        elif r['panel'] == 'benchmark':
            full.add(r['target'])
        else:
            raise ValueError(r['panel'])
    for r in benchmark:
        if r['decision'] in {'kept', 'host', 'earlier'}:
            full.add(r['block'])
            spans[r['report']].append(('reply_placed', int(r['left']), int(r['right'])))
    for r in screen:
        spans[r['pin']].append(('screen_span', int(r['first']), int(r['last']),
                                int(r['words']), int(r['letters'])))
        if meta[r['pin']][0] not in order_pool_excluded:
            spans[r['pin']].append(('scored_screen_span', int(r['first']), int(r['last']),
                                    int(r['words']), int(r['letters'])))
    hashes = defaultdict(set)
    df = Counter()
    have = set()
    for pin, tokens, paras in forms(raw, meta):
        have.add(pin)
        words = [t.norm for t in tokens]
        df.update(set(words))
        if pin in full:
            hashes['reply_candidate'].add(digest(words))
        for entry in spans.get(pin, ()):
            label, a, b, *expected = entry
            if label in {'screen_span', 'scored_screen_span'}:
                a, b = paras[a][0], paras[b][1] - 1
                assert inline.STOP.fullmatch(words[b])
                assert expected == [b-a, len(''.join(words[a:b]))]
            assert 0 <= a < b <= len(words)
            hashes[label].add(digest(words[a:b]))
    assert (set(spans) | full) <= have
    lexicon = {word: max(0, log10((len(meta)+1)/(count+1))-1) for word, count in df.items()}
    return order_families, reply_families, hashes, lexicon, have


def optimize(matrix):
    """Exact maximum, number of optimal bijections, and forced destinations.

    Each state is the set of bodies already used in the first k places. A
    second pass over only optimal transitions gives forced assignments without
    listing every optimal bijection. No cutoff on the number of places.
    """
    n = len(matrix)
    remaining = (1 << n) - 1
    assert all(len(row) == n for row in matrix)

    @lru_cache(maxsize=None)
    def solve(mask):
        if not mask:
            return 0, 1
        row = matrix[n - bin(mask).count('1')]
        bits = mask
        maximum, count = None, 0
        while bits:
            bit = bits & -bits
            bits ^= bit
            value, ties = solve(mask ^ bit)
            value += row[bit.bit_length() - 1]
            if maximum is None or value > maximum:
                maximum, count = value, ties
            elif value == maximum:
                count += ties
        return maximum, count

    active = {remaining}
    forced = []
    for row in matrix:
        next_active = set()
        choices = 0
        for mask in active:
            maximum, _ = solve(mask)
            bits = mask
            while bits:
                bit = bits & -bits
                bits ^= bit
                value, _ = solve(mask ^ bit)
                if row[bit.bit_length() - 1] + value == maximum:
                    choices |= bit
                    next_active.add(mask ^ bit)
        assert choices
        forced.append(choices.bit_length()-1 if not choices & (choices-1) else None)
        active = next_active
    assert active == {0}
    high, count = solve(remaining)
    solve.cache_clear()
    return high, count, forced


def brute(matrix):
    outcomes = [(sum(matrix[i][j] for i, j in enumerate(order)), order)
                for order in permutations(range(len(matrix)))]
    high = max(s for s, _ in outcomes)
    orders = [order for s, order in outcomes if s == high]
    forced = [values[0] if len(set(values)) == 1 else None for values in zip(*orders)]
    return high, len(orders), forced


def self_test(agreement):
    inline.self_test()
    agreement.check()
    rng = Random(20261226)
    checks = 0
    for n in range(1, 8):
        matrices = [[[0]*n for _ in range(n)],
                    [[int(i == j) for j in range(n)] for i in range(n)]]
        matrices.extend([[rng.randint(-2, 2) for _ in range(n)] for _ in range(n)]
                        for _ in range(10))
        for matrix in matrices:
            assert optimize(matrix) == brute(matrix)
            checks += 1
    return checks


def score_matrix(Matrix, words, spans, df, legacy=False):
    bodies = [words[r['start']:r['close']] for r in spans]
    matrix = Matrix(bodies, df)
    a, b = ('legacy_context_start', 'legacy_context_end') if legacy else ('context_start', 'context_end')
    grid = [matrix.score(words[r[a]:r[b]]) for r in spans]
    assert all(g+c == j for row in grid for g, c, j in row)
    return grid


def pair_sums(matrix):
    for a, b in combinations(range(len(matrix)), 2):
        truth = matrix[a][a] + matrix[b][b]
        swapped = matrix[a][b] + matrix[b][a]
        margin = truth - swapped
        yield a+1, b+1, truth, swapped, margin, (margin > 0) - (margin < 0)


def evaluate(grid):
    for k, model in enumerate(MODELS):
        matrix = [[g[k] for g in row] for row in grid]
        pairs = list(pair_sums(matrix))
        wins = sum(r[-1] > 0 for r in pairs)
        losses = sum(r[-1] < 0 for r in pairs)
        high, count, forced = optimize(matrix)
        truth = sum(row[i] for i, row in enumerate(matrix))
        assert high >= truth and count >= 1
        hit = int(high == truth)
        unique = int(hit and count == 1)
        if unique:
            assert forced == list(range(len(matrix)))
        yield model, pairs, dict(pair_wins=wins, pair_ties=len(pairs)-wins-losses, pair_losses=losses,
            pair_direction=(wins > losses) - (wins < losses), n=len(matrix), permutations=factorial(len(matrix)),
            n_best=count, best=high, truth=truth, true_among_best=hit, unique_true=unique,
            forced=sum(j is not None for j in forced), forced_correct=sum(i == j for i, j in enumerate(forced)),
            forced_order=' '.join('?' if j is None else str(j+1) for j in forced))


def control(raw, research, Matrix, df):
    pin, family, tokens = next(inline.records(raw, -1, (CONTROL,)))
    assert pin == family == CONTROL
    spans = list(inline.boundaries(tokens))
    assert len(spans) == 9 and all(r['status'] == 'complete' for r in spans)
    expected = [r for r in table(research / 'notice-order/nine/regions.csv') if r['set'] == 'all']
    assert [(r['legacy_context_start'], r['start'], r['close']) for r in spans] == [
        (int(r['left']), int(r['start']), int(r['stop'])) for r in expected]
    words = [t.norm for t in tokens]
    old = {r['model']:r for r in table(research / 'notice-order/nine/scores.csv') if r['set'] == 'all'}
    evaluations = {}
    for mode, legacy in [('legacy', True), ('registered', False)]:
        grid = score_matrix(Matrix, words, spans, df, legacy)
        evaluations[mode] = {m: result for m, _, result in evaluate(grid)}
    for model, expected in old.items():
        result = evaluations['legacy'][model]
        assert (result['truth'], result['best'], result['n_best']) == tuple(
            int(expected[field]) for field in ('actual', 'best', 'n_best'))
    return evaluations


def coords(tokens, row):
    complete = row['status'] == 'complete'
    if not complete:
        return False, False
    return (tokens[row['cue']].paragraph == tokens[row['start']].paragraph,
            row['close'] - row['start'] < 60)


def screen(raw, meta, have, excluded_family, Matrix, df, hashes, prior_order, prior_reply):
    statuses = defaultdict(Counter)
    reports = {}
    all_audit = []
    pair_rows, group_rows, matrix_rows, slot_rows = [], [], [], []
    selected = {p for p, (f, s) in meta.items() if s in SPLITS and f != excluded_family}
    for pin in selected:
        split = meta[pin][1]
        statuses[split]['records'] += 1
        statuses[split]['without_text'] += pin not in have
    for pin, tokens, _ in forms(raw, meta, selected):
        family, split = meta[pin]
        rows = list(inline.boundaries(tokens))
        all_statuses = Counter(r['status'] for r in rows)
        spans = [r for r in rows if r['status'] == 'complete']
        statuses[split].update(all_statuses)
        statuses[split]['with_any_marker'] += bool(rows)
        statuses[split]['complete_hosts'] += bool(spans)
        statuses[split]['multispan_hosts'] += len(spans) >= 2
        for i, r in enumerate(rows, 1):
            is_inline, is_short = coords(tokens, r)
            if r['status'] == 'complete':
                statuses[split]['under60'] += is_short
                statuses[split]['inline_open'] += is_inline
            all_audit.append([pin, family, split, i, r['status'], r['prior'], r.get('context_start', ''),
                r.get('cue', ''), r.get('start', ''), r['close'], r.get('words', ''), int(is_inline),
                int(is_short), ' '.join(str(x) for x in r['bare_cues']),
                ' '.join(str(x['cue']) for x in r['openings']), r.get('body_sha256', '')])
        if len(spans) < 2:
            continue
        overlapping = any(b['start'] < a['close'] for a, b in zip(spans, spans[1:]))
        repeated = len({r['body_sha256'] for r in spans}) != len(spans)
        strict = set(all_statuses) == {'complete'} and not (overlapping or repeated)
        broad = set(all_statuses) <= {'complete', 'no_qualified_opening'} and not (overlapping or repeated)
        statuses[split]['overlapping_multispan_hosts'] += overlapping
        statuses[split]['repeated_multispan_hosts'] += repeated
        statuses[split]['strict_hosts'] += strict
        statuses[split]['broad_hosts'] += broad
        old_flags = {label: sum(r['body_sha256'] in hs for r in spans) for label, hs in hashes.items()}
        old_body = sum(any(r['body_sha256'] in hs for hs in hashes.values()) for r in spans)
        reports[pin] = dict(family=family, split=split, n=len(spans), strict=int(strict), broad=int(broad),
            unmatched=all_statuses['no_qualified_opening'], ambiguous_or_open=len(rows)-len(spans)-all_statuses['no_qualified_opening'],
            overlapping=int(overlapping), repeated=int(repeated), previous_order_family=int(family in prior_order),
            previous_reply_family=int(family in prior_reply), previous_body_slots=old_body, **old_flags,
            inline=sum(coords(tokens, r)[0] for r in spans), short=sum(coords(tokens, r)[1] for r in spans),
            inline_or_short=sum(any(coords(tokens, r)) for r in spans))
        if not broad:
            continue
        words = [t.norm for t in tokens]
        grid = score_matrix(Matrix, words, spans, df)
        for i, r in enumerate(spans, 1):
            is_inline, is_short = coords(tokens, r)
            slot_rows.append([pin, i, r['context_start'], r['cue'], r['start'], r['close'],
                tokens[r['cue']].paragraph, tokens[r['start']].paragraph, tokens[r['close']].paragraph,
                r['words'], int(is_inline), int(is_short), int(any(r['body_sha256'] in hs for hs in hashes.values())),
                r['body_sha256']])
        for i, row in enumerate(grid, 1):
            for j, values in enumerate(row, 1):
                matrix_rows.append([pin, i, j, *values])
        for m, pairs, group in evaluate(grid):
            pair_rows.extend([pin, m, *p] for p in pairs)
            group_rows.append(dict(host=pin, model=m, **group))
    seen = {'strict': set(), 'broad': set()}
    for pin in sorted(reports):
        report = reports[pin]
        family = report['family']
        for panel, families in seen.items():
            pick = report[panel] and family not in families
            report[panel+'_selected'] = int(pick)
            if pick:
                families.add(family)
        report['primary_new'] = int(report['strict_selected'] and not (report['previous_order_family'] or
            report['previous_reply_family'] or report['previous_body_slots']))
    return statuses, reports, all_audit, pair_rows, group_rows, matrix_rows, slot_rows


def sign(wins, losses):
    n = wins+losses
    return None if n < 10 else sum(comb(n, k) for k in range(wins, n+1))/2**n


def aggregate(reports, groups):
    result = {}
    panels = {'primary_new': lambda r: r['primary_new'], 'strict': lambda r: r['strict_selected'],
              'broad': lambda r: r['broad_selected'],
              'broad_extra': lambda r: r['broad_selected'] and not r['strict_selected'],
              'strict_unexposed_to_old_scored_panels': lambda r: r['strict_selected'] and not (
                  r['previous_order_family'] or r['previous_reply_family'] or r.get('order_span', 0) or
                  r.get('reply_candidate', 0) or r.get('reply_placed', 0) or r.get('scored_screen_span', 0))}
    for name, is_selected in panels.items():
        chosen = {pin: r for pin, r in reports.items() if is_selected(r)}
        data = dict(reports=len(chosen), slots=sum(r['n'] for r in chosen.values()),
                    previous_report_families=sum(bool(r['previous_order_family'] or r['previous_reply_family']) for r in chosen.values()),
                    previous_body_families=sum(bool(r['previous_body_slots']) for r in chosen.values()),
                    maximum_slots=max((r['n'] for r in chosen.values()), default=0),
                    **{f'{key}_slots': sum(r[key] for r in chosen.values())
                       for key in ('inline', 'short', 'inline_or_short')})
        for model in MODELS:
            rows = [r for r in groups if r['host'] in chosen and r['model'] == model]
            assert len(rows) == len(chosen)
            wins, ties, losses = [sum(r['pair_direction'] == direction for r in rows) for direction in (1, 0, -1)]
            unique = {r['host'] for r in rows if r['unique_true']}
            entry = dict(family_wins=wins, family_ties=ties, family_losses=losses,
                **{key: sum(r[key] for r in rows) for key in ('pair_wins','pair_ties','pair_losses',
                   'true_among_best', 'unique_true', 'forced', 'forced_correct')},
                tied_optimum=sum(r['n_best'] > 1 for r in rows),
                **{f'{key}_slots_in_unique_true': sum(chosen[h][key] for h in unique)
                   for key in ('inline', 'short', 'inline_or_short')})
            if name == 'primary_new' and model == 'J':
                entry['p_one_sided'] = sign(wins, losses)
                entry['reject_at_005'] = entry['p_one_sided'] is not None and entry['p_one_sided'] <= .005
            data[model] = entry
        result[name] = data
    return result


def main(raw, out, research):
    sys.path.insert(0, str(research / 'notice-order'))
    from ranking import Matrix, agreement
    checks = self_test(agreement)
    meta = metadata(raw)
    prior_order, prior_reply, hashes, df, have = previous(raw, research, meta)
    control_results = control(raw, research, Matrix, df)
    out.mkdir()
    statuses, reports, audit, pairs, groups, matrices, slots = screen(raw, meta, have, meta[CONTROL][0],
        Matrix, df, hashes, prior_order, prior_reply)
    assert len(groups) == 3 * sum(r['broad'] for r in reports.values())
    report_fields = ('family split n strict broad strict_selected broad_selected primary_new unmatched ambiguous_or_open '
                     'overlapping repeated previous_order_family previous_reply_family previous_body_slots '
                     'order_span reply_candidate reply_placed screen_span scored_screen_span inline short inline_or_short')
    write(out, 'reports.csv', 'host '+report_fields,
          ([pin, *(r.get(key, 0) for key in report_fields.split())] for pin, r in sorted(reports.items())))
    write(out, 'audit.csv', 'host family split segment status previous_close_end from_word cue start stop words inline short bare_cues qualified_cues body_sha256', sorted(audit))
    write(out, 'pairs.csv', 'host model slot_a slot_b truth swapped margin direction', sorted(pairs))
    fields = 'model pair_wins pair_ties pair_losses pair_direction n permutations n_best best truth true_among_best unique_true forced forced_correct forced_order'
    write(out, 'groups.csv', 'host '+fields,
          ([r['host'], *(r[key] for key in fields.split())] for r in sorted(groups, key=lambda x: (x['host'], x['model']))))
    write(out, 'matrix.csv', 'host slot alternative G C J', sorted(matrices))
    write(out, 'slots.csv', 'host slot from_word cue start stop cue_paragraph start_paragraph stop_paragraph words inline short previous_body sha256', sorted(slots))
    write(out, 'spans.csv', 'host slot from_word cue start stop',
          (s[:6] for s in sorted(slots) if reports[s[0]]['strict']))
    result = dict(checks_against_brute=checks, control=control_results,
        prior_family_counts=dict(order=len(prior_order), reply=len(prior_reply), union=len(prior_order | prior_reply)),
        prior_body_counts={k: len(v) for k, v in hashes.items()}, bh_metadata=len(meta), bh_with_text=len(have),
        bh_splits={s:dict(statuses[s]) for s in sorted(statuses)},
        total_screen={key: sum(c[key] for c in statuses.values()) for key in sorted(set().union(*statuses.values()))},
        panels=aggregate(reports, groups))
    (out / 'summary.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf8')
    print(json.dumps(result['panels'], sort_keys=True))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--research', type=Path, default=HERE.parent)
    args = parser.parse_args()
    main(args.raw, args.out, args.research.resolve())
