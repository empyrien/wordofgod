"""Build the public research files. Run with Python 3.9+ and Node.js 20+."""

import csv
from hashlib import sha256
import html
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import posixpath
import re
import subprocess
from urllib.parse import unquote, urlsplit
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research"
PUBLIC = ROOT / "public" / "wordofgod"
SCRIPTS = ROOT / "scripts"
REPO = "https://github.com/empyrien/wordofgod"
SITE_URL = "https://www.empyrien.com/wordofgod/"
PAGE_DESCRIPTIONS = {
    "forty-two-verses/README.md": "Count the verse marks of the Báb’s commentary on Joseph in the typed transcription and in photographs of the manuscript.",
    "forty-two-verses/protocol.md": "The sample, the reading and the two predictions fixed before the manuscript readings came back.",
    "forty-two-verses/reader-instructions.md": "The instructions given to each reader of the manuscript’s verse marks.",
    "forty-two-verses/second-reader-instructions.md": "The instructions given to each second reader of disputed places.",
    "changed-word-reading/README.md": "Read the Báb’s single changed words across all 111 chapters of the commentary on Joseph, and see where Bahá’u’lláh quotes it.",
    "changed-word-reading/protocol.md": "The spelling, alignment, span and scoring rules fixed before the held-out chapters were aligned.",
    "changed-word-reading/readers.md": "Answers of three model readers to five unlabelled word lists.",
    "changed-word-reading/manuscript-check/wording-instructions-1.md": "The instructions for reading the first fifteen disputed wordings in photographs of INBA 3.",
    "changed-word-reading/manuscript-check/wording-instructions-2.md": "The instructions for reading eighteen further disputed wordings in photographs of INBA 3.",
    "changed-word-reading/manuscript-check/letters-instructions.md": "The instructions for reading the detached letters of 24 chapters in photographs of INBA 3.",
    "changed-word-reading/manuscript-check/rescan-instructions.md": "The instructions for three places read in the library’s rescan of INBA 3.",
    "two-names/README.md": "Compare the two highest values in the Báb’s summary of 361 names and test word order in Bahá’u’lláh’s Writings.",
    "two-names/protocol.md": "Prediction rules, catalogue exclusions and controls for the initial ordered-pair test.",
    "two-names/reserve.md": "Predictions for a reserved group of passages using the preceding words alone.",
    "products/README.md": "Compare the two visitations with the ring passages in Selections and the Epistle.",
    "products/five.md": "Check complementary five-gate recitations against the Báb’s written instructions and the two Bayáns.",
    "products/readings.md": "Compare the physical readings and rival sources for two separately introduced ring sayings.",
    "products/route.md": "Follow thirteen shared passages and test the order of all remaining quotations.",
    "products/earlier.md": "Check the sequences in the Book of Names and the realm pairs following a quotation from the Báb.",
    "products/results.md": "Reproduce the word searches, source comparisons and count controls.",
    "weekday/README.md": "Compare all sixteen paired headings of a calligraphic letter with their order in the print and manuscript copies.",
    "weekday/days.md": "Follow two orders of the week and the four letters of a name in the Book of Names.",
    "weekday/letters-results.md": "Check the letter and weekday tables against two copies of the Báb’s sermon.",
    "weekday/voices.md": "Trace how Bahá’u’lláh changes grammatical person in four stations and in paired declarations.",
    "weekday/results.md": "Reproduce the weekday comparisons, pair census, speaker tests and source checks.",
    "bell/README.md": "Compare the four corners of two circular copies of the Tablet of the Bell with two orders in published Arabic texts.",
    "bell/prayers.md": "Follow the same prayer from a circular line to a horizontal one and check it in another collection.",
    "bell/counts.md": "Check two predicted endings and the five sets of 38 in the verse section for al-Aqdam.",
    "bell/names.md": "Test the name behind a verb in the Báb’s writings and a pair of first-person declarations in Bahá’u’lláh’s work.",
    "bell/results.md": "Reproduce the census, predicted gaps and controls for the four corners and the five lists.",
    "index-table/README.md": "Check a direction to look beyond a phrase in the Qurʾān against two manuscripts and conflicting genealogies.",
    "index-table/readings.md": "Compare seven gaps in the index and the order of the prayer, essay and letter tables.",
    "index-table/circle.md": "Trace the former first inscription of a circle from a Persian letter to two prescriptions by the Báb.",
    "index-table/leaves.md": "Locate three excerpts from the work between the shrines in two handwritten collections.",
    "index-table/ends.md": "Check the two instructions to write and convey a book in a further witness.",
    "index-table/results.md": "Repeat the direction search and check ordinary phrases, verse neighbours and manuscript order.",
    "copy-orders/README.md": "Read the conditional directions about writing and sending a book at the ends of two neighbouring gates.",
    "copy-orders/rubrics.md": "Check six locations against two Cambridge catalogues and a numbered manuscript.",
    "copy-orders/travellers.md": "Test the names of two travellers against the Báb’s index and two early prayers.",
    "copy-orders/roots.md": "Compare consecutive names with Qurʾānic roots and test additional words from the source verses.",
    "copy-orders/road.md": "Compare the six anniversaries with two copies and the available historical accounts.",
    "attestations/README.md": "Check the seal and the Persian ending of a short letter to ‘Alí against two copies of the Tablet of the Thousand Verses.",
    "attestations/family.md": "Follow a family from Qazvín to ‘Akká using a poet’s name and a biographical notice.",
    "attestations/bayan.md": "Compare a disputed negative in Arabic Bayán II.7 in two copies and a commentary quoted twice.",
    "attestations/controls.md": "Reproduce the quotation search across three collections and examine competing attributions.",
    "parallel-tablets/README.md": "Compare a separately copied Arabic address with the call from prison in two recensions of the Tablet to the Czar.",
    "parallel-tablets/persian.md": "Test the words of a Persian answer against the Tablet to the Shah, the Tablet to Sarráj and three manuscript copies.",
    "parallel-tablets/controls.md": "Compare thirteen royal addresses with quotation, variant readings and the message appointing a meeting in Edirne.",
    "parallel-tablets/skips.md": "Test where a repeated phrase could allow a copyist to omit one of the ten passages in chapter 101.",
    "verse-spans/README.md": "Follow the changing parallels between chapters 17, 96 and 101 of the Báb’s commentary on Joseph.",
    "verse-spans/witnesses.md": "Check the opening verse, shared passages and variant words in the Princeton, INBA and Bayanic copies.",
    "verse-spans/results.md": "Two predictions of source intervals and a comparison of 138 masked word pairs in the writings of the Báb and Bahá’u’lláh.",
    "verse-spans/controls.md": "Test word order, recurring language, alternative spacing and related quotations across both authors.",
    "friday-counts/README.md": "Follow the ending of the Friday instructions to seventeen recitation groups, a marginal line and three competing verse lists.",
    "friday-counts/arithmetic.md": "How an isolated word points to Q 112, and which other calculations fail in the source images.",
    "friday-counts/sermons.md": "Compare the words after the speaker to Moses and the next three words at the wall in two sermons.",
    "friday-counts/reproduce.md": "Verify the counts and compare the reconstructed eleven lines with the previously studied table.",
    "one-and-he/README.md": "Identify the prayer of eleven stages in the Book of Names and compare three copies of the second promise.",
    "one-and-he/stages.md": "Which chapters follow the sequence of al-ʿAdīla and where does the order change?",
    "one-and-he/names.md": "Two names and a difference of nine in the Báb’s summary and the problem of two written letters.",
    "one-and-he/recitations.md": "Compare the two prayers of five and six, the readings in each Bayán and Bahá’u’lláh’s Arabic recitations.",
    "one-and-he/reproduce.md": "Verify the searches and inspect the five page faces between two gates in Princeton 30.",
    "last-gate/README.md": "How an index of 361 names points to a missing heading between two Princeton images.",
    "last-gate/nine.md": "Follow the reference to nine to a numbered manuscript of the Book of Names.",
    "last-gate/extracts.md": "Compare the nineteen prayers, a verse on beauty and distant extracts in Arabic and Persian records.",
    "letter-points/README.md": "Can the number in a table select the right dots of a word? Check 209 names and the two suggested repairs.",
    "letter-points/witnesses.md": "Read the Princeton grid beside the printed Book of Five Modes and compare two numerical series.",
    "two-counts/README.md": "Two ways of adding digits constrain the last letter of the Point in the answer to Shaykh Náṣiru’d-Dín.",
    "two-counts/nine.md": "An explicit comparison of two names in the Book of Names and a test of four written forms.",
    "two-counts/readings.md": "The ninth year in the Arabic Bayán and in twelve later quotations, with three images of the disputed article.",
    "third-letter/README.md": "Follow the opening, marginal note and five closing instructions through four copies of the Seven Valleys.",
    "third-letter/sources.md": "Identify the parallel in two orders of the Fifteen Letters and test 170 additional verse forecasts.",
    "word-chains/README.md": "Check a succession of verbs in a lament, a count in the Book of Five Modes and two exact word tests.",
    "second-alphabet/README.md": "Compare two orders in prayers and check lām-alif in four endings.",
    "shadow-words/README.md": "How the Báb alludes to an unnamed epithet in his commentary on Light.",
    "unfinished-verses/README.md": "A parallel in Letter III and a variant in the preamble of the Seven Valleys.",
    "quotation-windows/README.md": "Can other verses supply a changed word in a quotation?",
    "parallel-gaps/README.md": "Test unknown-length gaps and check two short readings in manuscript images.",
    "dotted-verse/README.md": "Three devices in the address to writers and tests of alternating dots and reversed letters.",
    "reordered-sets/README.md": "A single circuit in a search for complete tables of symbols.",
    "text-families/README.md": "A map of related inventory texts and a sensitivity check for the earlier rhyme study.",
    "text-families/order.md": "Find the corresponding pages in two scans of the Qayyúmu’l-Asmá’ and the inventory.",
    "text-families/endings.md": "A comparison of long and short passages copied twice around chapter 53 in two Arabic manuscripts.",
    "text-families/witnesses.md": "Compare the Gulf passage, a letter and a shared prayer in sources catalogued under both authors.",
    "paired-invocations/README.md": "At the word Will, two prayers of the Báb take up a second order before returning to Knowledge and Power. Check the manuscripts and independent controls.",
    "paired-invocations/witnesses.md": "Locate the different words for measure and power in the Princeton, INBA and Collection 3 copies of the Báb’s prayers.",
    "letter-streams/six.md": "Compare the six headings of the Báb’s prayers with nineteen paired initials inside the third prayer and check the Princeton copy.",
    "letter-streams/README.md": "Search the Arabic and Persian originals for letters that spell whole words elsewhere, including words dispersed through the same work.",
    "letter-streams/visits.md": "Compare three alphabetic visitations, their shared Arabic epithets and the different transitions in two copies of Bahá’u’lláh’s visitation for the Báb.",
    "letter-streams/bab-witnesses.md": "Locate the rhyming words of two of the Báb’s visitations and check their order in the handwritten texts.",
    "bab-structure/README.md": "Compare the Báb’s nineteen blessings with successive openings and inspect three manuscript forecasts.",
    "panj-forms/README.md": "Test predictions about missing words and repeating formulas against the printed Book of Five Modes.",
    "parallel-composition/README.md": "Do the endings of addresses predict later words in Bahá’u’lláh’s Arabic and Persian writings?",
    "continuation/README.md": "Read the project’s criteria for independent confirmation, original-language evidence and interpretation.",
    "nineteen/friday.md": "Compare the two Arabic Friday prayers of the Báb. An attribute and a named letter exchange positions in the day and eve petitions.",
    "nineteen/README.md": "Nineteen paired assurances of the Báb lead to two counts in the Long Healing Prayer. Compare the Arabic editions, manuscript readings and illustrated counts.",
    "nineteen/lights.md": "Recover the abjad alphabet in the Báb’s prayers of light and check five predictions against the Prayer of Affirmation.",
    "nineteen/other.md": "Can nineteen prayers be identified after their letter markers are removed? See the results and checks on other works.",
    "choice/README.md": "Does Eastern abjad help put missing words back? A model compares 14,226 Arabic and Persian word pairs with 199 shuffled alphabets.",
    "prayer-witness/dotless.md": "Check a previously described dotless prayer of the Báb against its manuscript and over three million other windows.",
    "three-sources/README.md": "Can a name, three initials and a location in a separate text identify Arabic or Persian words? Follow one fragment through 4,402 comparisons and two artificial trials.",
    "name-fragments/README.md": "Can a name identify a fragment through its value and letters? Check 73 names from the Báb’s Book of Names and two blinded Arabic and Persian trials.",
    "word-steps/README.md": "Does a word’s numerical value predict where to read next? Test six rules on the Writings of Bahá’u’lláh and the Báb, then check the apparent success in shorter works.",
    "word-steps/sources.md": "Compare the Báb’s numerical instructions with the fourteen disconnected letters, a traditional Arabic phrase and their abjad sum of 693.",
    "fragments/README.md": "A blinded test of reading words in order, with gaps. Compare 115 concealed continuations with the unaltered Arabic and Persian texts.",
    "imagery/README.md": "Test whether preceding images supply Arabic words and whether the theological subject improves their order across two held-out samples.",
    "imagery/selected.md": "Compare twelve masked image and order forecasts with the original passages attributed to the Báb and Bahá’u’lláh.",
    "semantics/README.md": "Two rounds of Arabic forecasts test whether knowing the subject helps predict how the Báb and Bahá’u’lláh interpreted letters.",
    "semantics/forecasts.md": "Inspect 126 original-language forecasts beside the answers and their source locations.",
    "order/guidance.md": "Read the Báb’s commentary on the Hidden Treasure alongside Bahá’u’lláh’s use of the same saying, His reading of a Persian word and His advice to readers.",
    "order/README.md": "Follow four named letters in an Arabic tablet and check the resulting name against the manuscript and Shoghi Effendi’s account.",
    "order/anagram.md": "Compare a fifteen-letter answer in the Báb’s reply with all 103 questions and answers in the Kitáb-i-Aqdas.",
    "order/stages.md": "See which of two orders predicts the missing terms of a traditional seven-stage sequence.",
    "constraints/README.md": "See how abjad and the words beside a written numeral recover names in masked Arabic and Persian passages.",
    "constraints/letters.md": "Test the Báb’s examples of stone and pen against the initials in the Long Healing Prayer.",
    "constraints/commentary.md": "Read Bahá’u’lláh’s explanation of eleven lines, nineteen figures and the final name in the Báb’s table.",
    "fourteen/README.md": "Read the Báb’s fourteen stages of alif through the numbers, the dots and the structure of a prayer.",
    "fourteen/table.md": "Check the Báb’s nineteen temples against the scanned grid and compare 209 numerals, names and products.",
    "fourteen/transfer.md": "Test whether the Báb’s numbers and a shared ending can identify a missing word in Bahá’u’lláh’s Long Healing Prayer.",
    "groups-of-ten/README.md": "Compare the Báb’s groups of ten with Bahá’u’lláh’s four decimal letters and test a literal reading in Arabic and Persian.",
    "partial-inventory/README.md": "Find the Báb’s instructions about letters and follow Arabic and Persian passages in the Partial Inventory browser.",
    "partial-inventory/comparisons.md": "Compare three-word sequences and prayer invocations across the original texts, including a quotation of the Báb in the Kitáb-i-Badíʿ.",
    "Findings.md": "Results from independent research on letter patterns, numerical values, and manuscripts in the Writings of the Báb and Bahá’u’lláh.",
    "methods.md": "See which methods the Word of God project has tested, how each result was assessed, and what evidence a fresh test would need.",
    "Reproduce.md": "Find original Arabic and Persian source editions, scripts, and comparison rules for reproducing the Word of God experiments.",
    "elixir.md": "Read what the Bahá’í texts say about the elixir, copper and gold, and the coming of age of humanity.",
    "plaintext/haykal-result.md": "Read the registered predictions, outcomes, and Arabic prose comparisons for the Qayyúm key test on the Súriy-i-Haykal.",
    "abjad-transfer/eligibility.md": "The Kitāb al-Rūḥ abjad transfer test remains unscored. Read the eligibility requirements and the source evidence reviewed on December 6, 2026.",
}

# Review each addition. No directory-wide copy from working files, and no original
# editions, facsimiles, photograph crops, notebooks, dependency trees or dotfiles.
MANIFEST = """
two-names/README.md two-names/protocol.md two-names/reserve.md
two-names/predict_pairs.py two-names/score.py two-names/reserve.py two-names/read_reserve.py
two-names/names.csv two-names/exposed.txt two-names/predictions.json two-names/outcome.json
two-names/reserve-forecasts.json two-names/reserve-results.json
products/README.md products/all.md products/ant.json
products/ant.md products/ant.py products/between.md
products/chain.json products/chain.md products/chain.py
products/distance.json products/distance.py products/earlier.md
products/five.md products/gates.md products/jawad.md
products/leaves.md products/mirrors.md products/order.json
products/order.md products/order.py products/other.json
products/other.md products/other.py products/plan.md
products/products.json products/products.py products/readings.md
products/realms.json products/realms.md products/realms.py
products/results.md products/ring.md products/rings.json
products/rings.py products/route.md products/sacrifice.md
products/tree.json products/tree.md products/tree.py
products/witnesses.csv
weekday/README.md weekday/bridge.md weekday/chiasm.json
weekday/chiasm.md weekday/chiasm.py weekday/days.md
weekday/domains.json weekday/domains.md weekday/domains.py
weekday/echo.md weekday/first.md weekday/letters-results.md
weekday/letters.md weekday/matching.json weekday/matching.py
weekday/name.md weekday/pairs.json weekday/pairs.md
weekday/pairs.py weekday/protocol.md weekday/reply.json
weekday/reply.py weekday/results.md weekday/rotations.md
weekday/second.md weekday/stations.json weekday/stations.md
weekday/stations.py weekday/twenty-four.md weekday/useroles.json
weekday/useroles.md weekday/useroles.py weekday/voices.md
weekday/witnesses.csv
bell/README.md bell/audit.py bell/child.md
bell/compare.json bell/compare.py bell/corners.md
bell/counts.md bell/joins.md bell/missing.md
bell/names.md bell/orders.json bell/orders.py
bell/phrases.json bell/phrases.py bell/prayers.md
bell/results.md bell/screen.json bell/turn.md
bell/variants.md bell/week.md bell/witnesses.csv
index-table/bands.md
index-table/README.md index-table/before.md index-table/circle.md
index-table/compare.json index-table/compare.py index-table/directions.md
index-table/ends.md index-table/fath.md index-table/fragments.md
index-table/harvard.md index-table/leaves.md index-table/neighbours.md
index-table/readings.md index-table/results.md index-table/rings.md
index-table/screen.json index-table/screen.py index-table/second.md
index-table/two-ends.md index-table/witnesses.csv
copy-orders/README.md copy-orders/alignment.md copy-orders/catalogue.md
copy-orders/context_check.py copy-orders/contexts.json copy-orders/contexts.md
copy-orders/delivery.md copy-orders/friends.md copy-orders/index-plan.md
copy-orders/length-plan.md copy-orders/lengths.json copy-orders/lengths.py
copy-orders/orders.json copy-orders/orders.py copy-orders/plan.md
copy-orders/road.md copy-orders/roots-plan.md copy-orders/roots.json
copy-orders/roots.md copy-orders/roots.py copy-orders/rubrics.md
copy-orders/travellers.md copy-orders/witnesses.csv
attestations/README.md attestations/bayan.md attestations/controls.md
attestations/excerpts.json attestations/excerpts.py attestations/family.md
attestations/frames.md attestations/joint.md attestations/names.json
attestations/names.py attestations/neighbor.md attestations/overlap.json
attestations/overlap.py attestations/parallels.json attestations/plan.md
attestations/probes.json attestations/quotations.py attestations/readings.md
attestations/recipient.md attestations/witnesses.csv
parallel-tablets/README.md parallel-tablets/addresses.json parallel-tablets/addresses.py
parallel-tablets/checked.json parallel-tablets/clauses.json parallel-tablets/clauses.py
parallel-tablets/controls.md parallel-tablets/edition-plan.md parallel-tablets/persian-plan.md
parallel-tablets/persian.md parallel-tablets/persian.py parallel-tablets/plan.md
parallel-tablets/royal-plan.md parallel-tablets/sealed.json parallel-tablets/skip-plan.md
parallel-tablets/skips.json parallel-tablets/skips.md parallel-tablets/skips.py
parallel-tablets/witnesses.csv
verse-spans/README.md verse-spans/alternation.md verse-spans/alternations.json
verse-spans/audit.py verse-spans/check.py verse-spans/controls.md
verse-spans/copies.md verse-spans/double.md verse-spans/double.py
verse-spans/forecast.py verse-spans/forecasts.json verse-spans/interleave.py
verse-spans/locate.py verse-spans/map.csv verse-spans/mapdev.py
verse-spans/overlap.json verse-spans/overlap.py verse-spans/pairs.json
verse-spans/rarity.json verse-spans/rarity.md verse-spans/rarity.py
verse-spans/restore.py verse-spans/results.md verse-spans/rules.md
verse-spans/scores.json verse-spans/sensitivity.json verse-spans/split.md
verse-spans/traces.json verse-spans/witness-plan.md verse-spans/witnesses.csv
verse-spans/witnesses.md
friday-counts/README.md friday-counts/align.json friday-counts/align.py
friday-counts/arafa.md friday-counts/arithmetic.md friday-counts/before.md
friday-counts/counts.py friday-counts/eleven.md friday-counts/fourteen.md
friday-counts/list.md friday-counts/positions.md friday-counts/replicate.py
friday-counts/reproduce.md friday-counts/sermons.md friday-counts/transfer.json
friday-counts/transfer.md friday-counts/transfer.py friday-counts/values.json
friday-counts/variants.md friday-counts/witnesses.csv
one-and-he/README.md one-and-he/adila.md one-and-he/balance.md
one-and-he/before.md one-and-he/between.json one-and-he/between.py
one-and-he/blank.md one-and-he/candidates.md one-and-he/eleventh.md
one-and-he/gates.json one-and-he/gates.py one-and-he/images.csv
one-and-he/names.md one-and-he/orders.json one-and-he/orders.py
one-and-he/other-orders.md one-and-he/prayers.json one-and-he/prayers.md
one-and-he/prayers.py one-and-he/readings.md one-and-he/recitations.md
one-and-he/reproduce.md one-and-he/second-promise.md one-and-he/second-unit.md
one-and-he/shapes.json one-and-he/shapes.md one-and-he/shapes.py
one-and-he/stages.md
last-gate/README.md last-gate/extracts.md last-gate/fifteen.md
last-gate/joins.json last-gate/joins.md last-gate/joins.py
last-gate/key.json last-gate/key.md last-gate/key.py
last-gate/locations.md last-gate/matrix.json last-gate/matrix.md
last-gate/matrix.py last-gate/nine.md last-gate/numbered.md
last-gate/selection.md last-gate/six.md last-gate/sources.json
last-gate/sources.py last-gate/transfer.json last-gate/transfer.md
last-gate/transfer.py last-gate/witness.md last-gate/witnesses.csv
letter-points/README.md letter-points/inventory.json letter-points/inventory_check.py
letter-points/plan.md letter-points/pointing.py letter-points/pointings.json
letter-points/witness-plan.md letter-points/witnesses.md two-counts/README.md
two-counts/article.json two-counts/article.md two-counts/digits.py
two-counts/expressions.json two-counts/expressions.py two-counts/forecast.md
two-counts/four.md two-counts/nine.md two-counts/pairs.json
two-counts/pairs.md two-counts/pairs.py two-counts/plan.md
two-counts/promise.json two-counts/promise.md two-counts/promise.py
two-counts/readings.md
third-letter/README.md third-letter/anchor.py third-letter/between.json
third-letter/check.py third-letter/comparisons.json third-letter/layers.md
third-letter/letters.json third-letter/letters.md third-letter/migration.md
third-letter/plan.md third-letter/prefixes.json third-letter/sources.md
word-chains/README.md word-chains/answers.json word-chains/compare.py
word-chains/continuations.md word-chains/development.json word-chains/forecasts.json
word-chains/local.py word-chains/paths.py word-chains/plan.md
word-chains/predict.py word-chains/remaining.json
second-alphabet/README.md second-alphabet/check.py second-alphabet/forecast.json
second-alphabet/forecast.py second-alphabet/further.md second-alphabet/plan.md
second-alphabet/readings.json shadow-words/README.md shadow-words/checks.json
shadow-words/plan.md shadow-words/shadow.py unfinished-verses/README.md
unfinished-verses/broad.json unfinished-verses/broad.py unfinished-verses/check.py
unfinished-verses/copies.md unfinished-verses/development.json unfinished-verses/forecast.json
unfinished-verses/garden-plan.md unfinished-verses/garden.json unfinished-verses/garden.py
unfinished-verses/plan.md unfinished-verses/rules.md unfinished-verses/scores.json
unfinished-verses/tails.py
dotted-verse/README.md dotted-verse/plan.md dotted-verse/results.json
dotted-verse/scan.py dotted-verse/shuffle.cpp parallel-gaps/README.md
parallel-gaps/evaluation.json parallel-gaps/length.json parallel-gaps/length_control.py
parallel-gaps/plan.md parallel-gaps/proposals.json parallel-gaps/restore.py
quotation-windows/README.md quotation-windows/forecast.py quotation-windows/forecasts.json
quotation-windows/plan.md quotation-windows/rules.md quotation-windows/score.py
quotation-windows/scores.json quotation-windows/windows.py reordered-sets/README.md
reordered-sets/control-plan.md reordered-sets/controls.json reordered-sets/controls.py
reordered-sets/discovery.json reordered-sets/plan.md reordered-sets/reserve.json
reordered-sets/search.py reordered-sets/tables.cpp
text-families/README.md text-families/components.csv text-families/cross.csv
text-families/ending-plan.md text-families/endings.md text-families/families.py
text-families/folios.csv text-families/folios.py text-families/gaps.csv
text-families/links.csv text-families/order.md text-families/page-plan.md
text-families/plan.md text-families/readings.json text-families/readings.py
text-families/repair-plan.md text-families/repair.csv text-families/repair.py
text-families/results.json text-families/scan-plan.md text-families/scans.csv
text-families/scans.py text-families/shift-plan.md text-families/sources.csv
text-families/witness-plan.md text-families/witnesses.md
paired-invocations/README.md paired-invocations/check.json paired-invocations/check.py
paired-invocations/forecasts.json paired-invocations/joint-plan.md paired-invocations/joint.json
paired-invocations/joint.py paired-invocations/litany.json paired-invocations/litany.py
paired-invocations/plan.md paired-invocations/splice-plan.md paired-invocations/splice.json
paired-invocations/splice.py paired-invocations/tail-plan.md paired-invocations/witnesses.md
letter-streams/README.md letter-streams/bab-witnesses.md letter-streams/development.json letter-streams/inside-plan.md
letter-streams/inside.json letter-streams/inside.py letter-streams/plan.md letter-streams/read.py
letter-streams/repetitions.json letter-streams/reserve-plan.md letter-streams/reserve.json letter-streams/reserve.py
letter-streams/rhyme-plan.md letter-streams/rhyme.json letter-streams/rhyme.py letter-streams/six-plan.md
letter-streams/six.json letter-streams/six.md letter-streams/six.py letter-streams/visits-plan.md
letter-streams/visits.json letter-streams/visits.md letter-streams/visits.py
parallel-composition/README.md parallel-composition/exact.json parallel-composition/exact.py parallel-composition/protocol.md
parallel-composition/sources.md parallel-composition/test.csv parallel-composition/test.txt parallel-composition/test_address.py
parallel-composition/train.csv
bab-structure/README.md bab-structure/check.py bab-structure/forecast.md bab-structure/matrix-plan.md
bab-structure/results.json bab-structure/witness-plan.md
panj-forms/README.md panj-forms/check.py panj-forms/count-protocol.md panj-forms/gap-protocol.md
panj-forms/protocol.md
continuation/README.md continuation/before-plan.md continuation/before.json continuation/before.py
continuation/log.md continuation/petition-plan.md
nineteen/README.md nineteen/friday.md nineteen/friday.svg nineteen/lights.md nineteen/other.md
nineteen/reproduce.md nineteen/protocol.md nineteen/comparisons.py nineteen/prayers.py nineteen/prayers.json
nineteen/lag.py nineteen/lag.json nineteen/challenge.md nineteen/challenge.py nineteen/challenge.json
nineteen/diagnostics.py nineteen/diagnostics.json nineteen/square-plan.md nineteen/square.py nineteen/square.json
nineteen/figures.py nineteen/pairs.svg nineteen/witness.md nineteen/healing.svg nineteen/healing-plan.md
nineteen/healing.py nineteen/healing.json nineteen/healing-editions.md nineteen/healing-witness.md
nineteen/double-plan.md nineteen/double.py nineteen/double.json nineteen/colors-plan.md nineteen/colors.py
nineteen/colors.json nineteen/anchor-plan.md nineteen/anchor.py nineteen/anchor.json
nineteen/affirmation-plan.md nineteen/affirmation.py nineteen/affirmation.json
nineteen/attributes-plan.md nineteen/attributes.py nineteen/attributes.json
nineteen/mirror-plan.md nineteen/mirror.py nineteen/mirror.json nineteen/alignment.py nineteen/alignment.json
prayer-witness/README.md prayer-witness/check.py prayer-witness/dotless.md
prayer-witness/constraint.py prayer-witness/constraint.json
choice/README.md choice/protocol.md choice/check.py choice/sample.py choice/study.py choice/results.json
choice/diagnose.py choice/diagnose.json choice/sensitivity.py choice/sensitivity.json
choice/transfer.py choice/transfer.json
three-sources/README.md three-sources/protocol.md three-sources/later.md three-sources/recheck.md three-sources/reproduce.md
three-sources/keys.py three-sources/forecast.py three-sources/paired_plant.py three-sources/paired_trial.py three-sources/windows.py
three-sources/linked.py three-sources/replay.py three-sources/later.py three-sources/witness.py
three-sources/keys.json three-sources/predictions.json three-sources/answers.json three-sources/results.json
three-sources/pairs.csv three-sources/matches.json three-sources/linked.json three-sources/replay.json
three-sources/later.json three-sources/later.csv three-sources/witness.json
name-fragments/README.md name-fragments/protocol.md name-fragments/reproduce.md name-fragments/wide.md
name-fragments/model.py name-fragments/transfer.py name-fragments/generator.py name-fragments/forecast_names.py
name-fragments/calibrate.py name-fragments/wide.py name-fragments/wide_generator.py name-fragments/wide_score.py
name-fragments/subsets.py name-fragments/six.py name-fragments/source.json name-fragments/transfer.json
name-fragments/paths.csv name-fragments/predictions.json name-fragments/calibration.json
name-fragments/wide-predictions.json name-fragments/wide-results.json name-fragments/six.json name-fragments/subsets.json
word-steps/README.md word-steps/sources.md word-steps/reproduce.md word-steps/protocol.md word-steps/replication.md
word-steps/inputs.py word-steps/forecast.py word-steps/run.py word-steps/generator.py word-steps/check.py word-steps/detail.py word-steps/clues.py
word-steps/choices.json word-steps/results.json word-steps/paths.csv word-steps/follow-up.json word-steps/detail.json word-steps/clues.json
fragments/README.md fragments/protocol.md fragments/continuation.md fragments/reproduce.md
fragments/sample.py fragments/learn.py fragments/plant.py fragments/test.py fragments/ambiguity.py
fragments/local.py fragments/plant_local.py fragments/continue_test.py fragments/audit.py
fragments/forecast.json fragments/results.json fragments/ambiguity.json
fragments/local-forecast.json fragments/continuations.json fragments/audit.json
imagery/README.md imagery/selected.md imagery/protocol.md imagery/reproduce.md imagery/second.md
imagery/fit.py imagery/sources.py imagery/score.py imagery/epithets.py imagery/audit.py imagery/export.py
imagery/prior.txt imagery/cues.json imagery/coordinates.json imagery/frozen.json imagery/outcomes.json
imagery/second.json imagery/second-results.json imagery/audit.json imagery/comparisons.csv
semantics/README.md semantics/protocol.md semantics/cues.json semantics/letters.txt semantics/theme.txt
semantics/paired.json semantics/forecasts.md semantics/reproduce.md semantics/results.json semantics/score.py
semantics/retry.md semantics/retry-cues.json semantics/retry-letters.txt semantics/retry-theme.txt
semantics/targets.json semantics/usage.py semantics/usage.json
order/README.md order/adjacent.json order/adjacent.md order/adjacent.py
order/anagram.json order/anagram.md order/anagram.py order/check.py order/guidance.md
order/letters-plan.md order/lists.json order/lists.py order/mahdi-plan.md
order/mahdi.json order/mahdi.py order/protocol.md order/reproduce.md
order/seventh.json order/seventh.md order/seventh.py order/stages.md
order/temple-plan.md order/temple.json order/temple.py
constraints/README.md constraints/alternatives.json constraints/alternatives.md
constraints/alternatives.py constraints/check.py constraints/clean.json
constraints/commentary.md constraints/context.py constraints/follow-up.md
constraints/gloss.py constraints/illness-plan.md constraints/illness.json
constraints/illness.py constraints/initials-plan.md constraints/initials.json
constraints/initials.py constraints/letters.md constraints/partials.json
constraints/partials.md constraints/partials.py constraints/prediction.sha256
constraints/predictions.json constraints/protocol.md constraints/raw.json
constraints/return.json constraints/return.md constraints/return_test.py
constraints/score.json constraints/transfer-plan.md constraints/transfer.json
constraints/transfer.py
fourteen/README.md fourteen/address-results.json fourteen/addresses.py fourteen/counts.json
fourteen/counts.py fourteen/diagram.py fourteen/initial.json fourteen/initial.py
fourteen/lists-plan.md fourteen/lists.json fourteen/lists.py fourteen/nearby.json
fourteen/nearby.md fourteen/nearby.py fourteen/other-prayers.md fourteen/other.json
fourteen/other.py fourteen/prayer-check.md fourteen/protocol.md fourteen/rhyme-plan.md
fourteen/rhyme.json fourteen/rhyme.py fourteen/stages.svg fourteen/table.json
fourteen/table.md fourteen/table.py fourteen/transfer.md
groups-of-ten/README.md groups-of-ten/protocol.md groups-of-ten/follow-up.md groups-of-ten/test.py
groups-of-ten/follow.py groups-of-ten/decades.py groups-of-ten/results.json groups-of-ten/follow-results.json groups-of-ten/decades.json
partial-inventory/README.md partial-inventory/comparisons.md partial-inventory/inventory.py
partial-inventory/compare.py partial-inventory/snapshot.json partial-inventory/results.json partial-inventory/coverage.csv
methods.md method-families.json manuscript-screening.md
abjad-transfer/eligibility.md abjad-transfer/results/gate.json
hidden-words-order/README.md hidden-words-order/protocol.md hidden-words-order/score.py hidden-words-order/results.json
hidden-words-order/sensitivity.md hidden-words-order/sensitivity.py hidden-words-order/sensitivity.json
aqdas-question-links/README.md aqdas-question-links/protocol.md aqdas-question-links/retrieve.py aqdas-question-links/results.json
bayan-gate-retrieval/README.md bayan-gate-retrieval/protocol.md bayan-gate-retrieval/score.py bayan-gate-retrieval/results.json
fire-tablet/README.md fire-tablet/trace.py fire-tablet/results.json
abjad-weights/README.md abjad-weights/protocol.md abjad-weights/name-protocol.md abjad-weights/letter-table.md
abjad-weights/questions.py abjad-weights/model_core.py abjad-weights/controls.py abjad-weights/experiment.py
abjad-weights/table_check.py abjad-weights/name_check.py abjad-weights/table.json abjad-weights/results.json abjad-weights/name-results.json
README.md Findings.md Reproduce.md persian-bayan-vi-7.md proposed-original-reading.md measurements.json
decipherment.md elixir.md frontiers.md handoff-review.md header_review.py headers-review.md pitfalls.md quotation-review.md ring-passage.md tested-hypotheses-registry.json
plaintext/README.md plaintext/protocol.md plaintext/test_endings.py plaintext/results.json
plaintext/haykal-protocol.md plaintext/haykal_check.py plaintext/haykal_results.json plaintext/haykal-result.md
aqdas/followup.md aqdas/original.py aqdas/paragraph_totals.csv aqdas/protocol.md aqdas/results.json aqdas/transfer.py aqdas/transfer_results.json
audit/aqdas_control.py audit/audit.md
bab/README.md bab/passages.csv bab/test_bab.py
geometry/circle-and-grid.png geometry/circle/README.md geometry/circle/measure_circle.py geometry/circle/measure_grid.py geometry/circle/sectors.csv
geometry/english_trace.json geometry/english_trace.py geometry/grids.json geometry/grids.py geometry/illustrate.py geometry/manuscript/README.md
geometry/manuscript/chamber_marks.csv geometry/manuscript/chambers.svg geometry/manuscript/check_star.py geometry/protocol.md
invocations/openings.csv invocations/recount.py invocations/results.json
names-order/README.md names-order/check.py names-order/collation.csv names-order/independent-predictions.csv
names-order/independent-readings.csv names-order/openings.csv names-order/results.json
names-transfer/README.md names-transfer/protocol.md names-transfer/transfer.py names-transfer/results.json
calendar-poem/README.md calendar-poem/protocol.md calendar-poem/check.py calendar-poem/results.json
bab-sequences/README.md bab-sequences/protocol.md bab-sequences/sequences.py bab-sequences/sequence-results.json
paraphrase-controls/README.md paraphrase-controls/local.py paraphrase-controls/results.json
changed-words/README.md changed-words/protocol.md changed-words/pointers.py changed-words/results.json
sequence-echo/README.md sequence-echo/analyze.py sequence-echo/invocations.json sequence-echo/results.json
sequence-echo/official.py sequence-echo/official-results.json
sequence-echo/other_tablets.py sequence-echo/transfer-protocol.md sequence-echo/transfer-results.json
value-pointers/README.md value-pointers/protocol.md value-pointers/check.py value-pointers/predictions.json value-pointers/score.json value-pointers/context.json
opening-pointers/README.md opening-pointers/protocol.md opening-pointers/score.py opening-pointers/results.json
bayan-reply/README.md bayan-reply/protocol.md bayan-reply/scan.py bayan-reply/results.json bayan-reply/names.py bayan-reply/names.json
bayan-boundaries/README.md bayan-boundaries/score.py bayan-boundaries/passages.json bayan-boundaries/results.json
book-pointers/README.md book-pointers/protocol.md book-pointers/score.py book-pointers/results.json
word-bags/README.md word-bags/protocol.md word-bags/make_challenge.py word-bags/challenges.json
word-bags/predict.py word-bags/predictions.json word-bags/check_answers.py word-bags/answers.json word-bags/results.json word-bags/dispersed.py word-bags/dispersed.json
five-attributes/README.md five-attributes/score.py five-attributes/results.json
attribute-pointers/README.md attribute-pointers/protocol.md attribute-pointers/score.py attribute-pointers/results.json attribute-pointers/inba61-page72.txt
healing-key/README.md healing-key/prediction.md healing-key/score.py healing-key/results.json
ya-source/README.md ya-source/search.py ya-source/coverage.csv ya-source/near_spellings.py ya-source/near-spelling-readings.csv
paired/README.md paired/hidden_words.py paired/metrics.csv paired/results.json
hidden-word-clues.md languages.md
bab-clue/README.md bab-clue/protocol.md bab-clue/temple.py bab-clue/results.json
bilingual/README.md bilingual/protocol.md bilingual/shared_addresses.py bilingual/results.json bilingual/coordinates.csv
mirrors/README.md mirrors/protocol.md mirrors/check.py mirrors/results.json
switches/README.md switches/protocol.md switches/compare.py switches/results.json
blind/README.md blind/protocol.md blind/predict.py blind/predictions.json blind/reader-guesses.md
blind/reserve.py blind/holdout.json blind/adjudication.json
changed-word-reading/README.md changed-word-reading/protocol.md changed-word-reading/readers.md
changed-word-reading/text.py changed-word-reading/align.py changed-word-reading/extract.py changed-word-reading/score.py
changed-word-reading/tables.py changed-word-reading/transfer.py changed-word-reading/quotes.py
changed-word-reading/frozen.sha256 changed-word-reading/reader-lists.txt changed-word-reading/reader-key.json
changed-word-reading/concordance.csv changed-word-reading/changed-words.csv changed-word-reading/summary.json
changed-word-reading/held-out-score.json changed-word-reading/transfer.json
changed-word-reading/quotations.csv changed-word-reading/quotations.json
changed-word-reading/collate.py changed-word-reading/quotation-variants.csv changed-word-reading/quotation-variants.json
changed-word-reading/second_text.py changed-word-reading/second-text.json changed-word-reading/second-text-letters.csv
changed-word-reading/second-text-runs.csv changed-word-reading/second-text-changed-words.csv changed-word-reading/second-text-quotations.csv
changed-word-reading/opening_letters.py changed-word-reading/opening-letters.json
changed-word-reading/manuscript-check/wording-instructions-1.md changed-word-reading/manuscript-check/wording-instructions-2.md
changed-word-reading/manuscript-check/letters-instructions.md changed-word-reading/manuscript-check/rescan-instructions.md
changed-word-reading/manuscript-check/check.py changed-word-reading/manuscript-check/key.json changed-word-reading/manuscript-check/readings.json
changed-word-reading/manuscript-check/results.csv changed-word-reading/manuscript-check/results.json
forty-two-verses/README.md forty-two-verses/protocol.md forty-two-verses/reader-instructions.md forty-two-verses/second-reader-instructions.md
forty-two-verses/qa_parse.py forty-two-verses/census.py forty-two-verses/kit.py forty-two-verses/count.py
forty-two-verses/crop_pages.sh forty-two-verses/render.swift
forty-two-verses/typed-counts.csv forty-two-verses/typed-summary.json
forty-two-verses/readings.json forty-two-verses/second-readings.json forty-two-verses/places.csv forty-two-verses/results.json
forty-two-verses/kits/ch001.txt forty-two-verses/kits/ch012.txt forty-two-verses/kits/ch029.txt forty-two-verses/kits/ch030.txt
forty-two-verses/kits/ch032.txt forty-two-verses/kits/ch067.txt forty-two-verses/kits/ch070.txt
""".split()

DATASETS = {
    "forty-two-verses/typed-counts.csv": ("Typed verse marks in each of the 111 chapters of the commentary on Joseph", "forty-two-verses/README.md"),
    "forty-two-verses/typed-summary.json": ("How many chapters carry each number of typed verse marks", "forty-two-verses/README.md"),
    "forty-two-verses/readings.json": ("First readers’ answers at every numbered place in seven chapters", "forty-two-verses/README.md"),
    "forty-two-verses/second-readings.json": ("Second readers’ answers at the disputed and control places", "forty-two-verses/README.md"),
    "forty-two-verses/places.csv": ("Every numbered place with the typed mark, both readings and the settled mark", "forty-two-verses/README.md"),
    "forty-two-verses/results.json": ("Verse-mark counts for the calibration chapter and six sampled chapters", "forty-two-verses/README.md"),
    "changed-word-reading/quotation-variants.csv": ("Word-by-word differences between the commentary and the passages that quote it", "changed-word-reading/README.md"),
    "changed-word-reading/quotation-variants.json": ("Totals for the 30 quoting passages", "changed-word-reading/README.md"),
    "changed-word-reading/second-text.json": ("Totals for INBA 3 against a second text, in all 111 chapters", "changed-word-reading/README.md"),
    "changed-word-reading/second-text-letters.csv": ("Detached letters of each chapter in two texts", "changed-word-reading/README.md"),
    "changed-word-reading/second-text-runs.csv": ("Qur’ánic runs of INBA 3 that the second text words differently", "changed-word-reading/README.md"),
    "changed-word-reading/second-text-changed-words.csv": ("The 171 changed words of INBA 3 looked up in the second text", "changed-word-reading/README.md"),
    "changed-word-reading/second-text-quotations.csv": ("Sixteen differences between quotations and INBA 3 looked up in the second text", "changed-word-reading/README.md"),
    "changed-word-reading/opening-letters.json": ("Openings that sum to multiples of 171 in three sets of letters", "changed-word-reading/README.md"),
    "changed-word-reading/manuscript-check/key.json": ("Which text each labelled wording came from", "changed-word-reading/README.md"),
    "changed-word-reading/manuscript-check/readings.json": ("The readers’ answers for disputed wordings and letters", "changed-word-reading/README.md"),
    "changed-word-reading/manuscript-check/results.csv": ("Both readings and the verdict at each disputed place", "changed-word-reading/README.md"),
    "changed-word-reading/manuscript-check/results.json": ("Totals of the photograph check", "changed-word-reading/README.md"),
    "changed-word-reading/concordance.csv": ("All 1,873 runs of four or more Qur’ánic words in the commentary on Joseph", "changed-word-reading/README.md"),
    "changed-word-reading/changed-words.csv": ("All 171 Qur’ánic runs with one changed word, and why each was kept or set aside", "changed-word-reading/protocol.md"),
    "changed-word-reading/summary.json": ("Alignment totals and the leading sura of each chapter", "changed-word-reading/README.md"),
    "changed-word-reading/held-out-score.json": ("Adjacency scores and shuffles for the held-out word sequences", "changed-word-reading/protocol.md"),
    "changed-word-reading/reader-key.json": ("Which unlabelled list held the true order", "changed-word-reading/readers.md"),
    "changed-word-reading/transfer.json": ("55 changed phrases and their Qur’ánic originals searched in three authors’ texts", "changed-word-reading/protocol.md"),
    "changed-word-reading/quotations.csv": ("Runs of seven or more words shared by the commentary and Bahá’u’lláh or ‘Abdu’l-Bahá", "changed-word-reading/README.md"),
    "changed-word-reading/quotations.json": ("Every shared run in three authors’ texts, with totals", "changed-word-reading/README.md"),
    "two-names/names.csv": ("The 361 entries of BB00016 in five grammatical positions", "two-names/README.md"),
    "two-names/predictions.json": ("Word order forecasts from numerical differences, order and masked values", "two-names/protocol.md"),
    "two-names/outcome.json": ("Word order scores and reverse-order controls", "two-names/README.md"),
    "two-names/reserve-forecasts.json": ("Frozen predictions from preceding phrases", "two-names/reserve.md"),
    "two-names/reserve-results.json": ("Observed continuations in the reserved passages", "two-names/README.md"),
    "products/products.json": ("Maximal local word products and spans", "products/earlier.md"),
    "products/ant.json": ("Five sequences in VIII.17 and realm searches", "products/earlier.md"),
    "products/tree.json": ("Tree, realm and source controls", "products/earlier.md"),
    "products/chain.json": ("Passage sequences shared among three texts", "products/route.md"),
    "products/order.json": ("Complete pair order, omissions and wording tests", "products/route.md"),
    "products/rings.json": ("Two ring passages, endings and competing records", "products/README.md"),
    "products/other.json": ("Earlier tablet, source order, gate counts and paragraph boundaries", "products/five.md"),
    "products/distance.json": ("Independent distances and ordered citation pairs", "products/README.md"),
    "products/realms.json": ("Spelled repetitions and the five invocations", "products/five.md"),
    "products/witnesses.csv": ("Page locators and digests for the comparison", "products/readings.md"),
    "weekday/matching.json": ("Two seven-day assignments, openings and search contexts", "weekday/days.md"),
    "weekday/domains.json": ("Domains, all action mappings and weekly rotations", "weekday/letters-results.md"),
    "weekday/pairs.json": ("Ordered pairs, incipits, prayer lists and aligned passages", "weekday/README.md"),
    "weekday/stations.json": ("Two bridge tests and alternative station formulas", "weekday/voices.md"),
    "weekday/useroles.json": ("Declarations in two or three grammatical persons", "weekday/voices.md"),
    "weekday/chiasm.json": ("Possessive endings in paired testimony clauses", "weekday/voices.md"),
    "weekday/reply.json": ("Preposition reversals, speech pairs and the second triplet", "weekday/voices.md"),
    "weekday/witnesses.csv": ("Manuscripts, printed editions and source checksums", "weekday/results.md"),
    "bell/screen.json": ("Opening phrases, responses, proximity tests and endpoints", "bell/results.md"),
    "bell/orders.json": ("Five series, weekday pairs and ordering tests", "bell/counts.md"),
    "bell/compare.json": ("Comparison with the other edition after placing the four gaps", "bell/counts.md"),
    "bell/phrases.json": ("Time expressions, the eleven tablets and the unpaired statement", "bell/names.md"),
    "bell/witnesses.csv": ("Facsimiles, source locations and checksums for the circular copies and lists", "bell/results.md"),
    "index-table/screen.json": ("Direction markers, neighbours and parallels to the index", "index-table/results.md"),
    "index-table/compare.json": ("Title crosswalk, phrase locations and circle alignment", "index-table/results.md"),
    "index-table/witnesses.csv": ("Manuscript images and printed sources for the index study", "index-table/README.md"),
    "copy-orders/orders.json": ("Five addresses and the copying vocabulary", "copy-orders/README.md"),
    "copy-orders/lengths.json": ("Estimated locations in F.18", "copy-orders/rubrics.md"),
    "copy-orders/roots.json": ("The names, root matches and controls", "copy-orders/roots.md"),
    "copy-orders/contexts.json": ("Locations of all ten verse probes", "copy-orders/roots.md"),
    "copy-orders/witnesses.csv": ("Images and editions for the numerical addresses", "copy-orders/road.md"),
    "attestations/excerpts.json": ("Further letters and the Persian greeting", "attestations/controls.md"),
    "attestations/parallels.json": ("All 111 long parallels across collections", "attestations/controls.md"),
    "attestations/probes.json": ("Variant phrases and questions about assistance", "attestations/controls.md"),
    "attestations/names.json": ("Family references and the Qazvín dispute", "attestations/family.md"),
    "attestations/overlap.json": ("The commentary boundary and variant readings", "attestations/bayan.md"),
    "attestations/witnesses.csv": ("Sources for manuscript and historical checks", "attestations/README.md"),
    "parallel-tablets/addresses.json": ("Matches between the addresses and other passages", "parallel-tablets/controls.md"),
    "parallel-tablets/sealed.json": ("Boundaries and hashes of the Persian forecasts", "parallel-tablets/persian.md"),
    "parallel-tablets/checked.json": ("Results for all seventeen intervals", "parallel-tablets/persian.md"),
    "parallel-tablets/clauses.json": ("Occurrences of variant phrases and shared passages", "parallel-tablets/controls.md"),
    "parallel-tablets/witnesses.csv": ("Manuscript and print sources with checksums", "parallel-tablets/README.md"),
    "parallel-tablets/skips.json": ("Ten possible cuts and placement controls", "parallel-tablets/skips.md"),
    "verse-spans/forecasts.json": ("Predictions and three alternatives for each masked pair", "verse-spans/results.md"),
    "verse-spans/scores.json": ("Observed pairs, group scores and sign tests", "verse-spans/results.md"),
    "verse-spans/map.csv": ("Chapter map with verse numbers, words and paragraphs", "verse-spans/results.md"),
    "verse-spans/traces.json": ("Fragment widths and every tested chapter transition", "verse-spans/results.md"),
    "verse-spans/pairs.json": ("Continuations and pairwise coverage", "verse-spans/results.md"),
    "verse-spans/alternations.json": ("Positions and coverage of alternating matches", "verse-spans/README.md"),
    "verse-spans/sensitivity.json": ("Continuous letters and phrase exclusions", "verse-spans/controls.md"),
    "verse-spans/rarity.json": ("Rare phrases shared across pairs of units", "verse-spans/controls.md"),
    "verse-spans/overlap.json": ("Words in common to both counterparts", "verse-spans/controls.md"),
    "verse-spans/witnesses.csv": ("Scans, image positions and fingerprints", "verse-spans/witnesses.md"),
    "friday-counts/values.json": ("Chapter sums, all declarations and competing totals", "friday-counts/arithmetic.md"),
    "friday-counts/transfer.json": ("Following words, controls and numeral searches in both authors", "friday-counts/sermons.md"),
    "friday-counts/align.json": ("Verse order, tenfold directions and quotation endings", "friday-counts/README.md"),
    "friday-counts/witnesses.csv": ("Source documents, editions and checksums", "friday-counts/reproduce.md"),
    "one-and-he/images.csv": ("Source images and document fingerprints", "one-and-he/README.md"),
    "one-and-he/between.json": ("Counts and addresses for ten pairs", "one-and-he/names.md"),
    "one-and-he/shapes.json": ("Letter forms, numeral vocabulary and endpoint spans", "one-and-he/names.md"),
    "one-and-he/prayers.json": ("Ordered endings and broader mentions of death and resurrection", "one-and-he/recitations.md"),
    "one-and-he/orders.json": ("Three orders and the positions of clusters and sources", "one-and-he/stages.md"),
    "one-and-he/gates.json": ("The contexts of eleven and the balance with reckoning", "one-and-he/stages.md"),
    "last-gate/witnesses.csv": ("Manuscript images and checksums", "last-gate/README.md"),
    "last-gate/key.json": ("The 361 verses and all 176 heading comparisons", "last-gate/README.md"),
    "last-gate/sources.json": ("Positions of nineteen pairs and the sources of nine paragraphs", "last-gate/extracts.md"),
    "last-gate/joins.json": ("Distinctive matches on both sides of a join", "last-gate/extracts.md"),
    "last-gate/transfer.json": ("All 34 distant continuation trials", "last-gate/extracts.md"),
    "last-gate/matrix.json": ("The measured runs of invocations", "last-gate/extracts.md"),
    "letter-points/pointings.json": ("Possible letter readings and eleven offsets", "letter-points/README.md"),
    "letter-points/inventory.json": ("Agreement of the names in two transcriptions", "letter-points/README.md"),
    "two-counts/expressions.json": ("Four words, seven letters and numerals between forms", "two-counts/nine.md"),
    "two-counts/pairs.json": ("Pairs of four forms near apparent numerals", "two-counts/nine.md"),
    "two-counts/promise.json": ("Two orders of a promise", "two-counts/readings.md"),
    "two-counts/article.json": ("Allowing the article in the same promise", "two-counts/readings.md"),
    "third-letter/letters.json": ("Positions and digests of fifteen letters", "third-letter/sources.md"),
    "third-letter/prefixes.json": ("Proposed third quotations and alternatives", "third-letter/sources.md"),
    "third-letter/comparisons.json": ("Every forecast and broader triple", "third-letter/sources.md"),
    "third-letter/between.json": ("Phrases entirely between the quoted blocks", "third-letter/sources.md"),
    "word-chains/development.json": ("Initial chains and opposite orders", "word-chains/README.md"),
    "word-chains/forecasts.json": ("Exact proposed words and controls", "word-chains/README.md"),
    "word-chains/answers.json": ("Word answers and paired scores", "word-chains/README.md"),
    "word-chains/remaining.json": ("Descriptive results after the forecasts", "word-chains/README.md"),
    "second-alphabet/forecast.json": ("The ten forecasts and votes", "second-alphabet/README.md"),
    "second-alphabet/readings.json": ("Readings of ten words", "second-alphabet/README.md"),
    "shadow-words/checks.json": ("Substitution choices and nearby pairs", "shadow-words/README.md"),
    "unfinished-verses/broad.json": ("Alternative spelling comparisons", "unfinished-verses/README.md"),
    "unfinished-verses/development.json": ("Verse development cases", "unfinished-verses/README.md"),
    "unfinished-verses/forecast.json": ("Forecasts at the remaining breaks", "unfinished-verses/README.md"),
    "unfinished-verses/garden.json": ("Six source segments and the four images", "unfinished-verses/README.md"),
    "unfinished-verses/scores.json": ("Scores for each delayed pair", "unfinished-verses/README.md"),
    "dotted-verse/results.json": ("Recorded maxima and within-paragraph shuffles", "dotted-verse/README.md"),
    "parallel-gaps/evaluation.json": ("Artificial gaps and checks", "parallel-gaps/README.md"),
    "parallel-gaps/length.json": ("Length-matched single-boundary control", "parallel-gaps/README.md"),
    "parallel-gaps/proposals.json": ("Proposals at printed and artificial gaps", "parallel-gaps/README.md"),
    "quotation-windows/forecasts.json": ("Predictions based on Qur’ánic frames", "quotation-windows/README.md"),
    "quotation-windows/scores.json": ("Answers at Qur’ánic frames", "quotation-windows/README.md"),
    "reordered-sets/controls.json": ("Expected circuit counts", "reordered-sets/README.md"),
    "reordered-sets/discovery.json": ("First search for complete arrangements", "reordered-sets/README.md"),
    "reordered-sets/reserve.json": ("Search in reserved groups", "reordered-sets/README.md"),
    "text-families/sources.csv": ("Checksums for source files and witness images", "text-families/order.md"),
    "text-families/scans.csv": ("First comparison of two INBA 3 scans", "text-families/order.md"),
    "text-families/repair.csv": ("Review of candidate repetitions and unmatched pages", "text-families/order.md"),
    "text-families/folios.csv": ("Concordance of 232 pages with manuscript images and paragraph locations", "text-families/order.md"),
    "text-families/readings.json": ("Arabic variants and the two long addresses", "text-families/README.md"),
    "text-families/gaps.csv": ("Ten sites between shared stretches", "text-families/README.md"),
    "text-families/cross.csv": ("Shared passages of 21 words or more", "text-families/README.md"),
    "text-families/components.csv": ("Comparison groups under three thresholds", "text-families/README.md"),
    "text-families/links.csv": ("Direct links between records", "text-families/README.md"),
    "text-families/results.json": ("Group sizes and sensitivity of the address test", "text-families/README.md"),
    "paired-invocations/forecasts.json": ("Continuations recorded after the first seven attributes in 47 texts", "paired-invocations/tail-plan.md"),
    "paired-invocations/litany.json": ("Four devotional orders, all extended matches and shuffled list comparisons", "paired-invocations/README.md"),
    "paired-invocations/splice.json": ("Exact forecasts in the fourteen prayers and their comparison to calendar order", "paired-invocations/README.md"),
    "paired-invocations/joint.json": ("Full sequences of creation stages with their two following words", "paired-invocations/README.md"),
    "paired-invocations/check.json": ("Aligned passages of the Qá’im prayer and other records to check for overlap", "paired-invocations/README.md"),
    "letter-streams/six.json": ("Six headings and thirty-eight attribute initials in the Princeton manuscript", "letter-streams/six.md"),
    "letter-streams/inside.json": ("All internal matches to dispersed words and the source positions used", "letter-streams/README.md"),
    "letter-streams/development.json": ("Letter streams matching complete words in the development inventory", "letter-streams/README.md"),
    "letter-streams/repetitions.json": ("Matches after collapsing repeated letters in the development records", "letter-streams/README.md"),
    "letter-streams/reserve.json": ("Search coverage of the reserved records in three readings", "letter-streams/README.md"),
    "letter-streams/rhyme.json": ("Ordered rhyme clusters found without a shared phrase", "letter-streams/visits.md"),
    "letter-streams/visits.json": ("Three visitation alignments, shared pairs and rhyme vocabulary frequencies", "letter-streams/visits.md"),
    "parallel-composition/train.csv": ("Development openings, address labels and the first article-bearing words", "parallel-composition/README.md"),
    "parallel-composition/test.csv": ("All 93 reserved addresses, endings and complete-word forecasts", "parallel-composition/README.md"),
    "parallel-composition/exact.json": ("Exact conditional probabilities and whole-word comparisons", "parallel-composition/README.md"),
    "continuation/before.json": ("Four comparisons with words in preceding invocations", "parallel-composition/README.md"),
    "bab-structure/results.json": ("Blessing lists, predicted openings and sequence of named letters", "bab-structure/README.md"),
    "nineteen/mirror.json": ("Day and eve predictions of initial letters and complete Arabic words", "nineteen/friday.md"),
    "nineteen/alignment.json": ("Alignment of all petitions and comparison with 27 cyclic shifts", "nineteen/friday.md"),
    "nineteen/attributes.json": ("Predictions of named letters from attributes before relative pronouns", "nineteen/attributes-plan.md"),
    "nineteen/affirmation.json": ("Five predicted letters and fourteen comparisons of alphabet order", "nineteen/affirmation-plan.md"),
    "nineteen/anchor.json": ("Recurring word markers and the alphabet in four prayers of light", "nineteen/anchor-plan.md"),
    "nineteen/colors.json": ("Initial predictions and fixed positions in the four color prayers", "nineteen/colors-plan.md"),
    "nineteen/double.json": ("Pairs of columns giving the same letter over successive paragraphs", "nineteen/double-plan.md"),
    "nineteen/square.json": ("Locations of repeated forms of widths 5 through 40 and paired verbs", "nineteen/square-plan.md"),
    "nineteen/healing.json": ("Counts in two Arabic settings of the Long Healing Prayer", "nineteen/healing-editions.md"),
    "nineteen/lag.json": ("Rates of repetition at distances 18, 19 and 20", "nineteen/protocol.md"),
    "nineteen/prayers.json": ("Masked prayer bodies and letter labels", "nineteen/protocol.md"),
    "nineteen/challenge.json": ("Shuffled letter values and transfer to the Kitáb al-Váḥid", "nineteen/challenge.md"),
    "nineteen/diagnostics.json": ("Repeated prayer labels and two alphabet readings in the Red prayer", "nineteen/other.md"),
    "prayer-witness/constraint.json": ("The dotless prayer and all other 320-token windows", "prayer-witness/dotless.md"),
    "choice/results.json": ("Paired word assignment and 199 alternative letter mappings", "choice/protocol.md"),
    "choice/diagnose.json": ("Spelling controls for paired word restoration", "choice/README.md"),
    "choice/sensitivity.json": ("Shuffling within decimal bands and removing feature groups", "choice/README.md"),
    "choice/transfer.json": ("Paired word choices in an additional author and longer contexts", "choice/README.md"),
    "three-sources/keys.json": ("Name values, ordered initials, sources and possible letter sets", "three-sources/protocol.md"),
    "three-sources/predictions.json": ("Predicted copies and position choices in the paired trial", "three-sources/protocol.md"),
    "three-sources/answers.json": ("Answers to the 37 paired trials with the seed and source coordinates", "three-sources/reproduce.md"),
    "three-sources/results.json": ("Blind recovery and paired comparisons for names and the opening formula", "three-sources/README.md"),
    "three-sources/pairs.csv": ("Every first marker and comparison window by inventory number", "three-sources/protocol.md"),
    "three-sources/matches.json": ("All three-word selections meeting the numerical and letter rules", "three-sources/README.md"),
    "three-sources/linked.json": ("Table and disconnected letters results, plus one phrase check", "three-sources/reproduce.md"),
    "three-sources/replay.json": ("Earlier insertions scored with initials from the Báb’s texts", "three-sources/recheck.md"),
    "three-sources/later.json": ("Later windows, repetitions of the fragment and comparison with consecutive text", "three-sources/later.md"),
    "three-sources/later.csv": ("Paired counts from later markers outside the original spans", "three-sources/later.md"),
    "three-sources/witness.json": ("Repeated wording around the initial clues and coordinates for the Arabic example", "three-sources/reproduce.md"),
    "name-fragments/source.json": ("Name labels and candidate letter sets in the Báb’s texts", "name-fragments/protocol.md"),
    "name-fragments/transfer.json": ("Divine names and candidate sets in the unaltered texts", "name-fragments/README.md"),
    "name-fragments/paths.csv": ("Ordered selections following the name labels", "name-fragments/reproduce.md"),
    "name-fragments/predictions.json": ("Frozen guesses under four clues in 19-word windows", "name-fragments/protocol.md"),
    "name-fragments/calibration.json": ("Answers and performance on 120 narrow windows", "name-fragments/README.md"),
    "name-fragments/wide-predictions.json": ("Frozen guesses under five clues in 95-word windows", "name-fragments/wide.md"),
    "name-fragments/wide-results.json": ("Answers and background matches on 120 wider windows", "name-fragments/README.md"),
    "name-fragments/subsets.json": ("Recovery rates for every one-, two- and three-letter clue", "name-fragments/reproduce.md"),
    "name-fragments/six.json": ("Six names in order with and without articles", "name-fragments/README.md"),
    "word-steps/choices.json": ("Frozen starting positions and rules for 148 original and 148 altered passages", "word-steps/protocol.md"),
    "word-steps/results.json": ("Abjad-directed steps and recovery with secret starting words", "word-steps/README.md"),
    "word-steps/paths.csv": ("Positions visited by 5,726 original and control readings", "word-steps/reproduce.md"),
    "word-steps/follow-up.json": ("Shorter works, remapped jumps and scrambled prose", "word-steps/replication.md"),
    "word-steps/detail.json": ("Language, high hamza and removal of repeated letters", "word-steps/reproduce.md"),
    "word-steps/clues.json": ("Letter instructions and the four-word mnemonic for fourteen letters", "word-steps/sources.md"),
    "fragments/forecast.json": ("Four frozen position sequences for Arabic and Persian fragments", "fragments/protocol.md"),
    "fragments/results.json": ("Shared rules, planted fragment recovery and block shuffles", "fragments/README.md"),
    "fragments/ambiguity.json": ("Tied readings of the opening of BB00272", "fragments/README.md"),
    "fragments/local-forecast.json": ("Frozen positions for 115 separate continuations and their controls", "fragments/continuation.md"),
    "fragments/continuations.json": ("Testing each work’s positions on a further 25 words", "fragments/README.md"),
    "fragments/audit.json": ("Training overlap and highest individual continuation scores", "fragments/reproduce.md"),
    "imagery/comparisons.csv": ("Arabic image and order predictions alongside 1,002 source readings", "imagery/README.md"),
    "imagery/cues.json": ("Images, theological subjects and grammatical forms supplied before forecasting", "imagery/protocol.md"),
    "imagery/coordinates.json": ("Positions of the selected glosses and parallel words in the inventory", "imagery/selected.md"),
    "imagery/frozen.json": ("First frozen image and order forecasts", "imagery/protocol.md"),
    "imagery/outcomes.json": ("First answer set and displacement tests", "imagery/README.md"),
    "imagery/second.json": ("Frozen forecasts for the tighter three-word frame", "imagery/second.md"),
    "imagery/second-results.json": ("Follow-up answers, frequency comparisons and displacement tests", "imagery/second.md"),
    "imagery/audit.json": ("Word pair counts and follow-up checks at paragraph endings", "imagery/reproduce.md"),
    "semantics/results.json": ("Masked Arabic forecasts and scores with and without the subject", "semantics/README.md"),
    "semantics/cues.json": ("Letter sequences and subject prompts supplied to the forecaster", "semantics/protocol.md"),
    "semantics/paired.json": ("Mixed local subjects and predictions from two additional readers", "semantics/protocol.md"),
    "semantics/retry-cues.json": ("Second-round prompts with grammatical details", "semantics/retry.md"),
    "semantics/targets.json": ("Gloss words with paragraph and token positions in the original texts", "semantics/reproduce.md"),
    "semantics/usage.json": ("Frequency forecasts for six letter positions in the Báb’s prayer", "semantics/retry.md"),
    "order/anagram.json": ("The fifteen letters, 96 maps and 103 original question pairs", "order/anagram.md"),
    "order/lists.json": ("Named letters, list sequences and permutation distributions", "order/protocol.md"),
    "order/seventh.json": ("Predicted terms and seven-stage and five-stage orderings", "order/seventh.md"),
    "order/adjacent.json": ("Local anagrams in 11,659 BH records and first-word ambiguity", "order/adjacent.md"),
    "order/temple.json": ("Attribute permutations, numerical filters and 19 ordering benchmarks", "order/letters-plan.md"),
    "order/mahdi.json": ("Four named letters and their positions in two transcriptions of BH03402", "order/README.md"),
    "constraints/raw.json": ("All original three-digit contexts before removing editorial explanations", "constraints/protocol.md"),
    "constraints/clean.json": ("Three-digit contexts with supplied explanations removed and both reference vocabularies", "constraints/follow-up.md"),
    "constraints/predictions.json": ("Masked predictions for 1,401 numerical groups with supporting passages", "constraints/follow-up.md"),
    "constraints/score.json": ("Answers and outcomes for four numerical restoration rules", "constraints/README.md"),
    "constraints/alternatives.json": ("Context alone, two-word sums and the constant answer compared", "constraints/alternatives.md"),
    "constraints/partials.json": ("Short and full letter codes, 34 spellings and 95 unexplained suffixes", "constraints/letters.md"),
    "constraints/transfer.json": ("All 1,909 unexpanded number groups and their candidate counts", "constraints/transfer-plan.md"),
    "constraints/return.json": ("Twelve address contexts in the transfer by title and code", "constraints/return.md"),
    "constraints/initials.json": ("Initials of 79 sequences of invocations and the names associated with pen", "constraints/initials-plan.md"),
    "constraints/illness.json": ("Six orders of prayer initials, closing words and possible middle names", "constraints/illness-plan.md"),
    "fourteen/counts.json": ("Fourteen stages, single omissions, names, table sums and word frequencies", "fourteen/README.md"),
    "fourteen/lists.json": ("Prayer lists and matching paragraphs across BB and BH originals", "fourteen/lists-plan.md"),
    "fourteen/table.json": ("All 209 temple entries compared with reconstructed products and name values", "fourteen/table.md"),
    "fourteen/address-results.json": ("Seven pairs from 721 BH records, orders, locations and prose comparisons", "fourteen/protocol.md"),
    "fourteen/nearby.json": ("Nearby shifts of the fourteen word positions", "fourteen/nearby.md"),
    "fourteen/rhyme.json": ("Middle words in 37 prayer lines with and without supplied values", "fourteen/rhyme-plan.md"),
    "fourteen/other.json": ("Invocation triples and predictions in other BH records", "fourteen/other-prayers.md"),
    "fourteen/initial.json": ("Qāf and Daymúm, first initials and endings in 51 triples", "fourteen/transfer.md"),
    "groups-of-ten/results.json": ("First of each ten across three openings, including letter positions, products and controls", "groups-of-ten/protocol.md"),
    "groups-of-ten/follow-results.json": ("Four-elements passage and catalogue-wide phrase locations", "groups-of-ten/follow-up.md"),
    "groups-of-ten/decades.json": ("Eastern abjad decade heads and matches for their names in the originals", "groups-of-ten/README.md"),
    "partial-inventory/snapshot.json": ("PI Browser revision and checksums of 17 original-text and metadata archives", "partial-inventory/README.md"),
    "partial-inventory/coverage.csv": ("Original file hashes, paragraph counts and PI Browser reading links by catalogue ID", "partial-inventory/comparisons.md"),
    "partial-inventory/results.json": ("Book of Names and prayer comparisons, quotation alignment and opening candidates", "partial-inventory/comparisons.md"),
    "method-families.json": ("Method families, assessment definitions and conditions for retesting", "methods.md"),
    "abjad-transfer/results/gate.json": ("Kitāb al-Rūḥ eligibility check for the unscored abjad transfer test", "abjad-transfer/eligibility.md"),
    "hidden-words-order/results.json": ("Two ways to restore all 37 pairs of middle sayings", "hidden-words-order/README.md"),
    "hidden-words-order/sensitivity.json": ("Partition offsets, frequent words and length-only ordering checks", "hidden-words-order/README.md"),
    "aqdas-question-links/results.json": ("190 paragraph ranks for each of 65 questions, before and after quotation masking", "aqdas-question-links/README.md"),
    "bayan-gate-retrieval/results.json": ("Exact-word retrieval of neighboring Arabic Bayán gates from Persian exposition", "bayan-gate-retrieval/README.md"),
    "fire-tablet/results.json": ("Four references to pondering in the longer Arabic Fire Tablet", "fire-tablet/README.md"),
    "abjad-weights/table.json": ("The 209 numerical entries in the Báb’s Tablet of Letters transcription", "abjad-weights/letter-table.md"),
    "abjad-weights/results.json": ("Two literal weight matrices tested against 103 published question–answer pairs", "abjad-weights/README.md"),
    "abjad-weights/name-results.json": ("Reconstructing the numbers attached to 209 individual names", "abjad-weights/README.md"),
    "bayan-reply/names.json": ("Jawád and Wahháb, their destinations, and words that follow them", "bayan-reply/README.md"),
    "book-pointers/results.json": ("Absolute word addresses and a known four-word abjad signature", "book-pointers/README.md"),
    "word-bags/challenges.json": ("Nineteen blinded queries with four unordered abjad values each", "word-bags/README.md"),
    "word-bags/predictions.json": ("All guesses and competing readings published before the answers were opened", "word-bags/README.md"),
    "word-bags/answers.json": ("Unsealed readings and manuscript positions for the blinded queries", "word-bags/README.md"),
    "word-bags/results.json": ("Exact recovery with and without the source pages or the first word", "word-bags/README.md"),
    "word-bags/dispersed.json": ("Number of possible readings if words can come from anywhere in the corpus", "word-bags/README.md"),
    "five-attributes/results.json": ("Order of five divine attributes in the Bayán, Healing Prayer and earlier litanies", "five-attributes/README.md"),
    "attribute-pointers/results.json": ("Transfer of the five attributes to a fresh book and search for their combined values", "attribute-pointers/README.md"),
    "value-pointers/predictions.json": ("Fixed predictions for the Báb’s name and letter prescriptions", "value-pointers/README.md"),
    "value-pointers/score.json": ("Masked checks of Mustagháth and the number of recitations", "value-pointers/README.md"),
    "value-pointers/context.json": ("Candidate names and residue controls for Mustagháth", "value-pointers/README.md"),
    "opening-pointers/results.json": ("Opening-address predictions, passage locators and shuffled comparison", "opening-pointers/README.md"),
    "bayan-reply/results.json": ("Exact phrase and opening checks in the Kitáb-i-Badíʿ and controls", "bayan-reply/README.md"),
    "bayan-boundaries/passages.json": ("Three short bounded verses and the recorded manuscript corrections", "bayan-boundaries/README.md"),
    "bayan-boundaries/results.json": ("Word alignments between the Arabic and Persian Bayáns", "bayan-boundaries/README.md"),
    "healing-key/results.json": ("The prayer’s three middle forms and the two predictions recorded in advance", "healing-key/README.md"),
    "ya-source/coverage.csv": ("Thirteen Arabic and Persian inputs searched for the Báb’s letter instructions", "ya-source/README.md"),
    "ya-source/near-spelling-readings.csv": ("Nine nearby alif and yāʾ spellings checked in context", "ya-source/README.md"),
    "sequence-echo/transfer-results.json": ("Search for the fixed three-name change in the other 874 entries", "sequence-echo/README.md"),
    "sequence-echo/official-results.json": ("The matching pair among 703 pairs in the official Long Healing Prayer", "sequence-echo/README.md"),
    "sequence-echo/results.json": ("Repeated-letter comparisons and tests of the calendar order", "sequence-echo/README.md"),
    "sequence-echo/invocations.json": ("Transcribed names and comparison rows used for the prayer study", "sequence-echo/README.md"),
    "changed-words/results.json": ("Nine changed phrase pairs checked in Bahá’u’lláh’s Additional Tablets", "changed-words/README.md"),
    "names-order/collation.csv": ("Six discrepancies checked against the Book of Names facsimile", "names-order/README.md"),
    "names-order/independent-predictions.csv": ("Three predictions for a second manuscript copy", "names-order/README.md"),
    "names-order/independent-readings.csv": ("Two confirmed readings and one inaccessible opening", "names-order/README.md"),
    "names-order/openings.csv": ("All Book of Names openings classified by mode and root", "names-order/README.md"),
    "names-order/results.json": ("How often each of six word orders appears after the opening formula", "names-order/README.md"),
    "names-transfer/results.json": ("Exact three-form search across 875 entries and the Book of Names", "names-transfer/README.md"),
    "calendar-poem/results.json": ("Month names and word overlap in nineteen couplets of Rashḥ-i-‘Amá", "calendar-poem/README.md"),
    "bab-sequences/sequence-results.json": ("Ordered Qur’ánic parallels and all 703 matching source references", "bab-sequences/README.md"),
    "paraphrase-controls/results.json": ("Order-sensitive results for shuffling three or five neighboring chapters", "paraphrase-controls/README.md"),
    "blind/predictions.json": ("All 39 predictions committed before the target explanations were opened", "blind/README.md"),
    "blind/adjudication.json": ("Passage-by-passage scoring of names, identities, abstentions and exclusions", "blind/README.md"),
    "blind/holdout.json": ("Ordered reserve passages and the sealed Ḥaydar-‘Alí prediction", "blind/README.md"),
    "bab-clue/results.json": ("Four Temple addresses and all letter positions", "bab-clue/README.md"),
    "bilingual/coordinates.csv": ("All forty word pointers from Arabic salutations into Persian sayings", "bilingual/README.md"),
    "bilingual/results.json": ("Bilingual extraction, shuffled joins and Persian prose controls", "bilingual/README.md"),
    "mirrors/results.json": ("Every word and gap in seven groups of nineteen Hidden Words", "mirrors/README.md"),
    "switches/results.json": ("Arabic clauses in two Persian Hidden Words checked against the Báb and the Qur’án", "switches/README.md"),
    "tested-hypotheses-registry.json": ("Reviewed crosswalk to the 13 contributed experiment families", "handoff-review.md"),
    "plaintext/results.json": ("All three Hidden Words letter streams, shuffle tests and Arabic prose controls", "plaintext/README.md"),
    "plaintext/haykal_results.json": ("Source sequence, both decoded Haykal outputs and paired comparison", "plaintext/haykal-result.md"),
    "measurements.json": ("Worked readings and manuscript observations", "Findings.md"),
    "aqdas/paragraph_totals.csv": ("Word counts, letter counts and abjad per Aqdas paragraph", "aqdas/protocol.md"),
    "aqdas/results.json": ("Aqdas rotation tests and alternate spellings", "aqdas/protocol.md"),
    "aqdas/transfer_results.json": ("Independent work tested with the follow-up rule", "aqdas/followup.md"),
    "bab/passages.csv": ("Aligned paragraph measurements from the Báb’s commentary on Joseph", "bab/README.md"),
    "geometry/circle/sectors.csv": ("Measured angles and predicted letter positions in the circle", "geometry/circle/README.md"),
    "geometry/manuscript/chamber_marks.csv": ("Nineteen annotated chamber positions in the Star Tablet", "geometry/manuscript/README.md"),
    "geometry/grids.json": ("All eighteen grid tests and seven Arabic word traces", "geometry/protocol.md"),
    "geometry/english_trace.json": ("Seven same-cell English traces and source anchors", "Findings.md"),
    "invocations/openings.csv": ("Four-word openings and their letter counts", "aqdas/protocol.md"),
    "invocations/results.json": ("Invocation lengths and sensitivity to counting hamza", "aqdas/protocol.md"),
    "paired/metrics.csv": ("Original and English measurements of 71 Arabic Hidden Words", "paired/README.md"),
    "paired/results.json": ("Hidden Words correlations, residue tests and forms of address", "paired/README.md"),
}

BANNED = re.compile(r"/(?:Users|private/(?:tmp|var)|mnt/data|home/[^/\s]+|var/folders)/|file://|"
                    r"gh[pousr]_[A-Za-z0-9]{20,}|sk-(?:proj-)?[A-Za-z0-9_-]{24,}|"
                    r"-----BEGIN [A-Z ]*PRIVATE KEY|C-[a-f0-9]{12,}|codex://|plugin://|sandbox:/", re.I)


def load_reviewed_files():
    found = {}
    for name in MANIFEST:
        path = SOURCE / name
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(SOURCE.resolve()):
            raise ValueError(f"Missing or unexpected file: {name}")
        data = path.read_bytes()
        if path.suffix == ".png":
            if name != "geometry/circle-and-grid.png" or not data.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError("Unexpected binary asset")
        else:
            content = data.decode("utf-8")
            if BANNED.search(content):
                raise ValueError(f"Private path, identifier or secret-like value in {name}")
            if path.suffix == ".svg" and re.search(r"<(?:image|script|foreignObject)\b|\bon\w+=|href=", content, re.I):
                raise ValueError("The schematic contains an embedded resource or executable content")
        found[name] = data
    if len(found) != len(MANIFEST):
        raise ValueError("Duplicate manifest path")
    if {name for name in found if name.endswith((".csv", ".json"))} != DATASETS.keys():
        raise ValueError("Datasets and review manifest disagree")
    return found


def write(name, data):
    path = PUBLIC / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        data = data.encode("utf-8")
    path.write_bytes(data)


def json_bytes(payload):
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def build_archive(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        for name, data in sorted(files.items()):
            member = zipfile.ZipInfo("research/" + name, (1980, 1, 1, 0, 0, 0))
            member.compress_type = zipfile.ZIP_DEFLATED
            member.external_attr = 0o100644 << 16
            archive.writestr(member, data)
    buf.seek(0)
    with zipfile.ZipFile(buf) as archive:
        if archive.testzip() or set(archive.namelist()) != {"research/" + n for n in files}:
            raise ValueError("Archive membership or integrity check failed")
        for name, data in files.items():
            if archive.read("research/" + name) != data:
                raise ValueError(f"Archive content mismatch: {name}")
    return buf.getvalue()


def html_target(source):
    return "report/index.html" if source == "Findings.md" else "research/" + source[:-3] + "/index.html"


def relative(target, source):
    link = posixpath.relpath(target, posixpath.dirname(source))
    if posixpath.basename(target) == "index.html":
        return link.removesuffix("index.html") or "./"
    return link


def build_records(files, archive):
    datasets = []
    for name, (label, method) in DATASETS.items():
        data = files[name]
        item = dict(title=label, path=name, format=name.split(".")[-1], url="../research/" + name,
                    sha256=sha256(data).hexdigest(), bytes=len(data),
                    methodology=relative(html_target(method), "records/index.json"))
        if item["format"] == "csv":
            reader = csv.DictReader(io.StringIO(data.decode("utf-8")))
            item["columns"] = reader.fieldnames
            item["row_count"] = sum(1 for row in reader)
        else:
            json.loads(data)
        datasets.append(item)
    sources = set()
    for name, data in files.items():
        if name.endswith(".md"):
            sources.update(re.findall(r"\]\((https://[^\s)]+)\)", data.decode()))
    return dict(schema_version=1, title="Numbers and shapes in the Bahá’í Writings",
                report=relative(html_target("Findings.md"), "records/index.json"), repository=REPO,
                archive={"url":"../research.zip","sha256":sha256(archive).hexdigest(),"bytes":len(archive)},
                usage="Resolve relative URLs against this index. Public locators in data tables refer to the cited editions.",
                datasets=datasets, sources=sorted(sources - {REPO}))


def render(files):
    pages = [dict(source=n, target=html_target(n), text=d.decode()) for n, d in files.items() if n.endswith(".md")]
    process = subprocess.run(["node", str(SCRIPTS/"render_research.mjs")], input=json_bytes(dict(pages=pages, files=list(files))),
                             stdout=subprocess.PIPE, check=True)
    bodies = json.loads(process.stdout)
    if len(bodies) != len(pages):
        raise ValueError("Incomplete rendered report set")
    for page, body in zip(pages, bodies):
        target = page["target"]
        title = html.escape(page["text"].splitlines()[0].removeprefix("# "))
        metadata = ""
        description = PAGE_DESCRIPTIONS.get(page["source"])
        if description:
            canonical = SITE_URL + target.removesuffix("index.html")
            title += " · Word of God"
            metadata = (f'<link rel="canonical" href="{canonical}">\n'
                        f'<meta name="description" content="{html.escape(description)}">\n')
        link = lambda item: relative(item, target)
        nav = [("index.html", "Study home"), ("report/index.html", "Full report"),
               ("records/index.json", "Data index"), ("research.zip", "Download research")]
        navigation = "".join(f'<a href="{link(dest)}">{label}</a>' for dest, label in nav)
        body = body.replace("<table>", '<div class="table-scroll" role="region" aria-label="Data table" tabindex="0"><table>')
        body = body.replace("</table>", "</table></div>")
        output = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
{metadata}<title>{title}</title><link rel="stylesheet" href="{link("report/report.css")}"></head>
<body><header><nav aria-label="Study navigation">{navigation}</nav></header><main>{body}</main>
<footer><a href="{link(html_target("Reproduce.md"))}">Reproduction instructions</a> · <a href="{REPO}">Source repository</a></footer></body></html>
'''
        write(target, output)
    return [page["target"] for page in pages]


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        valid = {"html","head","meta","title","link","body","header","nav","a","main","h1","h2",
                 "h3","h4","h5","h6","p","div","img","table","thead","tbody","tr","th","td",
                 "footer","ul","ol","li","em","strong","code","pre","br","blockquote","hr","del"}
        if tag not in valid:
            raise ValueError(f"Unexpected HTML tag {tag}")
        for key, value in attrs:
            if key.startswith("on") or key in {"srcdoc", "style"}:
                raise ValueError(f"Unsafe HTML attribute: {key}")
            if key in ("href", "src"):
                self.urls.append(value)


def verify_local(url, src):
    parsed = urlsplit(url)
    if parsed.scheme == "https" and parsed.hostname:
        return
    if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith("/"):
        raise ValueError(f"Unexpected URL {src}: {url}")
    if parsed.path.endswith(".html"):
        raise ValueError(f"Expected a canonical directory link {src}: {url}")
    target = ((PUBLIC / src).parent / unquote(parsed.path)).resolve()
    if parsed.path.endswith("/"):
        target = target / "index.html"
    # The landing page is supplied separately by the site, outside this build.
    if target == (PUBLIC / "index.html").resolve():
        return
    if not target.is_relative_to(PUBLIC.resolve()) or not target.is_file():
        raise ValueError(f"Broken local link {src}: {url}")


def main():
    files = load_reviewed_files()
    archive = build_archive(files)
    for name, data in files.items():
        write("research/" + name, data)
    write("assets/circle-and-grid.png", files["geometry/circle-and-grid.png"])
    write("report/report.css", (SCRIPTS / "report.css").read_bytes())
    write("research.zip", archive)
    records = build_records(files, archive)
    write("records/index.json", json_bytes(records))
    pages = render(files)
    expected = {*("research/" + name for name in files), *pages, "report/report.css", "records/index.json"}
    actual = {p.relative_to(PUBLIC).as_posix() for directory in ("records", "research", "report")
              for p in (PUBLIC/directory).rglob("*") if p.is_file()}
    if expected != actual:
        raise ValueError(f"Unexpected research publication files: {sorted(expected ^ actual)}")
    for page in pages:
        scanner = LocalLinks()
        scanner.feed((PUBLIC/page).read_text())
        for url in scanner.urls:
            verify_local(url, page)
    for item in records["datasets"]:
        for field in ("url", "methodology"):
            verify_local(item[field], "records/index.json")
    verify_local(records["report"], "records/index.json")
    verify_local(records["archive"]["url"], "records/index.json")
    print(f"Verified {len(pages)} HTML reports, {len(records['datasets'])} records and {len(files)} archive members.")


if __name__ == "__main__":
    main()
