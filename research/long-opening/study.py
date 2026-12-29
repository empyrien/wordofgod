"""Plain cumulative advances from the opening of a long work into a whole long work.

Usage: python3 -B study.py RAW OUT

Reads RAW/records.csv, records.tsv, forms-index.tsv, forms.tsv.
Gives ordinary-prose beginnings a fair chance by removing the single-paragraph
ceiling: words are counted straight through a whole destination work. Nothing is
ranked or chosen for reading well. The script reports the coverage funnel and
prepares masked, paired displays with matched controls. It reaches no conclusion
about meaning and opens no reader judgement. See plan.md for the frozen rule.

Everything written to OUT is free of source text except OUT/private/review.tsv.
Values are read from the cache and never recomputed. No network or subprocess.
"""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from pathlib import Path
import csv
import json
import sys
import unicodedata

MIN_WORDS = 1000          # a "long work" is a record with at least this many tokens
UNIT, MID, FAR = 12, 18, 24   # reading unit; reserved continuation; far continuation
DISPLAY_N = 12            # at most this many pairs are shown
AQDAS_FAMILY = 'BH00001'  # excluded from both roles; heavily studied elsewhere
PANELS = ('BH', 'BB')
CITED_PARAGRAPH = 436     # old ceiling reported in twelve.md, kept for reference
REFERENCE = dict(available_starting_words=5947039, fit_through_18_steps=186,
                 lexical_of_those=19)   # from diversity-plan.md / test.py, cited only
ARMS = ('O', 'R', 'W', 'P')

CHANGES = str.maketrans({
    'ى': 'ي', 'ی': 'ي',                      # yeh
    'ک': 'ك',                                # kaf
    'ة': 'ه', 'ہ': 'ه', 'ھ': 'ه', 'ە': 'ه',  # heh
    'ٱ': 'ا', 'ـ': None})                    # wasla, tatweel

# One particle list for both languages, applied to every record alike (as in test.py).
PARTICLES = {x for x in '''
في من الى على عن مع عند بين بعد قبل حتى لدى
ان انه انها انهم انك انكم اني انا اننا لان لانه
لا ما لم لن لو لولا ليس غير الا او ام بل ثم قد لقد اذ اذا كما بما مما فيما عما لما
انما كي لكي هو هي هم هما انت انتم نحن اياه اياك
له لها لهم لك لكم لي لنا به بها بهم بك بكم بي بنا فيه فيها فيهم فيك
منه منها منهم منك منكم مني منا عنه عنها عنهم عنك عنا
عليه عليها عليهم عليك عليكم علينا اليه اليها اليهم اليك اليكم الينا
هذا هذه ذلك تلك اولئك هؤلاء الذي التي الذين هنا هناك هنالك يا ايها
از در به با بر را که تا چه چون اگر هم نه این آن او ایشان شما تو هر جز پس برای
است نیست نیز مگر بلکه لیکن لکن اما ها های می چنانچه زیرا
'''.split()}
# Content words that would otherwise look like a joined conjunction and a particle.
KEEP = {'ولي', 'وهم', 'فهم', 'فلك', 'واو'}


def fold(s):
    """Base letters only. Used for classifying words, never for display or values."""
    s = unicodedata.normalize('NFKD', s).translate(CHANGES)
    return ''.join(c for c in s if unicodedata.category(c) == 'Lo')


def closed(w):
    return w in PARTICLES or (w[:1] in 'وف' and w[1:] in PARTICLES and w not in KEEP)


def classify(fw, value):
    """One rough class per folded word: symbol, letter, particle or content."""
    if value <= 0 or not fw:
        return 'symbol'
    if len(fw) == 1:
        return 'letter'
    if closed(fw):
        return 'particle'
    return 'content'


def digest(*parts):
    return sha256(('longselect/wholeworks/v1/' + '/'.join(map(str, parts))).encode('utf8')).hexdigest()


def by_hash(items, *tag):
    return sorted(items, key=lambda x: digest(*tag, x))


def table(path, fields, rows, delimiter=','):
    with path.open('x', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fields.split(), delimiter=delimiter, lineterminator='\n',
                           extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def self_check():
    """Invented strings with known answers. A failure here stops the run."""
    assert fold('قَالَ') == 'قال'
    assert classify(fold('قال'), 130) == 'content'
    assert classify(fold('من'), 90) == 'particle'
    assert classify(fold('و'), 6) == 'letter'
    assert classify('', 0) == 'symbol'
    assert closed('ولا') and not closed('ولي')          # conjunction+particle vs a name
    # A monotone prefix of positive steps: reach by a whole length is a bisect.
    pref = [0, 11, 120, 300, 700]
    assert bisect_right(pref, 650) - 1 == 3 and bisect_right(pref, 10) - 1 == 0


def read_catalogue(raw):
    """panel, lang and family per pin from records.csv (the format.csv header)."""
    panel, lang, fam = {}, {}, {}
    with (raw / 'records.csv').open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            panel[r['pin']] = r['panel']
            lang[r['pin']] = r['lang']
            fam[r['pin']] = r['family']
    return panel, lang, fam


def read_index(raw):
    """id -> abjad value and id -> rough class. Values are never recomputed."""
    value, cls = {}, {}
    with (raw / 'forms-index.tsv').open(encoding='utf8') as f:
        for s in f:
            if not s.strip():
                continue
            i, n, w = s.rstrip('\n').split('\t')
            v = int(n)
            value[i] = v
            cls[i] = classify(fold(w), v)
    return value, cls


def parse_records(raw):
    """Yield pin, family, ends, ids for every record. ends is cumulative with a 0."""
    with (raw / 'records.tsv').open(encoding='utf8') as f:
        for s in f:
            p = s.split()
            if not p:
                continue
            n = int(p[4])
            ends = [0] + list(map(int, p[5:n + 5]))
            ids = p[n + 6:]
            assert len(ids) == int(p[n + 5]) == ends[-1], 'record length mismatch'
            yield p[0], p[1], ends, ids


def prefix_sums(step_ids, value):
    """Cumulative sums over the positive leading run of opening step values."""
    pref = [0]
    for i in step_ids:
        v = value.get(i, 0)
        if v <= 0:
            break
        pref.append(pref[-1] + v)
    return pref                     # pref[k] is the sum of the first k steps, k < len(pref)


def reach_into(pref, length):
    """How many selections fit in a work of this many tokens (whole work, no reset)."""
    return min(len(pref) - 1, bisect_right(pref, length) - 1)


def written_for(raw, pins, ends_of):
    """Written tokens (with marks) for the given destination pins, as quotations."""
    out = {p: [None] * ends_of[p][-1] for p in pins}
    with (raw / 'forms.tsv').open(encoding='utf8') as f:
        for s in f:
            if s.partition('\t')[0] not in out:
                continue
            pin, para, *w = s.rstrip('\n').split('\t')
            while w and not w[-1]:
                w.pop()
            if not w:
                continue
            a, b = ends_of[pin][int(para) - 1:int(para) + 1]
            assert len(w) == b - a, 'written and normalized paragraphs differ in length'
            out[pin][a:b] = w
    return out


def main(raw, out):
    self_check()
    private = out / 'private'
    private.mkdir(parents=True, exist_ok=True)

    panel, lang, fam = read_catalogue(raw)
    value, cls = read_index(raw)

    # Pass 1: corpus tallies and the long works. We keep only what the funnel needs.
    available_windows = 0
    max_paragraph = 0
    long_tokens = 0
    long_content = 0
    works = []                      # one dict per long work
    for pin, family, ends, ids in parse_records(raw):
        if panel.get(pin) not in PANELS:
            continue
        total = ends[-1]
        available_windows += max(0, total - MID + 1)
        max_paragraph = max([max_paragraph] + [b - a for a, b in zip(ends, ends[1:])])
        if total < MIN_WORDS or family == AQDAS_FAMILY:
            continue
        long_tokens += total
        long_content += sum(cls.get(i) == 'content' for i in ids)
        step_ids = ids[:FAR]
        pref = prefix_sums(step_ids, value)
        run = len(pref) - 1
        open_cls = Counter(cls.get(i, 'symbol') for i in ids[:UNIT])
        lexical = (open_cls['content'] >= 6 and open_cls['letter'] <= 2
                   and open_cls['symbol'] == 0)
        works.append(dict(pin=pin, family=family, panel=panel[pin], lang=lang.get(pin, '-'),
                          words=total, pref=pref, run=run, lexical=lexical,
                          sum12=pref[UNIT] if run >= UNIT else None,
                          sum18=pref[MID] if run >= MID else None,
                          sum24=pref[FAR] if run >= FAR else None))

    # Pass 2 over the pairs. Reach depends only on a source's sums and a destination length.
    # A missing sum becomes BIG, so a shorter run simply never reaches that length.
    n = len(works)
    BIG = 1 << 62
    lengths = [w['words'] for w in works]
    fams = [w['family'] for w in works]
    pans = [w['panel'] for w in works]
    s12s = [BIG if w['sum12'] is None else w['sum12'] for w in works]
    s18s = [BIG if w['sum18'] is None else w['sum18'] for w in works]
    s24s = [BIG if w['sum24'] is None else w['sum24'] for w in works]
    can12 = [False] * n
    can18 = [False] * n
    can24 = [False] * n
    recv18 = [0] * n
    pairs12 = pairs18 = pairs24 = cross18 = same18 = 0
    for i in range(n):
        s12, s18, s24, sf, sp = s12s[i], s18s[i], s24s[i], fams[i], pans[i]
        c12 = c18 = c24 = False
        for j in range(n):
            if fams[j] == sf:
                continue
            dlen = lengths[j]
            if s12 <= dlen:
                pairs12 += 1
                c12 = True
            if s18 <= dlen:
                pairs18 += 1
                c18 = True
                recv18[j] += 1
                if pans[j] == sp:
                    same18 += 1
                else:
                    cross18 += 1
            if s24 <= dlen:
                pairs24 += 1
                c24 = True
        can12[i], can18[i], can24[i] = c12, c18, c24

    # Pick the displayed pairs by digest. No score, subject or wording enters this.
    by_pin = {w['pin']: k for k, w in enumerate(works)}
    sources = [w['pin'] for k, w in enumerate(works) if can18[k]]
    items = []
    used_src, used_dst = set(), set()
    for spin in by_hash(sources, 'source'):
        if spin in used_src:
            continue
        si = by_pin[spin]
        s = works[si]
        pool = [w['pin'] for w in works
                if w['family'] != s['family'] and w['words'] >= s['sum18']
                and w['pin'] not in used_dst]
        for dpin in by_hash(pool, 'dest', spin):
            items.append((spin, dpin))
            used_src.add(spin)
            used_dst.add(dpin)
            break
        if len(items) >= DISPLAY_N:
            break

    # Load full ids and written forms only for the displayed destinations.
    dst_pins = {d for _, d in items}
    dst_ids, dst_ends = {}, {}
    if dst_pins:
        for pin, family, ends, ids in parse_records(raw):
            if pin in dst_pins:
                dst_ids[pin] = ids
                dst_ends[pin] = ends
    written = written_for(raw, dst_pins, dst_ends) if dst_pins else {}

    # Build the four arms for each displayed pair.
    pair_rows, arm_rows, packets = [], [], []
    dropped = 0
    item_no = 0
    for spin, dpin in items:
        s = works[by_pin[spin]]
        pref = s['pref']
        dlen = len(dst_ids[dpin])
        steps = [pref[k] - pref[k - 1] for k in range(1, len(pref))]   # positive step values
        length = min(reach_into(pref, dlen), FAR)                      # words this pair yields
        wr = written[dpin]

        def word_at(pos):
            return wr[pos - 1] if 1 <= pos <= len(wr) else None

        # O: the real selections.
        pos_o = pref[1:length + 1]
        words_o = [word_at(p) for p in pos_o]

        # R: same step multiset, interior reordered, first and last steps fixed.
        order = [0] + by_hash(list(range(1, length - 1)), 'reorder', spin, dpin) + [length - 1]
        pos_r, t = [], 0
        for k in order:
            t += steps[k]
            pos_r.append(t)
        words_r = [word_at(p) for p in pos_r]

        # W: O's exact words in a permuted order.
        words_w = [words_o[k] for k in by_hash(list(range(length)), 'shuffle', spin, dpin)]

        # P: a contiguous real excerpt of D of the same length.
        span = dlen - length
        b = int(digest('intact', spin, dpin), 16) % (span + 1) if span >= 0 else 0
        pos_p = list(range(b + 1, b + length + 1))
        words_p = [word_at(p) for p in pos_p]

        text = {'O': words_o, 'R': words_r, 'W': words_w, 'P': words_p}
        coords = {'O': pos_o, 'R': pos_r, 'W': 'shuffle_of_O', 'P': pos_p}
        if any(x is None for arm in text.values() for x in arm):
            dropped += 1
            continue

        item_no += 1
        pair_rows.append(dict(item=item_no, source=spin, source_family=s['family'],
            source_panel=s['panel'], source_lang=s['lang'], source_opening_lexical=int(s['lexical']),
            dest=dpin, dest_family=works[by_pin[dpin]]['family'], dest_panel=panel[dpin],
            dest_lang=lang.get(dpin, '-'), dest_words=dlen, reach=length,
            sum12=s['sum12'], sum18=s['sum18'], sum24=s['sum24']))
        slots = {arm: slot for slot, arm in enumerate(by_hash(list(ARMS), 'slot', spin, dpin), 1)}
        for arm in ARMS:
            w = text[arm]
            arm_rows.append(dict(item=item_no, slot=slots[arm], kind=arm, length=length,
                positions=' '.join(map(str, coords[arm])) if isinstance(coords[arm], list)
                          else coords[arm]))
            packets.append(dict(item=item_no, slot=slots[arm],
                opening=' '.join(w[:UNIT]),
                cont1=' '.join(w[UNIT:MID]), cont2=' '.join(w[MID:FAR]),
                reviewer_reading='', reviewer_connected='', reviewer_quotation='',
                reviewer_note=''))

    # Write the text-free tables.
    panel_count = Counter(w['panel'] for w in works)
    funnel = dict(
        parameters=dict(min_words=MIN_WORDS, unit=UNIT, mid=MID, far=FAR,
                        display_n=DISPLAY_N, aqdas_family=AQDAS_FAMILY, panels=list(PANELS)),
        checks=dict(forms_index_entries=len(value), long_works=n,
                    displayed_items=item_no, dropped_for_missing_text=dropped),
        corpus=dict(available_starting_windows_18=available_windows,
                    max_paragraph_observed=max_paragraph, cited_paragraph_ceiling=CITED_PARAGRAPH,
                    tokens_in_long_works=long_tokens,
                    content_fraction_in_long_works=round(long_content / long_tokens, 4)
                    if long_tokens else 0),
        starts=dict(
            long_works=n, by_panel=dict(panel_count),
            openings_lexical_rough=sum(w['lexical'] for w in works),
            openings_with_18_step_run=sum(w['sum18'] is not None for w in works),
            openings_fit_paragraph_observed=sum(
                w['sum18'] is not None and w['sum18'] <= max_paragraph for w in works),
            openings_fit_paragraph_cited436=sum(
                w['sum18'] is not None and w['sum18'] <= CITED_PARAGRAPH for w in works),
            openings_viable_wholework_reach12=sum(can12),
            openings_viable_wholework_reach18=sum(can18),
            openings_viable_wholework_reach24=sum(can24),
            openings_viable_and_lexical_reach18=sum(
                c and w['lexical'] for c, w in zip(can18, works))),
        pairs=dict(candidate_pairs_reach12=pairs12, candidate_pairs_reach18=pairs18,
                   candidate_pairs_reach24=pairs24,
                   reach18_cross_panel=cross18, reach18_same_panel=same18),
        reference_old_study=REFERENCE)
    with (out / 'funnel.json').open('x', encoding='utf8') as f:
        f.write(json.dumps(funnel, indent=2, sort_keys=True) + '\n')

    work_rows = [dict(pin=w['pin'], family=w['family'], panel=w['panel'], lang=w['lang'],
        words=w['words'], opening_lexical=int(w['lexical']), opening_run=w['run'],
        sum12='' if w['sum12'] is None else w['sum12'],
        sum18='' if w['sum18'] is None else w['sum18'],
        sum24='' if w['sum24'] is None else w['sum24'],
        fits_paragraph_observed=int(w['sum18'] is not None and w['sum18'] <= max_paragraph),
        source_reach=24 if c24 else 18 if c18 else 12 if c12 else 0,
        dest_intake_reach18=r)
        for w, c12, c18, c24, r in zip(works, can12, can18, can24, recv18)]
    table(out / 'works.csv', 'pin family panel lang words opening_lexical opening_run '
          'sum12 sum18 sum24 fits_paragraph_observed source_reach dest_intake_reach18', work_rows)

    table(out / 'pairs.csv', 'item source source_family source_panel source_lang '
          'source_opening_lexical dest dest_family dest_panel dest_lang dest_words reach '
          'sum12 sum18 sum24', pair_rows)
    table(out / 'arms.csv', 'item slot kind length positions', arm_rows)

    secret = private / 'review.tsv'
    table(secret, 'item slot opening cont1 cont2 reviewer_reading reviewer_connected '
          'reviewer_quotation reviewer_note',
          sorted(packets, key=lambda r: (r['item'], r['slot'])), '\t')
    secret.chmod(0o600)

    print(json.dumps(dict(funnel['checks'], **funnel['starts'], **funnel['pairs']),
                     indent=2, sort_keys=True))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B study.py RAW OUT')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
