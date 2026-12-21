"""Find explicit vocabulary covers in Arabic and Persian prose."""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "land-and-lord"))
from turns import corpus, save, normalized, ARTICLES, PREFIXES  # noqa: E402

# The anchor's documented graph variants are part of the standard rule.
STANDARD = {
    "action": ("مشية", "ارادة", "قدر", "قضاء قضا", "اذن", "اجل", "كتاب"),
    "recognition": (
        "توحيد",
        "معاني",
        "ابواب",
        "امام",
        "اركان",
        "نقباء نقبا",
        "نجباء نجبا",
    ),
    "existence": ("انبياء انبيا", "انس", "جن", "ملك", "حيوان", "نبات", "جماد"),
}
EXPAND = {
    "action": ("مشيه مشيت", "اراده ارادت", "", "", "اذونات", "اجال", ""),
    "recognition": (
        "",
        "معانيه معانيها",
        "بابها بابهاي",
        "امامة امامه امامت ائمة ائمه امامان",
        "",
        "نقيبان",
        "نجيبان",
    ),
    "existence": (
        "نبي نبيين نبيون نبيان پيامبران پيمبران",
        "انسان انسانها انسانهاي بشر",
        "جنه جني جنيان اجنه",
        "ملائكة ملائكه ملايكة ملايكه ملائك ملايك فرشتگان فرشتهها فرشتههاي",
        "حيوانات حيوانها حيوانهاي جانوران",
        "نباتات نباتها نباتهاي گياهان",
        "جمادات جمادها جمادهاي",
    ),
}
CHANNELS = {
    "action": "action",
    "recognition": "recognition",
    "recognition_bayan": "recognition",
    "existence": "existence",
}
AMBIGUOUS = {
    "action": set(range(1, 8)),
    "recognition": {2, 3, 4, 5, 6, 7},
    "recognition_bayan": set(range(1, 8)),
    "existence": {2, 3, 4, 5},
}
FORWARD = "1234567"
PATTERNS = {
    "action": {
        FORWARD: "forward",
        FORWARD[::-1]: "reverse",
        "1243567": "determination_decree_swapped",
        "1234576": "book_term_swapped",
        "1243576": "both_pairs_swapped",
    },
    "existence": {FORWARD: "jinn_first", "1243567": "angels_first"},
}
MODES = ("standard", "expanded")
LIMITS = (128, 512)
FILES = (
    "full.csv",
    "records.csv",
    "partial.csv",
    "jinn-angel.csv",
    "overlaps.csv",
    "anchors.csv",
    "counts.json",
)


def index_forms():
    index = defaultdict(dict)
    for mode, (channel, family) in product(MODES, CHANNELS.items()):
        for label, (standard, extra) in enumerate(
            zip(STANDARD[family], EXPAND[family], strict=True), 1
        ):
            if channel == "recognition_bayan" and label == 1:
                standard = "بيان"
                extra = ""
            roots = standard if mode == "standard" else f"{standard} {extra}"
            for prefix, term in product(PREFIXES + ARTICLES, roots.split()):
                word = prefix + normalized(term)
                previous = index[word].setdefault((mode, channel), label)
                assert previous == label, (word, channel)
    return index


def covers(hits, size, limit, required=frozenset()):
    """Yield inclusion-minimal hit slices covering size labels and required ones."""
    counts = Counter()
    left = 0
    for right, (end, label) in enumerate(hits):
        counts[label] += 1
        while end - hits[left][0] + 1 > limit:
            counts[hits[left][1]] -= 1
            if not counts[hits[left][1]]:
                del counts[hits[left][1]]
            left += 1
        if len(counts) < size or not required <= counts.keys():
            continue
        while True:
            first = hits[left][1]
            if counts[first] == 1:
                if len(counts) == size or first in required:
                    break
                del counts[first]
            else:
                counts[first] -= 1
            left += 1
        yield hits[left : right + 1]
        del counts[hits[left][1]]
        left += 1


def width(hits):
    return hits[-1][0] - hits[0][0] + 1


def span_key(hits):
    return width(hits), hits[0][0]


def locate(at, i):
    return "%d.%d" % at[i]


def label_order(hits):
    return "".join(map(str, dict.fromkeys(label for _, label in hits)))


def middle_pair(order):
    if "3" in order and "4" in order:
        return "jinn_first" if order.index("3") < order.index("4") else "angels_first"
    return ""


def detail(words, at, channel, hits):
    a, b = hits[0][0], hits[-1][0]
    first = {}
    for pos, label in hits:
        first.setdefault(label, pos)
    order = label_order(hits)
    return dict(
        start=locate(at, a),
        end=locate(at, b),
        width=width(hits),
        order=order,
        middle_pair=middle_pair(order) if channel == "existence" else "",
        pattern=PATTERNS.get(channel, {FORWARD: "forward"}).get(order, "other"),
        first=" | ".join(f"{t}:{locate(at, i)}={words[i]}" for t, i in first.items()),
        ambiguous=" | ".join(
            f"{t}:{locate(at, i)}={words[i]}"
            for i, t in hits
            if t in AMBIGUOUS[channel]
        ),
        before=" ".join(words[max(0, a - 12) : a]),
        text=" ".join(words[a : b + 1]),
        after=" ".join(words[b + 1 : b + 13]),
    )


def clusters(spans):
    cluster = []
    end = -1
    for span in spans:
        if cluster and span[0][0] > end:
            yield cluster
            cluster = []
        cluster.append(span)
        end = span[-1][0]
    if cluster:
        yield cluster


def write(path, rows, fields):
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields.split(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def study_record(pin, words, at, index, tables, totals):
    panel = pin[:2]
    totals["corpus"][panel].update(records=1, tokens=len(words))
    groups = defaultdict(list)
    for pos, word in enumerate(words):
        for key, label in index.get(word, {}).items():
            groups[key].append((pos, label))
    if pin == "BB00021":
        for paragraph, channel, anchor in (
            (71, "recognition", "النقبا"),
            (73, "action", "قضا"),
            (84, "existence", "الملك"),
        ):
            hits = [
                hit for hit in groups["standard", channel] if at[hit[0]][0] == paragraph
            ]
            span = min(covers(hits, 7, 128), key=span_key)
            row = detail(words, at, channel, span)
            assert row["order"] == FORWARD and f"={anchor}" in row["first"]
            tables["anchors"].append(
                dict(pin=pin, paragraph=paragraph, channel=channel, **row)
            )

    for mode in MODES:
        within, wider = {}, {}
        for channel in CHANNELS:
            hits = groups[mode, channel]
            tag = dict(pin=pin, mode=mode, channel=channel)
            full = wider[channel] = list(covers(hits, 7, 512))
            within[channel] = [span for span in full if width(span) <= 128]
            for limit in LIMITS:
                selected = within[channel] if limit == 128 else full
                count = Counter()
                for number, cluster in enumerate(clusters(selected), 1):
                    representative = min(cluster, key=span_key)
                    count["clusters"] += 1
                    for span in cluster:
                        row = detail(words, at, channel, span)
                        rep = span is representative
                        count["intervals"] += 1
                        count["interval_" + row["pattern"]] += 1
                        if row["middle_pair"]:
                            count["interval_pair_" + row["middle_pair"]] += 1
                        if rep:
                            count["rep_" + row["pattern"]] += 1
                            if row["middle_pair"]:
                                count["rep_pair_" + row["middle_pair"]] += 1
                        tables["full"].append(
                            dict(
                                **tag,
                                limit=limit,
                                cluster=number,
                                representative=int(rep),
                                **row,
                            )
                        )
                totals["full"][f"{panel}/{mode}/{channel}/{limit}"].update(
                    records=bool(selected), **count
                )
                if selected:
                    tables["records"].append(
                        dict(
                            **tag,
                            limit=limit,
                            intervals=count["intervals"],
                            clusters=count["clusters"],
                        )
                    )

            candidate = within[channel]
            size = min(7, len({label for _, label in hits}))
            while size > 0 and not candidate:
                candidate = list(covers(hits, size, 128))
                if not candidate:
                    size -= 1
            totals["partial"][f"{panel}/{mode}/{channel}"][str(size)] += 1
            row = {}
            if candidate:
                span = min(candidate, key=span_key)
                row = dict(
                    start=locate(at, span[0][0]),
                    end=locate(at, span[-1][0]),
                    width=width(span),
                    order=label_order(span),
                )
            tables["partial"].append(dict(**tag, distinct=size, **row))

            if channel == "existence":
                best = min(covers(hits, 4, 128, {3, 4}), key=span_key, default=None)
                if best:
                    row = detail(words, at, channel, best)
                    tables["jinn-angel"].append(dict(**tag, **row))
                    totals["control"][f"{panel}/{mode}"][row["middle_pair"]] += 1

        for limit, spans in zip(LIMITS, (within, wider), strict=True):
            for x, y in combinations(CHANNELS, 2):
                if CHANNELS[x] == CHANNELS[y]:
                    continue
                pairs = 0
                for a, b in product(spans[x], spans[y]):
                    start = min(a[0][0], b[0][0])
                    end = max(a[-1][0], b[-1][0])
                    if end - start + 1 > 512:
                        continue
                    pairs += 1
                    tables["overlaps"].append(
                        dict(
                            pin=pin,
                            mode=mode,
                            limit=limit,
                            first_channel=x,
                            second_channel=y,
                            start=locate(at, start),
                            end=locate(at, end),
                            width=end - start + 1,
                            first_start=locate(at, a[0][0]),
                            first_end=locate(at, a[-1][0]),
                            second_start=locate(at, b[0][0]),
                            second_end=locate(at, b[-1][0]),
                            first_order=label_order(a),
                            second_order=label_order(b),
                        )
                    )
                if pairs:
                    totals["overlaps"][f"{panel}/{mode}/{x}/{y}/{limit}"].update(
                        records=1, pairs=pairs
                    )


def compute(base, school, out):
    index = index_forms()
    tables = defaultdict(list)
    totals = {
        group: defaultdict(Counter)
        for group in ("corpus", "full", "partial", "control", "overlaps")
    }
    for pin, words, at in corpus(base, school):
        study_record(pin, words, at, index, tables, totals)
    tag = "pin mode channel"
    detail_fields = (
        "start end width order middle_pair pattern first ambiguous before text after"
    )
    fields = {
        "full": f"{tag} limit cluster representative {detail_fields}",
        "records": f"{tag} limit intervals clusters",
        "partial": f"{tag} distinct start end width order",
        "jinn-angel": f"{tag} {detail_fields}",
        "overlaps": (
            "pin mode limit first_channel second_channel start end width first_start "
            "first_end second_start second_end first_order second_order"
        ),
        "anchors": f"pin paragraph channel {detail_fields}",
    }
    for name, columns in fields.items():
        write(out / f"{name}.csv", tables[name], columns)
    save(out / "counts.json", totals)
    return totals


if __name__ == "__main__":
    compute(*map(Path, sys.argv[1:]), HERE)
