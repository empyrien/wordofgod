"""Blind continuation test for plain cumulative word advances (design.md).

Usage: python3 -B continuation.py RAW OUT

Prepares one prespecified experiment: does an opening (selected words 1-12) that
reads as connected language predict a held-out continuation (words 13-18) more for
the real rule than for a matched control that shares the destination, the step
sizes and the selection procedure? Words 19-24 and a disjoint batch of fresh pairs
are held back for replication.

The rule is the pilot's, unchanged (plan.md). This script only prepares and counts;
it states no reading and opens no judgement. It de-duplicates the matched supply of
ordinary-prose pairs down to mutually family-independent pairs, fixes the sample by
digest (no best-of-many), builds the arms with a genuinely held-out continuation, and
writes blind unlabelled cards for later two-stage reading.

Everything written to OUT is free of source text except OUT/private/*.tsv. Cached
values are never recomputed. No network or subprocess. Python 3.9 standard library only.

The folder's existing study.py (the pilot) is not touched; this is a separate script.
"""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import json
import sys
import unicodedata

MIN_WORDS = 1000              # a "long work" is a record with at least this many tokens
UNIT, MID, FAR = 12, 18, 24   # opening; held-out continuation end; reserved far end
PRIMARY_N = 24                # independent family-pairs read in the primary batch
RESERVE_N = 12                # further independent family-pairs held out for confirmation
MIN_PRIMARY = 8               # below this the run is flagged underpowered by construction
AQDAS_FAMILY = 'BH00001'      # excluded from both roles; heavily studied elsewhere
PANELS = ('BH', 'BB')
ARMS = ('O', 'R', 'P')        # real rule; reordered steps (matched control); intact prose
PILOT_REACH18_PAIRS = 156517  # from funnel.json; carried as reference only

CHANGES = str.maketrans({
    'ى': 'ي', 'ی': 'ي',                      # yeh
    'ک': 'ك',                                # kaf
    'ة': 'ه', 'ہ': 'ه', 'ھ': 'ه', 'ە': 'ه',  # heh
    'ٱ': 'ا', 'ـ': None})                    # wasla, tatweel

# One particle list for both languages, applied to every record alike (as in the pilot).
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
    """One rough class per folded word, using the cached value (source side)."""
    if value <= 0 or not fw:
        return 'symbol'
    if len(fw) == 1:
        return 'letter'
    if closed(fw):
        return 'particle'
    return 'content'


def classify_form(fw):
    """Rough class from the folded written form alone (destination selections).

    No cached value is available for a word reached inside a destination, so the
    symbol test reduces to an empty folded form. This gives the function-word
    profile reported in arms.csv; it is never used to judge language.
    """
    if not fw:
        return 'symbol'
    if len(fw) == 1:
        return 'letter'
    if closed(fw):
        return 'particle'
    return 'content'


def digest(*parts):
    return sha256(('contin/wholeworks/v1/' + '/'.join(map(str, parts))).encode('utf8')).hexdigest()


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
    assert classify_form(fold('قال')) == 'content'
    assert classify_form(fold('من')) == 'particle'
    assert closed('ولا') and not closed('ولي')          # conjunction+particle vs a name
    # A monotone prefix of positive steps: reach by a whole length is a bisect.
    pref = [0, 11, 120, 300, 700]
    assert bisect_right(pref, 650) - 1 == 3 and bisect_right(pref, 10) - 1 == 0
    # A sum is order-free: any reordering of the steps lands the last word identically.
    steps = [11, 109, 180, 400]
    for perm in ([0, 1, 2, 3], [3, 1, 2, 0], [2, 0, 3, 1]):
        t = 0
        for k in perm:
            t += steps[k]
        assert t == sum(steps)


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


def profile(words):
    """Counts of word classes and distinct tokens for a block of written selections."""
    c = Counter(classify_form(fold(w)) for w in words)
    return dict(content=c['content'], particle=c['particle'], letter=c['letter'],
                symbol=c['symbol'], distinct=len(set(words)))


def main(raw, out):
    self_check()
    private = out / 'private'
    private.mkdir(parents=True, exist_ok=True)

    panel, lang, fam = read_catalogue(raw)
    value, cls = read_index(raw)

    # Pass over the records: corpus tallies and the long works. We keep per long work only
    # what the funnel and the pair builder need: ends (to place destination paragraphs),
    # the opening prefix sums, the first-18 step tuple (de-duplication), the lexical flag.
    available_windows = 0
    max_paragraph = 0
    long_tokens = 0
    long_content = 0
    works = []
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
        pref = prefix_sums(ids[:FAR], value)
        run = len(pref) - 1
        steps = [pref[k] - pref[k - 1] for k in range(1, run + 1)]
        open_cls = Counter(cls.get(i, 'symbol') for i in ids[:UNIT])
        lexical = (open_cls['content'] >= 6 and open_cls['letter'] <= 2
                   and open_cls['symbol'] == 0)
        works.append(dict(
            pin=pin, family=family, panel=panel[pin], lang=lang.get(pin, '-'),
            words=total, ends=ends, pref=pref, run=run, steps=steps, lexical=lexical,
            seq18=tuple(steps[:MID]) if run >= MID else None,
            sum12=pref[UNIT] if run >= UNIT else None,
            sum18=pref[MID] if run >= MID else None,
            sum24=pref[FAR] if run >= FAR else None))

    n = len(works)
    by_pin = {w['pin']: k for k, w in enumerate(works)}
    max_dest_len = max((w['words'] for w in works), default=0)

    # The matched supply of ordinary-prose instruction sources: lexical opening, an 18-step
    # run, and a destination somewhere that is long enough. De-duplicate shared invocations
    # by the first-18 step tuple (repeated quotes on the instruction side).
    eligible = [w for w in works
                if w['lexical'] and w['sum18'] is not None and w['sum18'] <= max_dest_len]
    seq_families = defaultdict(set)
    for w in eligible:
        seq_families[w['seq18']].add(w['family'])
    shared_seq_families = max((len(f) for f in seq_families.values()), default=0)

    src_families = defaultdict(list)
    for w in eligible:
        src_families[w['family']].append(w['pin'])
    dest_families = defaultdict(list)
    for w in works:
        dest_families[w['family']].append(w['pin'])

    # Selection, fixed entirely by digest. One representative work per source family; a
    # destination of a different, so-far-unused family; every family used at most once in
    # either role, so the displayed pairs are mutually independent. Reach word 24 is
    # preferred so the reserved far suffix exists, but reaching 18 is enough to be used.
    used_families = set()
    used_seq = set()
    want = PRIMARY_N + RESERVE_N
    items = []
    for family in by_hash(list(src_families), 'srcfam'):
        if family in used_families:
            continue
        spin = min(src_families[family], key=lambda p: digest('srcrep', p))
        s = works[by_pin[spin]]
        if s['seq18'] in used_seq:
            continue
        far = [d for d in dest_families
               if d not in used_families and d != family
               and max(works[by_pin[p]]['words'] for p in dest_families[d]) >= s['sum24']] \
            if s['sum24'] is not None else []
        near = [d for d in dest_families
                if d not in used_families and d != family
                and max(works[by_pin[p]]['words'] for p in dest_families[d]) >= s['sum18']]
        pool = far or near
        if not pool:
            continue
        dfam = min(pool, key=lambda d: digest('destfam', spin, d))
        cands = [p for p in dest_families[dfam]
                 if works[by_pin[p]]['words'] >= (s['sum24'] if pool is far else s['sum18'])]
        dpin = min(cands, key=lambda p: digest('dest', spin, p))
        items.append((spin, dpin))
        used_families.add(family)
        used_families.add(dfam)
        used_seq.add(s['seq18'])
        if len(items) >= want:
            break

    primary = items[:PRIMARY_N]
    confirm = items[PRIMARY_N:PRIMARY_N + RESERVE_N]
    batch_of = {spin: 'primary' for spin, _ in primary}
    batch_of.update({spin: 'confirm' for spin, _ in confirm})

    # Load written forms only for the chosen destinations, using the stored ends.
    dst_pins = {d for _, d in items}
    ends_of = {p: works[by_pin[p]]['ends'] for p in dst_pins}
    written = written_for(raw, dst_pins, ends_of) if dst_pins else {}

    # Build the three arms per pair. Arms draw from the same destination; R reuses O's exact
    # step multiset in a digest-permuted order (so its final word coincides with O's); P is a
    # contiguous excerpt. Positions strictly increase and never wrap.
    pair_rows, arm_rows, cards = [], [], []
    dropped = 0
    item_no = 0
    for spin, dpin in items:
        s = works[by_pin[spin]]
        d = works[by_pin[dpin]]
        pref, steps = s['pref'], s['steps']
        dlen = d['words']
        length = min(s['run'], reach_into(pref, dlen), FAR)
        if length < MID:
            dropped += 1
            continue
        wr = written[dpin]

        def word_at(pos):
            return wr[pos - 1] if 1 <= pos <= len(wr) else None

        pos = {}
        pos['O'] = pref[1:length + 1]
        order = by_hash(list(range(length)), 'reorder', spin, dpin)
        acc, pr = 0, []
        for k in order:
            acc += steps[k]
            pr.append(acc)
        pos['R'] = pr
        span = dlen - length
        b = int(digest('intact', spin, dpin), 16) % (span + 1) if span >= 0 else 0
        pos['P'] = list(range(b + 1, b + length + 1))

        text = {arm: [word_at(p) for p in pos[arm]] for arm in ARMS}
        if any(x is None for arm in text.values() for x in arm):
            dropped += 1
            continue

        item_no += 1
        batch = batch_of[spin]
        has_far = int(length >= FAR)
        pair_rows.append(dict(
            item=item_no, batch=batch, source=spin, source_family=s['family'],
            source_panel=s['panel'], source_lang=s['lang'],
            source_opening_lexical=int(s['lexical']),
            source_seq_shared_families=len(seq_families[s['seq18']]),
            dest=dpin, dest_family=d['family'], dest_panel=d['panel'], dest_lang=d['lang'],
            dest_words=dlen, reach=length, has_far=has_far,
            panel_pairing='cross' if s['panel'] != d['panel'] else 'same',
            sum12=s['sum12'], sum18=s['sum18'], sum24=s['sum24']))

        for arm in ARMS:
            w = text[arm]
            op = profile(w[:UNIT])
            cp = profile(w[UNIT:MID])
            cid = digest('card', batch, item_no, arm)
            arm_rows.append(dict(
                item=item_no, batch=batch, kind=arm, card=cid, length=length,
                has_far=has_far, positions=' '.join(map(str, pos[arm])),
                open_content=op['content'], open_particle=op['particle'],
                open_letter=op['letter'], open_symbol=op['symbol'],
                open_distinct=op['distinct'],
                cont_content=cp['content'], cont_particle=cp['particle']))
            cards.append(dict(
                card=cid, batch=batch, item=item_no, kind=arm, length=length, has_far=has_far,
                opening=' '.join(w[:UNIT]),
                full18=' '.join(w[:MID]),
                full24=' '.join(w[:FAR]) if has_far else ''))

    # card_id: a stable, content-free blind handle, ordered by digest over the whole deck.
    order = sorted(range(len(cards)), key=lambda k: cards[k]['card'])
    cardno = {cards[k]['card']: i for i, k in enumerate(order, 1)}
    for c in cards:
        c['card_id'] = cardno[c['card']]
    for a in arm_rows:
        a['card_id'] = cardno[a['card']]

    primary_items = sum(r['batch'] == 'primary' for r in pair_rows)
    confirm_items = sum(r['batch'] == 'confirm' for r in pair_rows)
    far_primary = sum(r['batch'] == 'primary' and r['has_far'] for r in pair_rows)
    power_warning = (primary_items < MIN_PRIMARY
                     or len(src_families) < MIN_PRIMARY
                     or len(dest_families) < MIN_PRIMARY)

    # Text-free outputs.
    funnel = dict(
        parameters=dict(min_words=MIN_WORDS, unit=UNIT, mid=MID, far=FAR,
                        primary_n=PRIMARY_N, reserve_n=RESERVE_N, min_primary=MIN_PRIMARY,
                        aqdas_family=AQDAS_FAMILY, panels=list(PANELS), arms=list(ARMS)),
        checks=dict(forms_index_entries=len(value), long_works=n,
                    primary_items=primary_items, confirm_items=confirm_items,
                    far_available_primary=far_primary, dropped=dropped),
        corpus=dict(available_starting_windows_18=available_windows,
                    max_paragraph_observed=max_paragraph, tokens_in_long_works=long_tokens,
                    content_fraction_in_long_works=round(long_content / long_tokens, 4)
                    if long_tokens else 0),
        supply=dict(
            long_works=n,
            long_works_by_panel=dict(Counter(w['panel'] for w in works)),
            lexical_openings=sum(w['lexical'] for w in works),
            openings_reach18=sum(w['sum18'] is not None for w in works),
            eligible_sources=len(eligible),
            distinct_source_families=len(src_families),
            distinct_dest_families=len(dest_families),
            distinct_instruction_sequences=len(seq_families),
            max_families_sharing_one_sequence=shared_seq_families,
            independent_pairs_selected=len(items)),
        power=dict(primary_items=primary_items, confirm_items=confirm_items,
                   discordant_ceiling_note='McNemar power is bounded by opening-connected '
                   'pairs, which the reading determines; see design.md',
                   power_warning=bool(power_warning)),
        reference_pilot=dict(reach18_pairs=PILOT_REACH18_PAIRS))
    with (out / 'funnel.json').open('x', encoding='utf8') as f:
        f.write(json.dumps(funnel, indent=2, sort_keys=True) + '\n')

    work_rows = [dict(pin=w['pin'], family=w['family'], panel=w['panel'], lang=w['lang'],
                      words=w['words'], opening_lexical=int(w['lexical']), opening_run=w['run'],
                      sum12='' if w['sum12'] is None else w['sum12'],
                      sum18='' if w['sum18'] is None else w['sum18'],
                      sum24='' if w['sum24'] is None else w['sum24'])
                 for w in works]
    table(out / 'works.csv',
          'pin family panel lang words opening_lexical opening_run sum12 sum18 sum24', work_rows)
    table(out / 'pairs.csv',
          'item batch source source_family source_panel source_lang source_opening_lexical '
          'source_seq_shared_families dest dest_family dest_panel dest_lang dest_words reach '
          'has_far panel_pairing sum12 sum18 sum24',
          sorted(pair_rows, key=lambda r: r['item']))
    table(out / 'arms.csv',
          'card_id card batch item kind length has_far positions open_content open_particle '
          'open_letter open_symbol open_distinct cont_content cont_particle',
          sorted(arm_rows, key=lambda r: r['card_id']))

    # Blind unlabelled cards, in card_id order. Stage A holds only words 1-12; Stage B holds
    # 1-18; the far suffix and the confirmation batch are separate files for later stages.
    def write_cards(path, rows, text_key):
        rows = sorted(rows, key=lambda c: c['card_id'])
        out_rows = [dict(card_id=c['card_id'], text=c[text_key], reviewer_connected='',
                         reviewer_assertion='', reviewer_cont='', reviewer_quotation='',
                         reviewer_note='') for c in rows]
        table(path, 'card_id text reviewer_connected reviewer_assertion reviewer_cont '
                    'reviewer_quotation reviewer_note', out_rows, '\t')
        path.chmod(0o600)

    prim = [c for c in cards if c['batch'] == 'primary']
    conf = [c for c in cards if c['batch'] == 'confirm']
    write_cards(private / 'review_open.tsv', prim, 'opening')
    write_cards(private / 'review_cont.tsv', prim, 'full18')
    write_cards(private / 'reserved_far.tsv', [c for c in prim if c['has_far']], 'full24')
    write_cards(private / 'reserved_confirm_open.tsv', conf, 'opening')
    write_cards(private / 'reserved_confirm_cont.tsv', conf, 'full18')

    summary = {}
    for part in (funnel['checks'], funnel['supply'], funnel['power']):
        summary.update(part)          # update tolerates the shared item counts; ** would not
    print(json.dumps(summary, indent=2, sort_keys=True))


# ---------------------------------------------------------------------------
# Reference implementation of the two prespecified tests (design.md, section 6).
# This is NOT called by the preparation run. An analyst runs it on the filled
# review files after Stage B is locked. Python 3.9 standard library only.
def exact_mcnemar(n10, n01):
    """Two-sided exact McNemar p-value from discordant counts (binomial at 1/2)."""
    from math import comb
    m = n10 + n01
    if m == 0:
        return 1.0
    k = min(n10, n01)
    tail = sum(comb(m, i) for i in range(0, k + 1)) / (2 ** m)
    return min(1.0, 2 * tail)


def wilcoxon_signed_rank(diffs):
    """Two-sided Wilcoxon signed-rank statistic and a normal-approx p for paired 0-6 scores.

    Exact enumeration is used for small samples; a continuity-corrected normal
    approximation otherwise. Zero differences are dropped (standard).
    """
    from math import erfc, sqrt
    d = [x for x in diffs if x != 0]
    n = len(d)
    if n == 0:
        return 0.0, 1.0
    order = sorted(range(n), key=lambda i: abs(d[i]))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(d[order[j + 1]]) == abs(d[order[i]]):
            j += 1
        r = (i + j) / 2 + 1
        for t in range(i, j + 1):
            ranks[order[t]] = r
        i = j + 1
    w_plus = sum(ranks[i] for i in range(n) if d[i] > 0)
    if n <= 20:
        from itertools import product
        total = 0
        count = 0
        absr = [abs(r) for r in ranks]
        for signs in product((0, 1), repeat=n):
            s = sum(absr[i] for i in range(n) if signs[i])
            total += 1
            if s <= min(w_plus, sum(absr) - w_plus):
                count += 1
        return w_plus, min(1.0, 2 * count / total)
    mean = n * (n + 1) / 4
    var = n * (n + 1) * (2 * n + 1) / 24
    z = (abs(w_plus - mean) - 0.5) / sqrt(var)
    return w_plus, erfc(z / sqrt(2))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B continuation.py RAW OUT')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
