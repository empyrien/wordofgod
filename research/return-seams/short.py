#!/usr/bin/env python3
"""Does a repeated "when" (idha, lamma) take up a sentence that was left unfinished?

Usage: python3 -B short.py RAW OUT            study part, splits 0-3
       python3 -B short.py RAW OUT holdout    split 4, once, after the study is settled

Reads records.csv and forms.tsv in RAW. Writes summary.json, cases.csv, packet.csv
and packet-key.csv in OUT, which must be new or empty. No source wording is written.
See short.md for the method.

    opening + word | words between | opening + word | the same number of words

Offline, Python 3.9, standard library only. All settings and word lists were fixed
before any data were seen.
"""

import csv
import json
import random
import sys
import unicodedata
from collections import Counter, namedtuple
from pathlib import Path

IDHA, LAMMA = 'اذا', 'لما'
NAMES = {IDHA: 'idha', LAMMA: 'lamma'}
AND, SO = 'و', 'ف'
GAP_MIN = 4             # words between the two openings; room for a clause
GAP_MAX = 39            # seam.py began at 40
BANDS = (10, 20)        # comparisons are made within 4-9, 10-19 and 20-39 words
EDGE = 3                # words each side when looking for an uninterrupted copy (as seam.py)
HELD = 4                # the masked split
FOCUS = ('BB', 'BH')
FAMILIES_MIN = 30       # needed in every group
DRAWS = 2000            # bootstrap resamples of families
TRIPLES = 12            # reader triples for each particle
READ_ON = 20            # words shown to readers after the second opening
GROUPS = ('target', 'and', 'other')
TANWIN, SHADDA = 'ً', 'ّ'

LETTERS = {'ى': 'ي', 'ی': 'ي', 'ک': 'ك', 'ة': 'ه', 'ە': 'ه', 'ہ': 'ه', 'ٱ': 'ا',
           'ء': '', 'ـ': ''}

Opening = namedtuple('Opening', 'at particle link')
Pair = namedtuple('Pair', 'group particle i j gap before after')
Case = namedtuple('Case', Pair._fields + (
    'pin', 'para', 'family', 'panel', 'split', 'size', 'key', 'joined', 'opening'))
Lone = namedtuple('Lone', 'before after pin family panel split key')
Record = namedtuple('Record', 'family panel lang split')


def stop(message):
    raise SystemExit('short.py: ' + message)


# ------------------------------------------------------------------------- words

def plain(word):
    """Letters only, without vowels, hamzas or stretching. Used for comparing."""
    out = []
    for ch in unicodedata.normalize('NFKD', word):
        ch = LETTERS.get(ch, ch)
        if ch.isalpha():
            out.append(ch)
    return ''.join(out)


class Plain(dict):
    def __missing__(self, word):
        value = self[word] = plain(word)
        return value


FORMS = {link + p: (p, link) for p in (IDHA, LAMMA) for link in ('', AND, SO)}

# "Reply words": fa- joined to a function word. After idha these normally begin the
# answer. Ambiguous spellings such as فلك (ark, sphere) and فهم (understanding) are out.
REPLIES = frozenset(map(plain, (
    'فان فانه فانها فانهم فانك فانكم فاني فانني فانا فاننا فانما '
    'فلا فلم فلن فليس فليكن فما فقد فسوف فقل '
    'فهو فهي فذلك فتلك فأولئك فهذا فهذه فعليه فعليك فعليكم فله فلهم فلكم').split()))


def openings(written, words):
    """Every idha or lamma that can open a clause, in order.

    Left out: idha written with tanwin or followed at once by a reply word (it means
    "then"), and lamma with neither a connective nor a written shadda (usually li-ma).
    """
    out = []
    for at in range(len(words) - 1):
        if words[at] not in FORMS or not words[at + 1]:
            continue
        particle, link = FORMS[words[at]]
        if not link and at and words[at - 1] in (AND, SO):
            link = words[at - 1]
        marks = unicodedata.normalize('NFD', written[at])
        if particle == IDHA and (TANWIN in marks or words[at + 1] in REPLIES):
            continue
        if particle == LAMMA and not link and SHADDA not in marks:
            continue
        out.append(Opening(at, particle, link))
    return out


def first_reply(words, start, end):
    return next((x for x in range(start, end) if words[x] in REPLIES), None)


def scan(words, opens):
    """Neighbouring openings of one particle, sorted into the three groups.

    target  same following word, second opening without "and"
    and     same following word, second opening with "and"
    other   different following word, second opening without "and"
    """
    out = []
    for particle in (IDHA, LAMMA):
        seq = [o for o in opens if o.particle == particle]
        for k in range(len(seq) - 1):
            i, j, link = seq[k].at, seq[k + 1].at, seq[k + 1].link
            gap = j - i - 2
            if not GAP_MIN <= gap <= GAP_MAX or j + 2 + gap > len(words):
                continue
            same = words[i + 1] == words[j + 1]
            if link == AND and not same:
                continue
            group = ('and' if link == AND else 'target') if same else 'other'
            before = after = None
            if particle == IDHA:
                third = seq[k + 2].at if k + 2 < len(seq) else len(words)
                before = first_reply(words, i + 2, j)
                after = first_reply(words, j + 2, min(j + 2 + gap, third))
            out.append(Pair(group, particle, i, j, gap, before, after))
    return out


def lone(words, opens):
    """Single idha openings with room to be interrupted artificially.

    Gives the distance back to the nearest reply word and the offset of the first
    one after the opening. GAP_MAX + 1 means none within reach.
    """
    out, none = [], GAP_MAX + 1
    spots = [o.at for o in opens if o.particle == IDHA]
    for k, p in enumerate(spots):
        if (p < GAP_MAX or p + 2 + GAP_MAX > len(words)
                or (k and p - spots[k - 1] <= GAP_MAX)
                or (k + 1 < len(spots) and spots[k + 1] < p + 2 + GAP_MAX)):
            continue
        back = next((d for d in range(1, GAP_MAX + 1) if words[p - d] in REPLIES), none)
        found = first_reply(words, p + 2, p + 2 + GAP_MAX)
        out.append((p, back, none if found is None else found - p - 2))
    return out


def joined(words, particle, i, j):
    """Words before opening i, then opening j and the words after it."""
    if i < EDGE:
        return None
    return (tuple(words[i - EDGE:i]) + (particle, words[j + 1])
            + tuple(words[j + 2:j + 2 + EDGE]))


# ------------------------------------------------------------------------- input

def load_records(path):
    out = {}
    with open(path, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            split = int(row['split'])
            if split not in range(5):
                stop('split outside 0..4 for ' + row['pin'])
            out[row['pin']] = Record(row['family'], row['panel'], row['lang'], split)
    return out


def read_forms(path, records, held):
    cases, lones, seen, users = [], [], {}, {}
    notes = Counter(paragraphs_read=0, paragraphs_masked=0, paragraphs_not_in_records=0)
    cache = Plain()
    with open(path, encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            cells = line.rstrip('\r\n').split('\t')
            if len(cells) < 3:
                continue
            pin, para = cells[0], cells[1]
            rec = records.get(pin)
            if rec is None:
                notes['paragraphs_not_in_records'] += 1
                continue
            if rec.split == HELD and not held:
                notes['paragraphs_masked'] += 1
                continue
            notes['paragraphs_read'] += 1
            written = [w for w in cells[2:] if w.strip()]
            words = [cache[w] for w in written]
            if FORMS.keys().isdisjoint(words):
                continue
            opens = openings(written, words)
            for o in opens:
                text = joined(words, o.particle, o.at, o.at)
                if text:
                    seen.setdefault(text, set()).add((rec.family, pin, para, o.at))
                users.setdefault((o.particle, words[o.at + 1]), set()).add(rec.family)
            if rec.panel not in FOCUS or rec.lang != 'ar':
                continue
            for p in scan(words, opens):
                body = words[p.i + 1:p.j]
                if body[-1] in (AND, SO):
                    body = body[:-1]
                key = (p.particle,) + tuple(body) + (words[p.j + 1],)
                cases.append(Case(*p, pin, para, rec.family, rec.panel, rec.split,
                                  len(words), key, joined(words, p.particle, p.i, p.j),
                                  (p.particle, words[p.j + 1])))
            for p, back, ahead in lone(words, opens):
                lones.append(Lone(back, ahead, pin, rec.family, rec.panel, rec.split,
                                  tuple(words[p + 1:p + 2 + GAP_MAX])))
    return cases, lones, seen, users, notes


def fresh(items, held):
    """One copy of each passage. A holdout run also drops copies of study passages."""
    used = {x.key for x in items if x.split != HELD} if held else set()
    out = []
    for x in items:
        if held and x.split != HELD:
            continue
        if x.key not in used:
            used.add(x.key)
            out.append(x)
    return out


def connective_in_copies(cases, held):
    """Do copies of one passage agree on whether the second opening has "and"?"""
    places = {}
    for c in cases:
        if c.group != 'other' and (c.split == HELD) == held:
            places.setdefault(c.key, []).append(c.group)
    several = [x for x in places.values() if len(x) > 1]
    return {'passages_with_several_copies': len(several),
            'copies_disagree': sum(len(set(x)) > 1 for x in several)}


# ------------------------------------------------------------------- measurement

def band(gap):
    return sum(gap >= b for b in BANDS)


def observations(cases, lones):
    """(family, group, stratum, score) for idha.

    Score is +1 when a reply word stands only after the second opening, -1 when it
    stands only before, and 0 otherwise. In "planted" cases a real sentence is cut
    after four words and the text that preceded it is moved into the cut.
    """
    obs, gaps = [], {}
    for c in cases:
        if c.particle == IDHA:
            obs.append((c.family, c.group, (c.panel, band(c.gap)),
                        (c.after is not None) - (c.before is not None)))
            if c.group == 'target':
                gaps.setdefault(c.panel, []).append(c.gap)
    turn = Counter()
    for x in lones:
        if x.panel in gaps:
            gap = gaps[x.panel][turn[x.panel] % len(gaps[x.panel])]
            turn[x.panel] += 1
            early = x.after < GAP_MIN or x.before <= gap - GAP_MIN
            obs.append((x.family, 'planted', (x.panel, band(gap)),
                        (x.after < gap) - early))
    return obs


def contrast(obs, group, control):
    """Difference in mean score, within author and distance. Each family counts once
    in each group, and families are resampled for the 95% interval."""
    size = Counter((family, g) for family, g, _, _ in obs)
    strata = sorted({s for _, _, s, _ in obs})
    cells = {}
    for family, g, s, score in obs:
        if g in (group, control):
            cell = cells.setdefault(family, {}).setdefault((g, s), [0.0, 0.0])
            cell[0] += 1 / size[family, g]
            cell[1] += score / size[family, g]
    names = sorted(cells)

    def difference(chosen):
        total = {(g, s): [0.0, 0.0] for g in (group, control) for s in strata}
        for family in chosen:
            for key, (weight, value) in cells[family].items():
                total[key][0] += weight
                total[key][1] += value
        gain = weight = 0.0
        for s in strata:
            a, b = total[group, s], total[control, s]
            if a[0] and b[0]:
                gain += a[1] - a[0] * b[1] / b[0]
                weight += a[0]
        return gain / weight if weight else None

    out = {'mean': difference(names), 'low': None, 'high': None}
    if out['mean'] is None:
        return out
    rng = random.Random('short:%s:%s' % (group, control))
    draws = [difference(rng.choices(names, k=len(names))) for _ in range(DRAWS)]
    draws = sorted(d for d in draws if d is not None)
    if len(draws) >= 0.9 * DRAWS:
        out['low'] = draws[int(0.025 * len(draws))]
        out['high'] = draws[int(0.975 * len(draws))]
    return out


def above(e):
    return e['low'] is not None and e['low'] > 0


def decide(families, planted, target):
    if min(families.values()) < FAMILIES_MIN:
        return 'COULD_NOT_TEST', 'Fewer than %d families in some group.' % FAMILIES_MIN
    if not all(map(above, planted.values())):
        return 'TOO_WEAK', 'Planted interruptions were not told apart from the controls.'
    if all(map(above, target.values())):
        return 'LEANS_TO_RETURN', ('The answer is delayed past the second opening more '
                                   'often than in both controls. Readers must confirm.')
    return 'NOT_SHOWN', 'No clear advantage over both controls.'


# ------------------------------------------------------------------------ output

def elsewhere(c, seen):
    """Is the joined wording already found in one piece at another place?"""
    if c.joined is None:
        return 'not checked'
    families = {family for family, pin, para, at in seen.get(c.joined, ())
                if (pin, para) != (c.pin, c.para) or at not in (c.i, c.j)}
    if families - {c.family}:
        return 'other family'
    return 'same family' if families else 'not found'


def choose_packet(cases):
    rng = random.Random('short:packet')
    used, items, number = set(), [], 0
    for particle in (IDHA, LAMMA):
        pools = {g: [c for c in cases if c.particle == particle and c.group == g]
                 for g in GROUPS}
        for g in GROUPS:
            rng.shuffle(pools[g])
        made = 0
        for c in pools['target']:
            if made == TRIPLES:
                break
            if c.family in used:
                continue
            trio, taken = [c], {c.family}
            for g in ('and', 'other'):
                match = next((x for x in pools[g]
                              if x.panel == c.panel and band(x.gap) == band(c.gap)
                              and x.family not in used and x.family not in taken), None)
                if match is not None:
                    trio.append(match)
                    taken.add(match.family)
            if len(trio) == 3:
                made += 1
                number += 1
                used |= taken
                items.extend((number, x) for x in trio)
    rng.shuffle(items)
    return items


def write_csv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def tidy(x):
    if isinstance(x, float):
        return round(x, 4)
    if isinstance(x, dict):
        return {str(k): tidy(v) for k, v in x.items()}
    return x


def describe(cases, found):
    out = {}
    for particle in (IDHA, LAMMA):
        for g in GROUPS:
            some = [c for c in cases if c.particle == particle and c.group == g]
            row = {'cases': len(some), 'families': len({c.family for c in some})}
            if particle == IDHA:
                row['reply_only_after'] = sum(
                    c.before is None and c.after is not None for c in some)
                row['reply_only_before'] = sum(
                    c.before is not None and c.after is None for c in some)
                row['reply_in_both'] = sum(
                    c.before is not None and c.after is not None for c in some)
                row['reply_in_neither'] = sum(
                    c.before is None and c.after is None for c in some)
            row['joined_words_elsewhere'] = dict(Counter(found[c] for c in some))
            out['%s_%s' % (NAMES[particle], g)] = row
    return out


def self_check():
    """One known passage and a few invented examples with known answers."""
    pad = ['كلمة'] * 40

    def run(text):
        written = text.split() + pad
        words = [plain(w) for w in written]
        return scan(words, openings(written, words))

    # Qur'an 2:89, the textbook return. The لما in the middle is li-ma, not lamma.
    got = run('ولما جاءهم كتاب من عند الله مصدق لما معهم وكانوا من قبل '
              'يستفتحون على الذين كفروا فلما جاءهم ما عرفوا كفروا به')
    if got != [Pair('target', LAMMA, 0, 16, 14, None, None)]:
        stop('self-check failed: the known return was not found')
    # Invented: a finished sentence, then a parallel one.
    text = 'اذا جاء رجل من اهل القرية فإنه ضيف %s جاء'
    if run(text % 'وإذا') != [Pair('and', IDHA, 0, 8, 6, 6, None)]:
        stop('self-check failed: parallel sentence with "and"')
    if run(text % 'إذا') != [Pair('target', IDHA, 0, 8, 6, 6, None)]:
        stop('self-check failed: parallel sentence without "and"')
    if run(text % 'إذاً'):
        stop('self-check failed: "then" was taken for "when"')
    obs = [('f1', 'target', ('BB', 0), 1), ('f2', 'and', ('BB', 0), 0)]
    if contrast(obs, 'target', 'and')['mean'] != 1:
        stop('self-check failed: arithmetic')


def main():
    args = sys.argv[1:]
    held = args[2:] == ['holdout']
    if len(args) != 2 and not held:
        stop('usage: python3 -B short.py RAW OUT [holdout]')
    raw, out = Path(args[0]).resolve(), Path(args[1]).resolve()
    if out == raw or raw in out.parents:
        stop('OUT must lie outside RAW')
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        stop('OUT must be new or empty')
    self_check()

    records = load_records(raw / 'records.csv')
    everything, lones, seen, users, notes = read_forms(raw / 'forms.tsv', records, held)
    cases, lones = fresh(everything, held), fresh(lones, held)
    found = {c: elsewhere(c, seen) for c in cases}

    obs = observations(cases, lones)
    families = {g: len({f for f, x, _, _ in obs if x == g}) for g in GROUPS + ('planted',)}
    target = {g: contrast(obs, 'target', g) for g in ('and', 'other')}
    planted = {g: contrast(obs, 'planted', g) for g in ('and', 'other')}
    answer, reason = decide(families, planted, target)
    items = choose_packet(cases)

    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / 'cases.csv', [
        'pin', 'paragraph', 'family', 'panel', 'particle', 'group', 'first_opening',
        'second_opening', 'words_between', 'reply_before', 'reply_after',
        'families_with_opening', 'joined_words_elsewhere'], [
        [c.pin, c.para, c.family, c.panel, NAMES[c.particle], c.group, c.i + 1, c.j + 1,
         c.gap, '' if c.before is None else c.before + 1,
         '' if c.after is None else c.after + 1, len(users[c.opening]), found[c]]
        for c in cases])
    write_csv(out / 'packet.csv', [
        'item', 'pin', 'paragraph', 'from_word', 'to_word', 'second_opening'], [
        [k, c.pin, c.para, c.i + 1, min(c.size, c.j + 2 + READ_ON), c.j + 1]
        for k, (_, c) in enumerate(items, 1)])
    write_csv(out / 'packet-key.csv', ['item', 'triple', 'particle', 'group'], [
        [k, triple, NAMES[c.particle], c.group] for k, (triple, c) in enumerate(items, 1)])

    summary = {
        'part': 'holdout, split 4' if held else 'study, splits 0-3',
        'answer': answer,
        'reason': reason,
        'target_minus_control': target,
        'planted_minus_control': planted,
        'target_effect_as_share_of_planted': {
            g: (target[g]['mean'] / planted[g]['mean'] if above(planted[g])
                and target[g]['mean'] is not None else None) for g in target},
        'families': families,
        'groups': describe(cases, found),
        'connective_in_copies': connective_in_copies(everything, held),
        'packet_triples': len(items) // 3,
        'input': dict(notes),
        'settings': {
            'gap': '%d-%d' % (GAP_MIN, GAP_MAX), 'edge': EDGE, 'draws': DRAWS,
            'families_min': FAMILIES_MIN, 'reply_words': len(REPLIES),
            'panels': ' '.join(FOCUS), 'language': 'ar'},
    }
    with open(out / 'summary.json', 'w', encoding='utf-8') as f:
        json.dump(tidy(summary), f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('short.py: %s. %s' % (answer, reason))


if __name__ == '__main__':
    main()
