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
    "number-objects/README.md": "See whose words Bahá’u’lláh works on where he gives a word’s number value with «عدد»: his own, or numbers the Báb set.",
    "number-objects/protocol.md": "The frame, the two planned tests and the decision rule, written before any number passage was drawn.",
    "number-objects/reader-instructions.md": "The instructions given to the eight blind readers of the 168 number passages.",
    "names-photographs/README.md": "See whether the three derived names of the Book of Names stand in the photographs of INBA 29 where the typed text has them, and where it breaks the order.",
    "names-photographs/protocol.md": "The sample, the readers and the scoring, written before any photograph of INBA 29 was rendered for this study.",
    "names-photographs/reader-instructions.md": "The instructions given to the blind readers of the 19 places in INBA 29.",
    "names-photographs/second-round-instructions.md": "The four tasks given to two new readers after the first round was scored.",
    "names-photographs/geminate-prediction.md": "A prediction about doubled roots, written after scoring and before the two remaining pages were read.",
    "letter-objects/README.md": "See whose words Bahá’u’lláh takes apart by letters where he names letters: the Qur’an’s, his own, Shaykh Aḥmad’s or the Báb’s.",
    "letter-objects/protocol.md": "The frame, the two planned tests and the decision rule, written before any passage of the sample was read.",
    "letter-objects/reader-instructions.md": "The instructions given to the four blind readers of the 100 sampled letter passages.",
    "letter-objects/protocol-2.md": "The plan for reading the other 446 letter passages, written before any of them was drawn.",
    "marked-quotes/README.md": "See whether Bahá’u’lláh explains the Báb’s words by letters or numbers where those words name a letter, a number or a count.",
    "marked-quotes/protocol.md": "The sample, the reading and the planned test, written before any passage was read.",
    "marked-quotes/reader-instructions.md": "The instructions given to the two blind readers of the marked places.",
    "short-quotes/README.md": "See whether Bahá’u’lláh explains any short quotation of the Báb by letters or numbers, and how many short matches are quotations at all.",
    "short-quotes/protocol.md": "The sample, the reading and the planned tests of both stages, written before each was read.",
    "short-quotes/reader-instructions.md": "The instructions given to the four blind readers of the short quotations.",
    "article-rule/README.md": "Test on new places whether a number stated for a word with «ال» leaves the article out, and read what the Báb says about counting it.",
    "article-rule/protocol.md": "The sieve, the chance control, the readers and the planned tests of both stages, written before each run.",
    "article-rule/readings.md": "Two blind readers’ classes for every vote of both stages.",
    "acrostics/README.md": "Read whether the first or last letters of any text of either author spell a hidden text.",
    "acrostics/protocol.md": "The streams, the score, the controls and the two planned tests, with three addenda.",
    "acrostics/reader-instructions.md": "The instructions for the two blind readers of letter strings.",
    "year-words/README.md": "Read whether dated texts carry their year in their words, and where “after a while” is called a year.",
    "year-words/protocol.md": "The dated texts, the seven planned tests of sums against years and the reading of “after a while”, with one addendum.",
    "year-words/reader-instructions.md": "The instructions for the two blind readers of “after a while”.",
    "name-acrostics/README.md": "Read whether the lines of poems or the paragraphs of tablets spell one of 281 names.",
    "name-acrostics/protocol.md": "The names, the places where they may stand, the score and the five planned tests, with one addendum.",
    "line-acrostics/README.md": "Read whether the first or last letters of manuscript lines and pages spell a hidden text in eleven volumes.",
    "line-acrostics/protocol.md": "The volumes, the four families of edge letters and the two comparisons, fixed before scoring.",
    "line-acrostics/reader-instructions.md": "The instructions for the two blind readers of line edges.",
    "verse-acrostics/README.md": "Read whether the first or last letters of the verses of the commentary on Joseph spell a hidden text.",
    "verse-acrostics/protocol.md": "The verses, the three families, the score against random orders and the two planned tests.",
    "lost-words/README.md": "See whether Bahá’u’lláh quotes words of the Báb that no known text has, and which six pieces are left.",
    "lost-words/protocol.md": "The sample, the reading and the planned test on quotations that match no text.",
    "lost-words/addendum.md": "What was done after the result: a repair, speeches set apart, and a search for sources.",
    "lost-words/reader-instructions.md": "The instructions for marking whose words are quoted and where they begin and end.",
    "lost-words/kind-instructions.md": "The instructions for telling an earlier saying from a speech given now.",
    "lost-words/source-instructions.md": "The instructions for judging whether a passage holds a saying.",
    "two-men/README.md": "Read a parable of the Báb with the explanations by Bahá’u’lláh, ‘Abdu’l-Bahá and the Báb himself.",
    "two-men/protocol.md": "The sample, the questions and three planned tests on the parable and the letter Wáw.",
    "two-men/addendum.md": "A later check: which verse the Báb’s two answers are about.",
    "two-men/reader-instructions.md": "The instructions for judging what the letter Wáw means in a passage.",
    "two-men/answer-instructions.md": "Ten questions to the readers of the two explanations of the parable.",
    "two-men/verse-instructions.md": "The instructions for choosing the verse that a believer asked about.",
    "two-men/verse-sheet.md": "Two answers of the Báb and six candidate verses, as the readers saw them.",
    "two-men/readings.md": "What the readers said about the explanations, the manuscript page and the verse.",
    "joseph-name/README.md": "See whom Bahá’u’lláh calls Joseph, and whether the Báb’s key to the name explains it.",
    "joseph-name/protocol.md": "The sample, the reading and three planned tests on the name Joseph.",
    "joseph-name/addendum.md": "A later comparison: how often Ḥusayn stands near Joseph and near other persecuted prophets.",
    "joseph-name/reader-instructions.md": "The instructions for judging whom a name refers to and why it is used.",
    "bab-quoted/README.md": "See whom Bahá’u’lláh takes the Báb’s words to be about when he quotes them, and whether the Báb’s own rule predicts it.",
    "bab-quoted/protocol.md": "The sample, the reading and three planned tests on Bahá’u’lláh’s quotations of the Báb.",
    "bab-quoted/reader-instructions.md": "The instructions for judging whom a passage is about, in its source and where it is quoted.",
    "bab-quoted/readings.md": "Two readings of one line in INBA 3, where a quotation has a different word.",
    "counted-words/README.md": "Compare the figures in the typed texts with the words beside them, and check a verse said to be recited 1360 times a night.",
    "counted-words/protocol.md": "The sample, the rule and three planned tests on figures written beside words.",
    "counted-words/addendum.md": "What was changed after the first run, and a prediction written down before the photographs were opened.",
    "counted-words/readings.md": "Six blind readings of one figure in two photographed copies of a letter by the Báb.",
    "letter-instructions/README.md": "Collect 51 instructions to count or move letters, check the sums, and see whether any gives a rule for drawing words out of a text.",
    "letter-instructions/protocol.md": "The sample, the reading and three planned checks on instructions to read letters or numbers.",
    "letter-instructions/reader-instructions.md": "The instructions for judging whether a text tells somebody to do something with letters or numbers.",
    "letter-instructions/readings.md": "Two readings of two lines in INBA 98, where a stated number corrects a typed word.",
    "hidden-claims/README.md": "Collect 173 statements by both authors that something is hidden in words, and see what it is and how it is to be found.",
    "hidden-claims/protocol.md": "The sample, the reading and three planned tests on statements that something is hidden in words.",
    "hidden-claims/reader-instructions.md": "The instructions for judging whether a text says that something is hidden in words.",
    "bab-answers/README.md": "Collect 26 sentences that the Báb was asked about, and see when and how he explains them by their letters.",
    "bab-answers/protocol.md": "The sample, the splitting and four planned tests on the Báb’s answers, with an addendum on the second reading.",
    "bab-answers/reader-instructions.md": "The instructions for copying out a sentence, its explanation and the key term.",
    "bab-answers/longer-instructions.md": "The instructions for judging whether the longer answers read the letters of a sentence.",
    "asked-sentences/README.md": "Collect 39 sentences that believers asked Bahá’u’lláh about, and test whether his answers are hidden in their letters or numbers.",
    "asked-sentences/protocol.md": "The sample, the splitting and three planned tests on sentences with their author’s own answers, with two addenda.",
    "asked-sentences/reader-instructions.md": "The instructions for copying out a sentence, its explanation and the key term.",
    "place-letters/README.md": "Test whether a letter begins the name of the town it stands for, and read Bahá’u’lláh’s answer to a question about the lands of Ṭá’ and Fá’.",
    "place-letters/protocol.md": "The rule, the table of towns and the two planned tests, with an addendum on what was noticed afterwards.",
    "place-letters/readings.md": "Two blind copies of the sentences about the lands of Ṭá’, Fá’ and Shín from photographs.",
    "letter-rank/README.md": "Ask whether letters explained as holy persons follow the order of rank, and read what the Báb says about the two letters of “Be”.",
    "letter-rank/protocol.md": "The ranks, the sample and the two planned tests, with an addendum on what was noticed afterwards.",
    "letter-rank/reader-instructions.md": "The instructions for finding words explained letter by letter and remarks on a letter’s place.",
    "letter-rank/check-instructions.md": "The instructions for two further readers of three passages.",
    "letter-recipes/README.md": "Work out how the Báb turns the letters of a divine name into amounts of fire, air, water and earth, and check one word in manuscripts.",
    "letter-recipes/protocol.md": "The rule, the sample, the three planned tests and the prediction written before the photographs.",
    "letter-recipes/reader-instructions.md": "The instructions for finding elements tied to letters, words or amounts.",
    "letter-recipes/copy-instructions.md": "The instructions for copying six pieces from two scans of the Book of Names.",
    "letter-recipes/copy-instructions-2.md": "The instructions for copying four pieces from the Princeton copy.",
    "number-riddles/README.md": "Collect the places where the Báb says that a name equals another word in number, and test four riddles in a passage on gold.",
    "number-riddles/protocol.md": "The value rule, the blind test of four unnamed substances and the addendum for the second round.",
    "number-riddles/reader-instructions.md": "The instructions and passage given to the first two readers.",
    "number-riddles/reader-instructions-2.md": "The instructions and corrected passage given to the second two readers.",
    "name-code/README.md": "Read names that Bahá’u’lláh spells by calling their letters, and test the names he writes with “before” and “after”.",
    "name-code/protocol.md": "The rules, the samples and the two later searches for names spelled by letters.",
    "name-code/reader-instructions.md": "The instructions for copying the lines above eleven texts.",
    "name-code/reader-instructions-2.md": "The instructions for copying the calls in four tablets.",
    "letter-meanings/README.md": "Test whether the meanings that the Báb gives to letters are a key to those that Bahá’u’lláh gives, and read the name he finds in الم.",
    "letter-meanings/protocol.md": "The sample, the two keys, the tests and what was noticed afterwards.",
    "letter-meanings/reader-instructions.md": "The instructions given to the two readers of each passage.",
    "two-oceans/README.md": "Test whether the Báb’s rule for reading sacred books predicts the meanings that Bahá’u’lláh gives to words.",
    "two-oceans/protocol.md": "The rule as a table, the three samples, the tests and four addenda.",
    "two-oceans/coder-instructions.md": "The instructions and codes given to the readers of terms and explanations.",
    "missing-days/README.md": "Search the Báb’s texts for the missing days of the Book of Five Modes, and read the rule he gives for the ocean of names and the ocean of creation.",
    "missing-days/protocol.md": "The candidates, controls and passing rule for the search, with the faults found afterwards.",
    "day-register/README.md": "Compare the Báb’s daily register with the Book of Five Modes: whom each day’s text concerns and who received it.",
    "day-register/protocol.md": "The predictions, search words, score and three addenda for the comparison of the register with the book.",
    "day-register/reader-instructions.md": "The instructions given to two readers of the photographed register.",
    "day-letters/README.md": "Ask blind readers who “that Letter” is on days 11, 12 and 14 of the Book of Five Modes, with the six days the register names as controls.",
    "day-letters/protocol.md": "The predictions, passages, reliability rule and the one addendum fixed before the readings.",
    "day-letters/reader-instructions.md": "The instructions given to four readers of the packets.",
    "recipient-names/README.md": "Test whether the letters or number values of 6,869 texts give the recipient’s name, and count openings that play on it.",
    "recipient-names/protocol.md": "The sample, rules, controls and three addenda fixed before each part of the study of recipients’ names.",
    "recipient-names/reader-instructions.md": "The instructions given to two readers of twelve openings in photographed INBA volumes.",
    "recipient-clues/README.md": "Read the recipient’s name from the call in a tablet of Bahá’u’lláh, test the rule on a held-out half, apply it where the catalogue is silent and check scribal headings in the manuscripts.",
    "recipient-clues/protocol.md": "The rule, scoring, predictions and three addenda fixed before the held-out test and before the manuscript check.",
    "recipient-clues/reader-instructions.md": "The instructions given to two readers of the headings at 34 places in photographed INBA volumes.",
    "letter-openings/README.md": "Read the chapter openings of the commentary on Joseph in two manuscripts and test the multiples of 171 on the Báb’s other works.",
    "letter-openings/protocol.md": "The sample, rules, predictions and two addenda fixed before each part of the study.",
    "letter-openings/judge-instructions.md": "The instructions for telling detached letters from ordinary words after the invocation.",
    "letter-openings/wider-judge-instructions.md": "The same instructions for words that open a paragraph and begin with alif–lām–mīm.",
    "letter-openings/reader-instructions.md": "The instructions given to the readers of 87 chapter openings in INBA 3.",
    "letter-openings/princeton-instructions.md": "The instructions and twelve places given to the two readers of Princeton 41.",
    "quotation-copies/README.md": "Compare Bahá’u’lláh’s quotations of the commentary on Joseph with INBA 3, a second text, Princeton 41 and the Bayanic scan.",
    "quotation-copies/protocol.md": "The rules, predictions and rejection test fixed before each part of the comparison.",
    "quotation-copies/reader-instructions.md": "The instructions given to the four readers of Princeton 41 and the Bayanic scan.",
    "quotation-copies/reader-places.md": "The nineteen places and unlabelled wordings the readers were given.",
    "quotation-copies/transcription-instructions.md": "The instructions for transcribing eleven quoted stretches of Princeton 41.",
    "forty-two-verses/README.md": "Count the verse marks of the Báb’s commentary on Joseph in the typed transcription and in photographs of the manuscript.",
    "forty-two-verses/protocol.md": "The sample, the reading and the two predictions fixed before the manuscript readings came back.",
    "forty-two-verses/reader-instructions.md": "The instructions given to each reader of the manuscript’s verse marks.",
    "forty-two-verses/second-reader-instructions.md": "The instructions given to each second reader of disputed places.",
    "badi-print/README.md": "Read a printed edition of the Kitáb-i-Badí‘ blind at the six places where Bahá’u’lláh works with a number the Báb set, including «عدد غريس» and «اجبناك».",
    "badi-print/protocol.md": "The six target words, the one prediction and the scoring rule fixed before the pages were read.",
    "badi-print/reader-instructions.md": "The instructions given to each reader of the printed pages.",
    "alphabet-ladder/README.md": "Compare four typed texts of the Báb’s commentary on the mystery of Há’ at the ladder of letters, where the Partial Inventory text gives no letter for air, water and earth.",
    "five-modes-rhyme/README.md": "Catalogue the twelve days of the Book of Five Modes and test whether its verses rhyme more, and its Persian less, than its other modes.",
    "five-modes-rhyme/protocol.md": "The segmentation, the measure and the two planned tests, written before any ending was counted, with one addendum.",
    "names-modes-rhyme/README.md": "Test whether the usual last letters of the Five Modes predict the endings of the four sections of each name in the Book of Names.",
    "baha-modes-rhyme/README.md": "Test whether Bahá’u’lláh’s Arabic prayers and tablets, sorted by their openings, end their paragraphs in the letters of the Báb’s modes.",
    "baha-modes-rhyme/protocol.md": "The classification by opening, the measure and the three planned tests with a control in the Báb, written before any ending was counted, with one addendum on headings.",
    "persian-modes-rhyme/README.md": "Test whether Bahá’u’lláh’s Persian and mixed prayers and tablets, sorted by their openings, end their paragraphs in letters of their own.",
    "persian-modes-rhyme/protocol.md": "The classification by opening, the measure and the six planned tests, written before any Persian ending was counted, with one addendum on praise and headings.",
    "names-modes-rhyme/protocol.md": "The segmentation, the measure and the three planned tests, written before any ending was counted, with one addendum on the section markers.",
    "alphabet-ladder/protocol.md": "The earlier restoration, how it is scored, what had been seen, and the question about which copy the Partial Inventory text follows.",
    "restored-runs/README.md": "Check in the photographs of INBA 3 whether the typed text restores the Qur’án where both typed texts of the commentary agree.",
    "restored-runs/protocol.md": "The population, sample, positive controls and decision rules fixed before the photographs were read.",
    "restored-runs/reader-instructions.md": "The instructions given to the four readers of 39 places in INBA 3.",
    "disputed-runs/README.md": "Read in the photographs of INBA 3 every Qur’ánic run where the two typed texts of the commentary disagree and that was not read before.",
    "disputed-runs/protocol.md": "The 42 places, six controls, prediction and decision rules fixed before the photographs were read.",
    "disputed-runs/reader-instructions.md": "The instructions given to the four readers of 47 places in INBA 3.",
    "disputed-runs/chapter-57/README.md": "Find and read in the photographs of INBA 3 the three disputed runs that the study of disputed runs could not find or place.",
    "disputed-runs/chapter-57/protocol.md": "The pages, controls, prediction and decision rules fixed before written pages 114 and 125 of INBA 3 were opened.",
    "disputed-runs/chapter-57/reader-instructions.md": "The instructions given to the readers of the places in chapters 57 and 63, with the page crops described.",
    "loose-paraphrase/README.md": "Read in manuscript order the words the Báb puts into Qur’ánic sentences when he changes two or more of their words.",
    "loose-paraphrase/protocol.md": "The gapped alignment, sequences, join score, power check and readers fixed before the held-out chapters were aligned.",
    "loose-paraphrase/readers.md": "The answers of two model readers to five unlabelled word lists.",
    "doubled-letters/replay.md": "Replay the doubled-letter study with a fixed list of earlier paragraph references.",
    "doubled-letters/README.md": "Find whether the Báb and Bahá’u’lláh count a doubled letter once or twice when they state a word’s number.",
    "doubled-letters/protocol.md": "The searches, readers and planned test of both stages, written before each was run.",
    "doubled-letters/reader-instructions.md": "The instructions given to the four blind readers of votes and named places.",
    "doubled-letters/reader-items.md": "The 11 votes and 222 named places that the two stage-1 readers read.",
    "doubled-letters/stage2-items.md": "The seven new votes that the two stage-2 readers read.",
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
standing-orders/reproductions/word-bank-root-recurrence-benchmark.md
standing-orders/reproductions/word_bank_root_recurrence_benchmark.py
standing-orders/reproductions/word_bank_root_recurrence_benchmark.expected.txt
book-of-talismans.md
number-objects/README.md number-objects/protocol.md number-objects/reader-instructions.md number-objects/extract.py number-objects/score.py number-objects/frozen.sha256 number-objects/places.csv number-objects/readers-A.jsonl number-objects/readers-B.jsonl number-objects/codes.csv number-objects/test1.json number-objects/result.json number-objects/checks.csv
names-photographs/README.md names-photographs/protocol.md names-photographs/reader-instructions.md names-photographs/reader-places.txt names-photographs/second-round-instructions.md names-photographs/geminate-prediction.md names-photographs/select.py names-photographs/score.py names-photographs/geminate.py names-photographs/frozen.sha256 names-photographs/places.json names-photographs/readings.json names-photographs/results.csv names-photographs/results.json names-photographs/second-readings.json names-photographs/geminate-readings.json names-photographs/geminate-result.json
letter-objects/README.md letter-objects/protocol.md letter-objects/reader-instructions.md letter-objects/extract.py letter-objects/score.py letter-objects/touching.py letter-objects/frozen.sha256 letter-objects/protocol-2.md letter-objects/extract2.py letter-objects/score2.py letter-objects/frozen-2.sha256 letter-objects/places-2.csv letter-objects/readers-5.jsonl letter-objects/readers-6.jsonl letter-objects/readers-7.jsonl letter-objects/readers-8.jsonl letter-objects/readers-9.jsonl letter-objects/readers-10.jsonl letter-objects/readers-11.jsonl letter-objects/readers-12.jsonl letter-objects/codes-2.csv letter-objects/result-2.json letter-objects/places.csv letter-objects/readers-1.jsonl letter-objects/readers-2.jsonl letter-objects/readers-3.jsonl letter-objects/readers-4.jsonl letter-objects/codes.csv letter-objects/test1.json letter-objects/result.json letter-objects/touching.csv
marked-quotes/README.md marked-quotes/protocol.md marked-quotes/reader-instructions.md marked-quotes/extract.py marked-quotes/score.py marked-quotes/answers.py marked-quotes/frozen.sha256 marked-quotes/places.csv marked-quotes/reader-1.jsonl marked-quotes/reader-2.jsonl marked-quotes/explained.csv marked-quotes/result.json marked-quotes/answers.csv
short-quotes/README.md short-quotes/protocol.md short-quotes/reader-instructions.md short-quotes/extract.py short-quotes/stage2.py short-quotes/score.py short-quotes/answers.py short-quotes/frozen.sha256 short-quotes/places.csv short-quotes/stage2-places.csv short-quotes/reader-1.jsonl short-quotes/reader-2.jsonl short-quotes/stage2-reader-1.jsonl short-quotes/stage2-reader-2.jsonl short-quotes/result.json short-quotes/stage2-result.json short-quotes/explained.csv short-quotes/stage2-explained.csv short-quotes/answers.csv
article-rule/README.md article-rule/protocol.md article-rule/readings.md article-rule/run.py article-rule/stage2.py article-rule/statements.py article-rule/frozen.sha256 article-rule/result.json article-rule/votes.csv article-rule/stage2-votes.csv article-rule/stage2-items.txt article-rule/readings.json article-rule/statements.json
article-rule/seen-places.csv article-rule/recover_seen.py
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
word-bags/README.md word-bags/protocol.md word-bags/check_decoy_ranks.py word-bags/make_challenge.py word-bags/challenges.json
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
acrostics/README.md acrostics/protocol.md acrostics/streams.py acrostics/run.py acrostics/recheck.py acrostics/readers.py acrostics/paragraphs.py acrostics/frozen.sha256 acrostics/power.json acrostics/result.json acrostics/stretches.csv acrostics/recheck.json acrostics/late-shuffle.json acrostics/paragraphs.csv acrostics/paragraphs.json acrostics/reader-instructions.md acrostics/reader-sheet.csv acrostics/sheet-key.csv acrostics/reader-1.csv acrostics/reader-2.csv
year-words/README.md year-words/protocol.md year-words/reader-instructions.md year-words/run.py year-words/after.py year-words/places.py year-words/score_b.py year-words/frozen.sha256 year-words/power.json year-words/result.json year-words/hits.csv year-words/after.json year-words/places.csv year-words/reader-sheet.json year-words/reader-1.json year-words/reader-2.json year-words/readings.json year-words/readings.csv
name-acrostics/README.md name-acrostics/protocol.md name-acrostics/after.json name-acrostics/after.py name-acrostics/frozen.sha256 name-acrostics/hits.csv name-acrostics/line-texts.csv name-acrostics/names.py name-acrostics/pen-name.json name-acrostics/pen_name.py name-acrostics/power-first.json name-acrostics/power.json name-acrostics/result.json name-acrostics/run.py name-acrostics/selfcheck.json name-acrostics/selfcheck.py
line-acrostics/README.md line-acrostics/protocol.md line-acrostics/reader-instructions.md line-acrostics/run.py line-acrostics/check_lines.py line-acrostics/after.py line-acrostics/frozen.sha256 line-acrostics/power.json line-acrostics/after.json line-acrostics/streams.csv line-acrostics/reader-1.csv line-acrostics/reader-2.csv line-acrostics/line-check.json
verse-acrostics/README.md verse-acrostics/protocol.md verse-acrostics/run.py verse-acrostics/frozen.sha256 verse-acrostics/power.json verse-acrostics/result.json verse-acrostics/chapters.csv verse-acrostics/streams.csv
lost-words/README.md lost-words/addendum.md lost-words/after.csv lost-words/after.json lost-words/after.py lost-words/chance-repaired.json lost-words/chance.json lost-words/extract.py lost-words/fragments.csv lost-words/fragments.json lost-words/fragments.py lost-words/frozen.sha256 lost-words/groups.json lost-words/judge-1.csv lost-words/judge-2.csv lost-words/kind-1.csv lost-words/kind-2.csv lost-words/kind-instructions.md lost-words/match.py lost-words/others.csv lost-words/others.py lost-words/places-rest.csv lost-words/places.csv lost-words/proposed.csv lost-words/protocol.md lost-words/reader-A.csv lost-words/reader-B.csv lost-words/reader-C.csv lost-words/reader-D.csv lost-words/reader-instructions.md lost-words/rest.py lost-words/result.json lost-words/sayings.csv lost-words/shared.csv lost-words/shared.py lost-words/source-instructions.md lost-words/sources-key.csv lost-words/sources.json lost-words/sources.py lost-words/stretches-rest.csv lost-words/stretches.csv lost-words/summary.json lost-words/summary.py
two-men/README.md two-men/addendum.md two-men/answer-instructions.md two-men/codes-1a.csv two-men/codes-1b.csv two-men/codes-2a.csv two-men/codes-2b.csv two-men/extract.py two-men/frozen.sha256 two-men/parable.json two-men/parable.py two-men/places.csv two-men/protocol.md two-men/reader-instructions.md two-men/readings.md two-men/result.json two-men/score.py two-men/verse-instructions.md two-men/verse-sheet.md
joseph-name/README.md joseph-name/addendum.md joseph-name/after.json joseph-name/after.py joseph-name/both-names.csv joseph-name/codes-1a.csv joseph-name/codes-1b.csv joseph-name/codes-2a.csv joseph-name/codes-2b.csv joseph-name/extract.py joseph-name/frozen.sha256 joseph-name/names.py joseph-name/neighbours.json joseph-name/neighbours.py joseph-name/places.csv joseph-name/protocol.md joseph-name/reader-instructions.md joseph-name/result.json joseph-name/score.py joseph-name/wide.csv joseph-name/wide.py
bab-quoted/README.md bab-quoted/after.json bab-quoted/after.py bab-quoted/concordance.py bab-quoted/extract.py bab-quoted/frozen.sha256 bab-quoted/phrases.json bab-quoted/phrases.py bab-quoted/places.csv bab-quoted/power.json bab-quoted/protocol.md bab-quoted/quotations.csv bab-quoted/reader-instructions.md bab-quoted/readings.md bab-quoted/result.json bab-quoted/score.py bab-quoted/sources-1.csv bab-quoted/sources-2.csv bab-quoted/uses-1.csv bab-quoted/uses-2.csv
counted-words/README.md counted-words/addendum.md counted-words/article.json counted-words/article.py counted-words/figures.py counted-words/frozen.sha256 counted-words/places.csv counted-words/protocol.md counted-words/readings.md counted-words/result.json counted-words/stated.csv counted-words/stated.json counted-words/stated.py counted-words/temples-first.json counted-words/temples.json counted-words/temples.py
letter-instructions/README.md letter-instructions/extract.py letter-instructions/frozen.sha256 letter-instructions/instructions.csv letter-instructions/places.csv letter-instructions/protocol.md letter-instructions/read-A1.jsonl letter-instructions/read-A2.jsonl letter-instructions/read-B1.jsonl letter-instructions/read-B2.jsonl letter-instructions/reader-instructions.md letter-instructions/readings.md letter-instructions/recall.json letter-instructions/recall.py letter-instructions/result.json letter-instructions/score.py letter-instructions/sums.json letter-instructions/sums.py
hidden-claims/README.md hidden-claims/after.json hidden-claims/after.py hidden-claims/claims.csv hidden-claims/extract.py hidden-claims/frozen.sha256 hidden-claims/places.csv hidden-claims/power.json hidden-claims/protocol.md hidden-claims/read-A1.jsonl hidden-claims/read-A2.jsonl hidden-claims/read-B1.jsonl hidden-claims/read-B2.jsonl hidden-claims/reader-instructions.md hidden-claims/result.json hidden-claims/score.py hidden-claims/targets.json
bab-answers/README.md bab-answers/after.json bab-answers/after.py bab-answers/answers.csv bab-answers/cases.csv bab-answers/extract.py bab-answers/frozen.sha256 bab-answers/letter-readings.csv bab-answers/longer-1.jsonl bab-answers/longer-2.jsonl bab-answers/longer-instructions.md bab-answers/longer-result.json bab-answers/longer.csv bab-answers/longer.py bab-answers/longer_score.py bab-answers/names.py bab-answers/places.csv bab-answers/power.json bab-answers/protocol.md bab-answers/reader-instructions.md bab-answers/result.json bab-answers/split-1.jsonl bab-answers/split-2.jsonl bab-answers/tests.py
asked-sentences/README.md asked-sentences/after.json asked-sentences/after.py asked-sentences/answers.csv asked-sentences/cases.csv asked-sentences/extract.py asked-sentences/frozen.sha256 asked-sentences/longer.csv asked-sentences/longer.py asked-sentences/places.csv asked-sentences/power.json asked-sentences/protocol.md asked-sentences/reader-instructions.md asked-sentences/result.json asked-sentences/score.py asked-sentences/split-1.jsonl asked-sentences/split-2.jsonl
place-letters/README.md place-letters/after.json place-letters/after.py place-letters/beside.csv place-letters/explained.csv place-letters/explained.py place-letters/frozen.sha256 place-letters/identified.csv place-letters/protocol.md place-letters/readings.md place-letters/recipients.csv place-letters/result.json place-letters/same-text.csv place-letters/score.py place-letters/show.py place-letters/towns.csv place-letters/towns.py
letter-rank/README.md letter-rank/after.json letter-rank/after.py letter-rank/arcs.csv letter-rank/arcs.py letter-rank/check-instructions.md letter-rank/frozen.sha256 letter-rank/meanings.csv letter-rank/passages.csv letter-rank/places.csv letter-rank/protocol.md letter-rank/read-1.jsonl letter-rank/read-2.jsonl letter-rank/reader-instructions.md letter-rank/result.json letter-rank/score.py letter-rank/screen.py letter-rank/show.py letter-rank/units.csv
letter-recipes/README.md letter-recipes/after.json letter-recipes/after.py letter-recipes/copy-1.json letter-recipes/copy-2.json letter-recipes/copy-3.json letter-recipes/copy-4.json letter-recipes/copy-instructions-2.md letter-recipes/copy-instructions.md letter-recipes/frozen.sha256 letter-recipes/key.json letter-recipes/protocol.md letter-recipes/reader-1.json letter-recipes/reader-2.json letter-recipes/reader-3.json letter-recipes/reader-4.json letter-recipes/reader-instructions.md letter-recipes/result.json letter-recipes/score.py letter-recipes/screen.csv letter-recipes/screen.py letter-recipes/ties.csv letter-recipes/words.csv
number-riddles/README.md number-riddles/after.json number-riddles/after.py number-riddles/azim.json number-riddles/azim.py number-riddles/frozen.sha256 number-riddles/people.csv number-riddles/people.py number-riddles/protocol.md number-riddles/reader-1.json number-riddles/reader-2.json number-riddles/reader-3.json number-riddles/reader-4.json number-riddles/reader-instructions-2.md number-riddles/reader-instructions.md number-riddles/result-2.json number-riddles/result.json number-riddles/score.py number-riddles/score_second.py
name-code/README.md name-code/across-after.json name-code/across.csv name-code/across.json name-code/across.py name-code/across_after.py name-code/after.json name-code/after.py name-code/catalogue.csv name-code/census.csv name-code/census.py name-code/code.py name-code/companion.json name-code/companion.py name-code/dev.csv name-code/dev.json name-code/frozen.sha256 name-code/predict.py name-code/predictions.csv name-code/protocol.md name-code/reader-1.json name-code/reader-2.json name-code/reader-3.json name-code/reader-4.json name-code/reader-instructions-2.md name-code/reader-instructions.md name-code/selfcheck.csv name-code/selfcheck.py name-code/test.csv name-code/test.json
letter-meanings/README.md letter-meanings/after.json letter-meanings/after.py letter-meanings/bab-key.csv letter-meanings/extract.py letter-meanings/frozen.sha256 letter-meanings/passages.csv letter-meanings/protocol.md letter-meanings/reader-instructions.md letter-meanings/reading-1.tsv letter-meanings/reading-2.tsv letter-meanings/result.json letter-meanings/score.py letter-meanings/tested.csv
two-oceans/README.md two-oceans/after.json two-oceans/after.py two-oceans/coder-instructions.md two-oceans/extra.json two-oceans/extra.py two-oceans/extract.py two-oceans/extract_more.py two-oceans/extract_quran.py two-oceans/frozen.sha256 two-oceans/meanings-1.csv two-oceans/meanings-2.csv two-oceans/meanings-quran-1.csv two-oceans/meanings-quran-2.csv two-oceans/places-more.csv two-oceans/places-quran.csv two-oceans/places.csv two-oceans/power-both.json two-oceans/power-second.json two-oceans/power.json two-oceans/protocol.md two-oceans/result-both.json two-oceans/result-quran.json two-oceans/result-second.json two-oceans/score.py two-oceans/score_both.py two-oceans/score_quran.py two-oceans/split-more.csv two-oceans/split-quran.csv two-oceans/split.csv two-oceans/terms-1.csv two-oceans/terms-2.csv two-oceans/terms-more-1.csv two-oceans/terms-more-2.csv two-oceans/terms-quran-1.csv two-oceans/terms-quran-2.csv two-oceans/tested-quran.csv two-oceans/tested.csv
missing-days/README.md missing-days/after.json missing-days/after.py missing-days/candidates.csv missing-days/dating.csv missing-days/dating.json missing-days/dating.py missing-days/david.csv missing-days/find.py missing-days/frozen.sha256 missing-days/likeness.py missing-days/oceans.csv missing-days/oceans.json missing-days/oceans.py missing-days/protocol.md missing-days/result.json missing-days/rule.csv missing-days/scores.csv
day-register/README.md day-register/protocol.md day-register/reader-instructions.md day-register/score.py day-register/plant.py day-register/concord.py day-register/stones.py day-register/values.py day-register/frozen.sha256 day-register/result.json
day-register/counts.csv day-register/planted.json day-register/places.csv day-register/stones.json day-register/stones-and-addresses.csv day-register/recipients.csv day-register/practice.csv day-register/reader-1.json day-register/reader-2.json
day-letters/README.md day-letters/protocol.md day-letters/reader-instructions.md day-letters/kit.py day-letters/score.py day-letters/frozen.sha256 day-letters/frozen-addendum1.sha256
day-letters/key.json day-letters/packets.json day-letters/readings.json day-letters/results.csv day-letters/result.json
recipient-names/README.md recipient-names/protocol.md recipient-names/reader-instructions.md recipient-names/common.py recipient-names/run.py recipient-names/control_b.py recipient-names/plant.py recipient-names/after.py recipient-names/roots.py recipient-names/roots_after.py recipient-names/habit.py recipient-names/make_names.py
recipient-names/frozen.sha256 recipient-names/names.json recipient-names/roots.json recipient-names/controls.json recipient-names/controls-hits.csv recipient-names/control-b.json recipient-names/planted.json recipient-names/tests.json recipient-names/tests-hits.csv recipient-names/after.json recipient-names/equal-values.csv
recipient-names/roots-result.json recipient-names/roots-hits.csv recipient-names/roots-after.json recipient-names/roots-after-hits.csv recipient-names/divine-names.csv recipient-names/formula.json recipient-names/reader-1.json recipient-names/reader-2.json
recipient-clues/README.md recipient-clues/protocol.md recipient-clues/reader-instructions.md recipient-clues/clues.py recipient-clues/score.py recipient-clues/companion.py recipient-clues/apply.py recipient-clues/sample.py recipient-clues/kit.py recipient-clues/check.py recipient-clues/frozen.sha256
recipient-clues/dev.csv recipient-clues/dev.json recipient-clues/test.csv recipient-clues/test.json recipient-clues/misses-sample.csv recipient-clues/misses.csv recipient-clues/companion-dev.csv recipient-clues/companion-dev.json recipient-clues/companion-test.csv recipient-clues/companion-test.json
recipient-clues/predictions.csv recipient-clues/silent.json recipient-clues/manuscript-sample.csv recipient-clues/manuscript-kit.json recipient-clues/manuscript-key.json recipient-clues/manuscript-kit-2.json recipient-clues/reader-1.json recipient-clues/reader-2.json recipient-clues/manuscript-results.csv recipient-clues/manuscript-results.json
letter-openings/README.md letter-openings/protocol.md letter-openings/judge-instructions.md letter-openings/wider-judge-instructions.md
letter-openings/reader-instructions.md letter-openings/princeton-instructions.md letter-openings/extract.py letter-openings/score.py
letter-openings/wider.py letter-openings/kit.py letter-openings/compare.py letter-openings/princeton.py
letter-openings/candidates.json letter-openings/judge-1.json letter-openings/judge-2.json letter-openings/openings.csv
letter-openings/result.json letter-openings/wider.json letter-openings/wider-judge-1.json letter-openings/wider-judge-2.json
letter-openings/readings.json letter-openings/settled.json letter-openings/photographs.csv letter-openings/photographs.json
letter-openings/princeton-readings.json letter-openings/princeton.csv letter-openings/princeton.json
quotation-copies/README.md quotation-copies/protocol.md quotation-copies/reader-instructions.md quotation-copies/reader-places.md
quotation-copies/transcription-instructions.md quotation-copies/three_texts.py quotation-copies/make_kit.py quotation-copies/compare.py
quotation-copies/full_passages.py quotation-copies/places.csv quotation-copies/passages.csv quotation-copies/three-texts.json
quotation-copies/key.json quotation-copies/readings.json quotation-copies/readings.csv quotation-copies/results.json
quotation-copies/transcriptions.json quotation-copies/full-passages.csv quotation-copies/full-passages.json
forty-two-verses/README.md forty-two-verses/protocol.md forty-two-verses/reader-instructions.md forty-two-verses/second-reader-instructions.md
forty-two-verses/qa_parse.py forty-two-verses/census.py forty-two-verses/kit.py forty-two-verses/count.py
forty-two-verses/crop_pages.sh forty-two-verses/render.swift
restored-runs/README.md restored-runs/protocol.md restored-runs/reader-instructions.md restored-runs/sample.py restored-runs/score.py
restored-runs/key.json restored-runs/kit.json restored-runs/readings.json restored-runs/confirmations.json restored-runs/results.csv restored-runs/results.json
disputed-runs/README.md disputed-runs/protocol.md disputed-runs/reader-instructions.md disputed-runs/sample.py disputed-runs/score.py disputed-runs/rerun.py
disputed-runs/key.json disputed-runs/kit.json disputed-runs/readings.json disputed-runs/confirmations.json disputed-runs/results.csv disputed-runs/results.json disputed-runs/rerun.json
disputed-runs/chapter-57/README.md disputed-runs/chapter-57/protocol.md disputed-runs/chapter-57/reader-instructions.md disputed-runs/chapter-57/score.py
disputed-runs/chapter-57/key.json disputed-runs/chapter-57/kit-A.json disputed-runs/chapter-57/kit-B.json disputed-runs/chapter-57/kit-C.json disputed-runs/chapter-57/kit-D.json disputed-runs/chapter-57/readings.json disputed-runs/chapter-57/confirmations.json disputed-runs/chapter-57/results.csv disputed-runs/chapter-57/results.json
loose-paraphrase/README.md loose-paraphrase/protocol.md loose-paraphrase/readers.md loose-paraphrase/loose.py loose-paraphrase/score.py loose-paraphrase/tables.py
loose-paraphrase/frozen.sha256 loose-paraphrase/dev.json loose-paraphrase/held.json loose-paraphrase/held-score.json loose-paraphrase/changed-words.csv
loose-paraphrase/reader-lists.txt loose-paraphrase/reader-key.json
doubled-letters/replay.py doubled-letters/replay.md doubled-letters/prior.json
doubled-letters/README.md doubled-letters/protocol.md doubled-letters/reader-instructions.md doubled-letters/reader-items.md doubled-letters/stage2-items.md
doubled-letters/doubled.py doubled-letters/stage2.py doubled-letters/make_kit.py doubled-letters/census.py doubled-letters/score.py
doubled-letters/frozen.sha256 doubled-letters/frozen-stage2.sha256 doubled-letters/votes.csv doubled-letters/stage2-votes.csv doubled-letters/named.csv
doubled-letters/search.json doubled-letters/stage2.json doubled-letters/reader-key.json doubled-letters/stage2-key.json doubled-letters/readings.csv
doubled-letters/stage2-readings.csv doubled-letters/census.csv doubled-letters/census.json doubled-letters/result.json doubled-letters/lexicon.json
forty-two-verses/typed-counts.csv forty-two-verses/typed-summary.json
forty-two-verses/readings.json forty-two-verses/second-readings.json forty-two-verses/places.csv forty-two-verses/results.json
forty-two-verses/kits/ch001.txt forty-two-verses/kits/ch012.txt forty-two-verses/kits/ch029.txt forty-two-verses/kits/ch030.txt
forty-two-verses/kits/ch032.txt forty-two-verses/kits/ch067.txt forty-two-verses/kits/ch070.txt
badi-print/README.md badi-print/protocol.md badi-print/reader-instructions.md badi-print/score.py badi-print/frozen.sha256 badi-print/frozen-published.sha256
badi-print/places.csv badi-print/readings.json badi-print/result.json
alphabet-ladder/README.md alphabet-ladder/protocol.md alphabet-ladder/collate.py alphabet-ladder/frozen.sha256
alphabet-ladder/ladder.csv alphabet-ladder/windows.json alphabet-ladder/result.json
five-modes-rhyme/README.md five-modes-rhyme/protocol.md five-modes-rhyme/measure.py five-modes-rhyme/frozen.sha256
five-modes-rhyme/catalogue.csv five-modes-rhyme/endings.csv five-modes-rhyme/result.json
names-modes-rhyme/README.md names-modes-rhyme/protocol.md names-modes-rhyme/measure.py names-modes-rhyme/frozen.sha256
names-modes-rhyme/units.csv names-modes-rhyme/sections.csv names-modes-rhyme/endings.csv names-modes-rhyme/result.json
baha-modes-rhyme/README.md baha-modes-rhyme/protocol.md baha-modes-rhyme/measure.py baha-modes-rhyme/frozen.sha256
baha-modes-rhyme/texts.csv baha-modes-rhyme/words.csv baha-modes-rhyme/result.json
persian-modes-rhyme/README.md persian-modes-rhyme/protocol.md persian-modes-rhyme/measure.py persian-modes-rhyme/sensitivity.py persian-modes-rhyme/frozen.sha256
persian-modes-rhyme/texts.csv persian-modes-rhyme/words.csv persian-modes-rhyme/result.json persian-modes-rhyme/sensitivity.json
""".split()

DATASETS = {
    "persian-modes-rhyme/texts.csv": ("Every Persian and mixed text of Bahá’u’lláh, and of the Báb, in the sample: kind by opening, paragraphs, usual last letter and rhyme share", "persian-modes-rhyme/README.md"),
    "persian-modes-rhyme/words.csv": ("The 25 most common last words of paragraphs for each sample and kind of text", "persian-modes-rhyme/README.md"),
    "persian-modes-rhyme/result.json": ("The six planned tests on Persian and mixed texts, with figures by kind", "persian-modes-rhyme/README.md"),
    "persian-modes-rhyme/sensitivity.json": ("Checks made after the result: the tests without the editor’s end mark, and with a corrected opening rule", "persian-modes-rhyme/README.md"),
    "baha-modes-rhyme/texts.csv": ("Every Arabic text of both authors in the sample: kind by opening, paragraphs, usual last letter and rhyme share", "baha-modes-rhyme/README.md"),
    "baha-modes-rhyme/words.csv": ("The 25 most common last words of paragraphs for each author and kind of text", "baha-modes-rhyme/README.md"),
    "baha-modes-rhyme/result.json": ("The three planned tests for Bahá’u’lláh and the control in the Báb, with figures by kind", "baha-modes-rhyme/README.md"),
    "names-modes-rhyme/units.csv": ("All 176 name units of BB00003 with the sections found and whether each entered the tests", "names-modes-rhyme/README.md"),
    "names-modes-rhyme/sections.csv": ("Each section of the 112 units with four sections: paragraph range, counts, opening words, modal last letter and rhyme share", "names-modes-rhyme/README.md"),
    "names-modes-rhyme/endings.csv": ("The last word of every measured paragraph of the 112 units, by unit and section", "names-modes-rhyme/README.md"),
    "names-modes-rhyme/result.json": ("The three planned tests and figures by position", "names-modes-rhyme/README.md"),
    "five-modes-rhyme/catalogue.csv": ("Each of the 60 sections of BB00005: day, mode, paragraph range, counts, opening words, rhyme shares and usual last letter", "five-modes-rhyme/README.md"),
    "five-modes-rhyme/endings.csv": ("The last word of every measured paragraph of the twelve days, by day and section", "five-modes-rhyme/README.md"),
    "five-modes-rhyme/result.json": ("Mean ranks by mode, the two planned tests, the Friedman statistic and pooled figures", "five-modes-rhyme/README.md"),
    "alphabet-ladder/ladder.csv": ("The letter given to each rank from the moon to man in four typed texts of BB00029, beside the unbroken abjad and the earlier restoration", "alphabet-ladder/README.md"),
    "alphabet-ladder/windows.json": ("The ladder passage of BB00029 ¶¶69–70 in each of the four typed texts, as normalized", "alphabet-ladder/README.md"),
    "alphabet-ladder/result.json": ("The four ladders, the scoring of the restoration, the upper ladder and the whole-text agreement between each pair of texts", "alphabet-ladder/README.md"),
    "badi-print/places.csv": ("The six places, their typed stretches and the pages and bands of the edition that were read", "badi-print/README.md"),
    "badi-print/readings.json": ("The eight readers’ transcriptions and footnotes as returned", "badi-print/README.md"),
    "badi-print/result.json": ("The target words as read, and every difference between the print and the typed text", "badi-print/README.md"),
    "number-objects/places.csv": ("The 168 passages of Bahá’u’lláh with a cue word for number, by reading sheet, with whether each touches a match with the Báb", "number-objects/README.md"),
    "number-objects/codes.csv": ("Both readers’ codes for the 168 number passages: step, object, number and whose words", "number-objects/README.md"),
    "number-objects/test1.json": ("Test 1: number passages touching a match with the Báb, against windows of the same texts", "number-objects/README.md"),
    "number-objects/result.json": ("Counts, agreement and both planned tests on the number passages", "number-objects/README.md"),
    "number-objects/checks.csv": ("My reading of every number step that either reader gave to the Báb, with whose number it is", "number-objects/README.md"),
    "names-photographs/places.json": ("The 19 places drawn for reading: five unread exceptions, four read before and ten typed hits", "names-photographs/README.md"),
    "names-photographs/readings.json": ("Both blind readers’ answers at the 19 places", "names-photographs/README.md"),
    "names-photographs/results.csv": ("Typed, predicted and read triplets at each place, with the verdict", "names-photographs/README.md"),
    "names-photographs/results.json": ("Counts by group and the bound for the typed hits", "names-photographs/README.md"),
    "names-photographs/second-readings.json": ("The second-round readers’ answers, including the page shown twice in the facsimile", "names-photographs/README.md"),
    "names-photographs/geminate-readings.json": ("Two readers’ answers at the two gates with a doubled root", "names-photographs/README.md"),
    "names-photographs/geminate-result.json": ("The doubled-root prediction scored", "names-photographs/README.md"),
    "letter-objects/places.csv": ("The 100 sampled letter passages of Bahá’u’lláh, with whether each touches a match with the Báb", "letter-objects/README.md"),
    "letter-objects/codes.csv": ("Both readers’ codes for the 100 letter passages: step, object and whose words", "letter-objects/README.md"),
    "letter-objects/test1.json": ("Test 1: letter passages touching a match with the Báb, against windows of the same texts", "letter-objects/README.md"),
    "letter-objects/result.json": ("Counts, agreement and both planned tests", "letter-objects/README.md"),
    "letter-objects/touching.csv": ("The 39 frame passages that share five or more words with a text of the Báb, with the shared words", "letter-objects/README.md"),
    "letter-objects/places-2.csv": ("The other 446 letter passages of Bahá’u’lláh, by reading sheet, with whether each touches a match with the Báb", "letter-objects/README.md"),
    "letter-objects/codes-2.csv": ("Both readers’ codes for the other 446 letter passages: step, object and whose words", "letter-objects/README.md"),
    "letter-objects/result-2.json": ("The decision on all 546 letter passages, with the first 100 and the other 446 apart", "letter-objects/README.md"),
    "marked-quotes/places.csv": ("The 33 marked matches, as drawn, with the Báb’s place and the marker word", "marked-quotes/README.md"),
    "marked-quotes/explained.csv": ("Both readers’ codes for the 33 marked places", "marked-quotes/README.md"),
    "marked-quotes/result.json": ("Counts, agreement and the planned tests", "marked-quotes/README.md"),
    "marked-quotes/answers.csv": ("Seven marked quotations that Bahá’u’lláh explains, with both places and his application", "marked-quotes/README.md"),
    "short-quotes/places.csv": ("The 150 short matches of stage 1, as drawn, with the Báb’s place and whether the words name a letter or number", "short-quotes/README.md"),
    "short-quotes/stage2-places.csv": ("The 98 title-cued short matches of stage 2, as drawn", "short-quotes/README.md"),
    "short-quotes/answers.csv": ("51 short quotations of the Báb that Bahá’u’lláh explains, with both places and his application", "short-quotes/README.md"),
    "short-quotes/explained.csv": ("Both readers’ codes for the 150 places of stage 1", "short-quotes/README.md"),
    "short-quotes/stage2-explained.csv": ("Both readers’ codes for the 98 places of stage 2", "short-quotes/README.md"),
    "short-quotes/result.json": ("Counts, agreement and the planned tests of stage 1", "short-quotes/README.md"),
    "short-quotes/stage2-result.json": ("Counts, agreement and the planned tests of stage 2", "short-quotes/README.md"),
    "article-rule/result.json": ("Stage 1 votes for each form, with the chance control", "article-rule/README.md"),
    "article-rule/votes.csv": ("Every stage-1 number that equals a nearby word with or without «ال»", "article-rule/README.md"),
    "article-rule/stage2-votes.csv": ("The new votes of the wider second stage", "article-rule/README.md"),
    "article-rule/readings.json": ("The stated numbers that both readers agreed on, and the outcome of each test", "article-rule/README.md"),
    "article-rule/seen-places.csv": ("Places that earlier studies had cited when the article and doubled-letter searches were run", "article-rule/README.md"),
    "article-rule/statements.json": ("Places where the article is named as letters near a word of counting", "article-rule/README.md"),
    "acrostics/power.json": ("How often planted phrases of each length were found", "acrostics/README.md"),
    "acrostics/result.json": ("Best stretch and number passing in each group, real and control", "acrostics/README.md"),
    "acrostics/stretches.csv": ("Every stretch that scored 14 or more", "acrostics/README.md"),
    "acrostics/recheck.json": ("Surviving stretches and all poems against random orders of their own units", "acrostics/README.md"),
    "acrostics/late-shuffle.json": ("BH01380 with its last 41 couplets in random order", "acrostics/README.md"),
    "acrostics/paragraphs.csv": ("All texts of 10 to 400 paragraphs against random orders", "acrostics/README.md"),
    "year-words/result.json": ("Totals of the seven tests of sums against years", "year-words/README.md"),
    "year-words/power.json": ("How many hits each test needed to pass", "year-words/README.md"),
    "year-words/hits.csv": ("Every phrase that adds up to its text’s year", "year-words/README.md"),
    "year-words/after.json": ("The opening worth 1298 by year, and the phrases worth 1269", "year-words/README.md"),
    "year-words/places.csv": ("Every place with «بعد حين» outside the Báb’s litany", "year-words/README.md"),
    "year-words/reader-sheet.json": ("The 38 passages as the readers saw them", "year-words/README.md"),
    "year-words/reader-1.json": ("First reader’s codes for “after a while”", "year-words/README.md"),
    "year-words/reader-2.json": ("Second reader’s codes for “after a while”", "year-words/README.md"),
    "year-words/readings.json": ("Agreement of the two readers and the places coded as a year", "year-words/README.md"),
    "year-words/readings.csv": ("Both readers’ codes beside each place", "year-words/README.md"),
    "name-acrostics/result.json": ("Totals of the five tests for names and scrambled names", "name-acrostics/README.md"),
    "name-acrostics/hits.csv": ("Every name found, real and scrambled, with its place and chance", "name-acrostics/README.md"),
    "name-acrostics/power.json": ("How often planted names were found", "name-acrostics/README.md"),
    "name-acrostics/power-first.json": ("The same before the correction for single texts was divided", "name-acrostics/README.md"),
    "name-acrostics/selfcheck.json": ("Planted names found by the scan", "name-acrostics/README.md"),
    "name-acrostics/line-texts.csv": ("First letters of every text in short lines", "name-acrostics/README.md"),
    "name-acrostics/after.json": ("Numbers of texts and of names by length", "name-acrostics/README.md"),
    "name-acrostics/pen-name.json": ("Where the name Darvish stands in 18 poems", "name-acrostics/README.md"),
    "line-acrostics/power.json": ("The eleven volumes and how often planted phrases were found in line and page edges", "line-acrostics/README.md"),
    "line-acrostics/after.json": ("The same with one letter in twenty wrong", "line-acrostics/README.md"),
    "line-acrostics/streams.csv": ("All 88 streams of edge letters, real and control, with both p-values", "line-acrostics/README.md"),
    "line-acrostics/reader-1.csv": ("First and last words of the lines on eight manuscript pages, reader 1", "line-acrostics/README.md"),
    "line-acrostics/reader-2.csv": ("First and last words of the lines on eight manuscript pages, reader 2", "line-acrostics/README.md"),
    "line-acrostics/line-check.json": ("Typed edge letters confirmed by the two readers", "line-acrostics/README.md"),
    "verse-acrostics/power.json": ("How often planted phrases were found in the first letters of verses", "verse-acrostics/README.md"),
    "verse-acrostics/result.json": ("Whole-book and chapter scores against random orders of verses", "verse-acrostics/README.md"),
    "verse-acrostics/chapters.csv": ("Every chapter of the commentary on Joseph against random orders of its verses", "verse-acrostics/README.md"),
    "verse-acrostics/streams.csv": ("The first and last letters of the verses of every chapter", "verse-acrostics/README.md"),
    "acrostics/paragraphs.json": ("Counts of low p-values, Test 2 and its power", "acrostics/README.md"),
    "acrostics/reader-sheet.csv": ("The 24 strings as the blind readers saw them", "acrostics/README.md"),
    "acrostics/sheet-key.csv": ("Where each of the 24 strings came from", "acrostics/README.md"),
    "acrostics/reader-1.csv": ("First blind reader of the strings", "acrostics/README.md"),
    "acrostics/reader-2.csv": ("Second blind reader of the strings", "acrostics/README.md"),
    "lost-words/places.csv": ("Every place where the Báb or the Qur’an is named as the speaker", "lost-words/README.md"),
    "lost-words/places-rest.csv": ("The 92 places of the Báb’s that were not drawn", "lost-words/README.md"),
    "lost-words/reader-A.csv": ("First reader: whose words are quoted and where they begin and end", "lost-words/README.md"),
    "lost-words/reader-B.csv": ("Second reader of the same places", "lost-words/README.md"),
    "lost-words/reader-C.csv": ("First reader of the places not drawn", "lost-words/README.md"),
    "lost-words/reader-D.csv": ("Second reader of the places not drawn", "lost-words/README.md"),
    "lost-words/chance.json": ("Scores that chance gives, by length", "lost-words/README.md"),
    "lost-words/chance-repaired.json": ("The same with the Persian letters repaired", "lost-words/README.md"),
    "lost-words/stretches.csv": ("The quoted stretches with their scores and verdicts", "lost-words/README.md"),
    "lost-words/stretches-rest.csv": ("The stretches from the places not drawn", "lost-words/README.md"),
    "lost-words/result.json": ("Totals of the planned test", "lost-words/README.md"),
    "lost-words/after.csv": ("All stretches scored again with the Persian letters repaired", "lost-words/README.md"),
    "lost-words/after.json": ("Counts for Arabic and Persian apart", "lost-words/README.md"),
    "lost-words/others.csv": ("The stretches not found, looked for in other typed texts", "lost-words/README.md"),
    "lost-words/kind-1.csv": ("First reader: earlier saying or speech given now", "lost-words/README.md"),
    "lost-words/kind-2.csv": ("Second reader of the same question", "lost-words/README.md"),
    "lost-words/groups.json": ("The stretches grouped into 46 sayings", "lost-words/README.md"),
    "lost-words/proposed.csv": ("Passages of the Báb’s proposed as sources", "lost-words/README.md"),
    "lost-words/sources-key.csv": ("Which passages were proposed and which were decoys", "lost-words/README.md"),
    "lost-words/judge-1.csv": ("First blind reader of the proposed sources", "lost-words/README.md"),
    "lost-words/judge-2.csv": ("Second blind reader of the proposed sources", "lost-words/README.md"),
    "lost-words/sayings.csv": ("The 46 sayings with their sources", "lost-words/README.md"),
    "lost-words/sources.json": ("Totals for the proposed sources and decoys", "lost-words/README.md"),
    "lost-words/shared.csv": ("Passages announced as the Báb’s that several texts share", "lost-words/README.md"),
    "lost-words/fragments.csv": ("The fixed Arabic pieces in each of Bahá’u’lláh’s texts", "lost-words/README.md"),
    "lost-words/fragments.json": ("The nearest passage by the Báb to each piece", "lost-words/README.md"),
    "lost-words/summary.json": ("Closing figures of the fair comparison", "lost-words/README.md"),
    "two-men/places.csv": ("234 places that name the letter Wáw, as drawn for the sample", "two-men/README.md"),
    "two-men/codes-1a.csv": ("What the Wáw means, first sheet, first reader", "two-men/README.md"),
    "two-men/codes-1b.csv": ("What the Wáw means, first sheet, second reader", "two-men/README.md"),
    "two-men/codes-2a.csv": ("What the Wáw means, second sheet, first reader", "two-men/README.md"),
    "two-men/codes-2b.csv": ("What the Wáw means, second sheet, second reader", "two-men/README.md"),
    "two-men/result.json": ("The Wáw of the six in the texts of both authors", "two-men/README.md"),
    "two-men/parable.json": ("Letters and numbers of the parable compared with other passages", "two-men/README.md"),
    "joseph-name/places.csv": ("464 paragraphs with the name Joseph, Moses, Abraham, Noah or Jesus, as drawn for the sample", "joseph-name/README.md"),
    "joseph-name/codes-1a.csv": ("Whom each name refers to, first sheet, first reader", "joseph-name/README.md"),
    "joseph-name/codes-1b.csv": ("Whom each name refers to, first sheet, second reader", "joseph-name/README.md"),
    "joseph-name/codes-2a.csv": ("Whom each name refers to, second sheet, first reader", "joseph-name/README.md"),
    "joseph-name/codes-2b.csv": ("Whom each name refers to, second sheet, second reader", "joseph-name/README.md"),
    "joseph-name/both-names.csv": ("13 paragraphs with both Joseph and Ḥusayn", "joseph-name/README.md"),
    "joseph-name/wide.csv": ("Figures of Joseph with Ḥusayn within 300 words", "joseph-name/README.md"),
    "joseph-name/neighbours.json": ("Ḥusayn near Joseph and near Nimrod or Pharaoh", "joseph-name/README.md"),
    "joseph-name/result.json": ("The planned tests of the Báb’s key to the name Joseph", "joseph-name/README.md"),
    "joseph-name/after.json": ("Counts on the name Joseph made after the result was known", "joseph-name/README.md"),
    "bab-quoted/quotations.csv": ("281 passages of ten or more words that Bahá’u’lláh’s texts share with the Báb’s", "bab-quoted/README.md"),
    "bab-quoted/places.csv": ("124 quotations of the Báb and 68 of the Qur’an, as drawn for the sample", "bab-quoted/README.md"),
    "bab-quoted/sources-1.csv": ("Whom each passage is about in the Báb’s text, first reader", "bab-quoted/README.md"),
    "bab-quoted/sources-2.csv": ("Whom each passage is about in the Báb’s text, second reader", "bab-quoted/README.md"),
    "bab-quoted/uses-1.csv": ("Whom Bahá’u’lláh applies each passage to, first reader", "bab-quoted/README.md"),
    "bab-quoted/uses-2.csv": ("Whom Bahá’u’lláh applies each passage to, second reader", "bab-quoted/README.md"),
    "bab-quoted/result.json": ("The three planned tests of the Báb’s rule on quoted passages", "bab-quoted/README.md"),
    "bab-quoted/power.json": ("How often the main test would succeed, estimated before the uses were scored", "bab-quoted/README.md"),
    "bab-quoted/after.json": ("Checks on quoted passages made after the result was known", "bab-quoted/README.md"),
    "bab-quoted/phrases.json": ("Texts by Bahá’u’lláh that repeat seven short sentences of the Báb", "bab-quoted/README.md"),
    "counted-words/places.csv": ("491 places where a figure stands in running text, with the words on either side", "counted-words/README.md"),
    "counted-words/stated.csv": ("16 figures that the Báb’s texts state for a named word, with and without the article", "counted-words/README.md"),
    "counted-words/result.json": ("The three planned tests of figures beside words", "counted-words/README.md"),
    "counted-words/article.json": ("The comparison repeated without the article", "counted-words/README.md"),
    "counted-words/stated.json": ("How many of the stated figures fit with and without the article", "counted-words/README.md"),
    "counted-words/temples-first.json": ("The comparison of the nineteen temples before the typed rows were turned round", "counted-words/README.md"),
    "counted-words/temples.json": ("203 names and numbers of the nineteen temples, compared with a second list", "counted-words/README.md"),
    "letter-instructions/instructions.csv": ("55 places where a text may tell a reader to count or move letters, with both readers’ codes", "letter-instructions/README.md"),
    "letter-instructions/places.csv": ("263 places searched for instructions about letters or numbers", "letter-instructions/README.md"),
    "letter-instructions/result.json": ("Counts of the instructions and the comparison of the two authors", "letter-instructions/README.md"),
    "letter-instructions/sums.json": ("The stated sums, carried out step by step", "letter-instructions/README.md"),
    "letter-instructions/recall.json": ("How many places cited by earlier studies the search catches", "letter-instructions/README.md"),
    "hidden-claims/claims.csv": ("173 statements by both authors that something is hidden in words, with both readers’ codes", "hidden-claims/README.md"),
    "hidden-claims/places.csv": ("282 places where a text may say that something is hidden in words", "hidden-claims/README.md"),
    "hidden-claims/result.json": ("Counts and scores of the three planned tests", "hidden-claims/README.md"),
    "hidden-claims/targets.json": ("The 13 texts that say it of themselves, with their best runs of first and last letters", "hidden-claims/README.md"),
    "hidden-claims/power.json": ("How often the letter tests find planted phrases", "hidden-claims/README.md"),
    "hidden-claims/after.json": ("Checks made after the tests", "hidden-claims/README.md"),
    "bab-answers/answers.csv": ("26 sentences the Báb was asked about, with the key term and kind of each answer", "bab-answers/README.md"),
    "bab-answers/cases.csv": ("The 26 cases with the explanation and the text each sentence comes from", "bab-answers/README.md"),
    "bab-answers/places.csv": ("134 places where a question about words may be reported in the Báb’s texts", "bab-answers/README.md"),
    "bab-answers/result.json": ("Scores of the four planned tests for both readers", "bab-answers/README.md"),
    "bab-answers/power.json": ("How often the tests find planted readings", "bab-answers/README.md"),
    "bab-answers/longer.csv": ("Longer answers of both authors, cut around words for letters and numbers", "bab-answers/README.md"),
    "bab-answers/letter-readings.csv": ("Every reading of a sentence’s letters found by the second pair of readers", "bab-answers/README.md"),
    "bab-answers/longer-result.json": ("How often each author reads the letters of a sentence", "bab-answers/README.md"),
    "bab-answers/after.json": ("Checks made after the tests", "bab-answers/README.md"),
    "asked-sentences/answers.csv": ("39 sentences asked about, with the key term and kind of each answer", "asked-sentences/README.md"),
    "asked-sentences/cases.csv": ("The 39 cases with the explanation and the text each sentence comes from", "asked-sentences/README.md"),
    "asked-sentences/places.csv": ("229 places where a question about words may be reported", "asked-sentences/README.md"),
    "asked-sentences/longer.csv": ("Words about letters and numbers after the end of each extract", "asked-sentences/README.md"),
    "asked-sentences/result.json": ("Scores of the three planned tests for both readers", "asked-sentences/README.md"),
    "asked-sentences/power.json": ("How often the tests find planted readings", "asked-sentences/README.md"),
    "asked-sentences/after.json": ("Checks made after the tests", "asked-sentences/README.md"),
    "place-letters/towns.csv": ("98 towns with their spelling and surnames", "place-letters/README.md"),
    "place-letters/recipients.csv": ("72 recipients with a town in the name and the place letters in their tablets", "place-letters/README.md"),
    "place-letters/same-text.csv": ("Place letters of Bahá’u’lláh’s texts beside the towns written out in the same text", "place-letters/README.md"),
    "place-letters/identified.csv": ("Eighteen places where something other than the letter shows the town", "place-letters/README.md"),
    "place-letters/explained.csv": ("Place letters with a word of explanation nearby", "place-letters/README.md"),
    "place-letters/beside.csv": ("Towns written next to their letter", "place-letters/README.md"),
    "place-letters/result.json": ("Scores of the two planned tests", "place-letters/README.md"),
    "place-letters/after.json": ("Checks made after the tests", "place-letters/README.md"),
    "letter-rank/passages.csv": ("Passages that name letters with ranked persons or with a letter’s place", "letter-rank/README.md"),
    "letter-rank/meanings.csv": ("Meanings of letters and the rank given to each", "letter-rank/README.md"),
    "letter-rank/units.csv": ("Words explained letter by letter with ranked meanings", "letter-rank/README.md"),
    "letter-rank/places.csv": ("Remarks on the place of a letter", "letter-rank/README.md"),
    "letter-rank/arcs.csv": ("Mentions of the arcs of descent and ascent", "letter-rank/README.md"),
    "letter-rank/result.json": ("Counts for the two planned tests", "letter-rank/README.md"),
    "letter-rank/after.json": ("Sums in the Báb’s commentary on “Be, and it is”", "letter-rank/README.md"),
    "letter-recipes/screen.csv": ("Passages that may tie letters or amounts to the four elements", "letter-recipes/README.md"),
    "letter-recipes/ties.csv": ("Ties between letters and elements that both readers gave", "letter-recipes/README.md"),
    "letter-recipes/words.csv": ("Words whose letters the Báb gives to the elements", "letter-recipes/README.md"),
    "letter-recipes/key.json": ("Places behind the readers’ code numbers", "letter-recipes/README.md"),
    "letter-recipes/result.json": ("Scores of the planned tests", "letter-recipes/README.md"),
    "letter-recipes/after.json": ("What was noticed after the reading", "letter-recipes/README.md"),
    "letter-recipes/reader-1.json": ("First half, first reader", "letter-recipes/README.md"),
    "letter-recipes/reader-2.json": ("First half, second reader", "letter-recipes/README.md"),
    "letter-recipes/reader-3.json": ("Second half, first reader", "letter-recipes/README.md"),
    "letter-recipes/reader-4.json": ("Second half, second reader", "letter-recipes/README.md"),
    "letter-recipes/copy-1.json": ("Pieces of two Bayanic scans, first reader", "letter-recipes/README.md"),
    "letter-recipes/copy-2.json": ("Pieces of two Bayanic scans, second reader", "letter-recipes/README.md"),
    "letter-recipes/copy-3.json": ("Pieces of Princeton 30, first reader", "letter-recipes/README.md"),
    "letter-recipes/copy-4.json": ("Pieces of Princeton 30, second reader", "letter-recipes/README.md"),
    "number-riddles/people.csv": ("Number riddles about people, with the answer and the names that fit", "number-riddles/README.md"),
    "number-riddles/result.json": ("First blind test of four unnamed substances", "number-riddles/README.md"),
    "number-riddles/result-2.json": ("Second blind test, with the corrected passage", "number-riddles/README.md"),
    "number-riddles/after.json": ("Other ways of taking the numbers, looked at afterwards", "number-riddles/README.md"),
    "number-riddles/azim.json": ("Openings with «العلي العظيم» in texts to ‘Aẓím and to others", "number-riddles/README.md"),
    "number-riddles/reader-1.json": ("Substances listed by the first reader", "number-riddles/README.md"),
    "number-riddles/reader-2.json": ("Substances listed by the second reader", "number-riddles/README.md"),
    "number-riddles/reader-3.json": ("Substances listed by the third reader", "number-riddles/README.md"),
    "number-riddles/reader-4.json": ("Substances listed by the fourth reader", "number-riddles/README.md"),
    "name-code/dev.json": ("Totals of the development half", "name-code/README.md"),
    "name-code/after.json": ("Power of the tests and the catalogue’s recipients", "name-code/README.md"),
    "name-code/catalogue.csv": ("The catalogue’s recipient beside each coded address", "name-code/README.md"),
    "name-code/selfcheck.csv": ("Places where the text says whose namesake a coded person is", "name-code/README.md"),
    "name-code/across-after.json": ("How often random letters would spell a name", "name-code/README.md"),
    "name-code/reader-1.json": ("Lines above eleven texts, first reader", "name-code/README.md"),
    "name-code/reader-2.json": ("Lines above eleven texts, second reader", "name-code/README.md"),
    "name-code/reader-3.json": ("Calls in four tablets, first reader", "name-code/README.md"),
    "name-code/reader-4.json": ("Calls in four tablets, second reader", "name-code/README.md"),
    "name-code/census.csv": ("Every text in which at least three letters are called in at least three places", "name-code/README.md"),
    "name-code/across.csv": ("The thirteen rows of called letters and the names they spell", "name-code/README.md"),
    "name-code/across.json": ("Result of the search for names spelled across a tablet", "name-code/README.md"),
    "name-code/companion.json": ("The people greeted in BH00254 and in BH00365", "name-code/README.md"),
    "name-code/test.csv": ("Coded names in the half of the texts kept for the test", "name-code/README.md"),
    "name-code/test.json": ("Totals of the four tests of names written with before and after", "name-code/README.md"),
    "name-code/dev.csv": ("Coded names in the half of the texts used for development", "name-code/README.md"),
    "name-code/predictions.csv": ("Names predicted for eleven manuscript headings", "name-code/README.md"),
    "letter-meanings/passages.csv": ("Every passage found in which letters are named close to a sign that they are explained", "letter-meanings/README.md"),
    "letter-meanings/bab-key.csv": ("The Báb’s letter meanings with their texts", "letter-meanings/README.md"),
    "letter-meanings/tested.csv": ("Bahá’u’lláh’s 26 letter meanings with the score of each key", "letter-meanings/README.md"),
    "letter-meanings/result.json": ("Totals of the two tests and of the other ways of counting", "letter-meanings/README.md"),
    "letter-meanings/after.json": ("How consistent the Báb is, and the power of the test", "letter-meanings/README.md"),
    "two-oceans/places.csv": ("Every place with «مقصود از» or «المقصود من» in Bahá’u’lláh’s texts", "two-oceans/README.md"),
    "two-oceans/places-more.csv": ("The second sample, mostly places with «يعني»", "two-oceans/README.md"),
    "two-oceans/places-quran.csv": ("Quoted verses of the Qur’an near a word for meaning", "two-oceans/README.md"),
    "two-oceans/split.csv": ("Terms and explanations in the first sample", "two-oceans/README.md"),
    "two-oceans/split-more.csv": ("Terms and explanations in the second sample", "two-oceans/README.md"),
    "two-oceans/split-quran.csv": ("Terms and explanations of Qur’an verses", "two-oceans/README.md"),
    "two-oceans/tested.csv": ("The 95 places of the main test with the rule’s prediction and both readers’ codes", "two-oceans/README.md"),
    "two-oceans/tested-quran.csv": ("The 78 explanations of verses with all four codes", "two-oceans/README.md"),
    "two-oceans/terms-1.csv": ("First reader’s codes for terms, first sample", "two-oceans/README.md"),
    "two-oceans/terms-2.csv": ("Second reader’s codes for terms, first sample", "two-oceans/README.md"),
    "two-oceans/terms-more-1.csv": ("First reader’s codes for terms, second sample", "two-oceans/README.md"),
    "two-oceans/terms-more-2.csv": ("Second reader’s codes for terms, second sample", "two-oceans/README.md"),
    "two-oceans/terms-quran-1.csv": ("First reader’s codes for terms in verses", "two-oceans/README.md"),
    "two-oceans/terms-quran-2.csv": ("Second reader’s codes for terms in verses", "two-oceans/README.md"),
    "two-oceans/meanings-1.csv": ("First reader’s codes for explanations", "two-oceans/README.md"),
    "two-oceans/meanings-2.csv": ("Second reader’s codes for explanations", "two-oceans/README.md"),
    "two-oceans/meanings-quran-1.csv": ("First reader’s codes for explanations of verses", "two-oceans/README.md"),
    "two-oceans/meanings-quran-2.csv": ("Second reader’s codes for explanations of verses", "two-oceans/README.md"),
    "two-oceans/power.json": ("Power of the first sample alone", "two-oceans/README.md"),
    "two-oceans/power-both.json": ("Power of the pooled sample", "two-oceans/README.md"),
    "two-oceans/power-second.json": ("Power of the second sample", "two-oceans/README.md"),
    "two-oceans/result-both.json": ("Totals of the main test", "two-oceans/README.md"),
    "two-oceans/result-second.json": ("Totals of the second sample alone", "two-oceans/README.md"),
    "two-oceans/result-quran.json": ("Totals of the test on verses", "two-oceans/README.md"),
    "two-oceans/after.json": ("How often words about God are explained as the Manifestation", "two-oceans/README.md"),
    "two-oceans/extra.json": ("The plain reading’s score, the lenient count and the power of the comparison", "two-oceans/README.md"),
    "missing-days/candidates.csv": ("Texts with a name or a fixed phrase of the Book of Five Modes", "missing-days/README.md"),
    "missing-days/scores.csv": ("Likeness of every text by the Báb to the known pieces", "missing-days/README.md"),
    "missing-days/result.json": ("Totals of the likeness test", "missing-days/README.md"),
    "missing-days/after.json": ("Sensitivity of the likeness test and the count of “that Letter”", "missing-days/README.md"),
    "missing-days/oceans.csv": ("Every place with the ocean of names or the ocean of creation in both authors", "missing-days/README.md"),
    "missing-days/oceans.json": ("Totals for the two oceans", "missing-days/README.md"),
    "missing-days/rule.csv": ("Nine places where the Báb reads the same words in both oceans", "missing-days/README.md"),
    "missing-days/david.csv": ("The order of David and Moses in the Báb’s texts", "missing-days/README.md"),
    "missing-days/dating.csv": ("Texts with three or more late expressions", "missing-days/README.md"),
    "missing-days/dating.json": ("Late expressions by catalogue period", "missing-days/README.md"),
    "day-register/result.json": ("Totals of the first five tests against the register", "day-register/README.md"),
    "day-register/counts.csv": ("Counts of each search word in the twelve groups", "day-register/README.md"),
    "day-register/planted.json": ("Planted names found in the two letter streams", "day-register/README.md"),
    "day-register/places.csv": ("Every place in the book with a word of the register", "day-register/README.md"),
    "day-register/stones.json": ("The test of the stones named for days 1, 3 and 4", "day-register/README.md"),
    "day-register/stones-and-addresses.csv": ("Every stone and every address in the book", "day-register/README.md"),
    "day-register/recipients.csv": ("Recipients in the register, the index, a letter by the Báb and the book", "day-register/README.md"),
    "day-register/practice.csv": ("The daily mention and the fine for each day, in the register and in the book", "day-register/README.md"),
    "day-letters/results.csv": ("Every reader’s answer for each day, with the evidence check", "day-letters/README.md"),
    "day-letters/result.json": ("Totals of the blind reading of “that Letter”", "day-letters/README.md"),
    "day-letters/packets.json": ("The nine packets of paragraphs given to the readers", "day-letters/README.md"),
    "day-letters/key.json": ("The days behind the packet codes and the reading orders", "day-letters/README.md"),
    "day-letters/readings.json": ("The four readers’ answers as returned", "day-letters/README.md"),
    "day-register/reader-1.json": ("First blind reading of the register", "day-register/README.md"),
    "day-register/reader-2.json": ("Second blind reading of the register", "day-register/README.md"),
    "recipient-names/names.json": ("Romanised names in the catalogue with their Arabic spelling", "recipient-names/README.md"),
    "recipient-names/roots.json": ("The root pattern used for each name", "recipient-names/README.md"),
    "recipient-names/controls.json": ("Totals of the two controls and the corrected second one", "recipient-names/README.md"),
    "recipient-names/controls-hits.csv": ("Every match in the controls", "recipient-names/README.md"),
    "recipient-names/control-b.json": ("Why the second control failed", "recipient-names/README.md"),
    "recipient-names/planted.json": ("Planted names found in each letter stream", "recipient-names/README.md"),
    "recipient-names/tests.json": ("Totals and sensitivity of the eight tests for a hidden name", "recipient-names/README.md"),
    "recipient-names/tests-hits.csv": ("Every match in the eight tests", "recipient-names/README.md"),
    "recipient-names/after.json": ("Estimated sensitivity of the two tests of equal values", "recipient-names/README.md"),
    "recipient-names/equal-values.csv": ("Openings with a word equal in value to the recipient’s name", "recipient-names/README.md"),
    "recipient-names/roots-result.json": ("Totals for openings that share a root with the recipient’s name", "recipient-names/README.md"),
    "recipient-names/roots-hits.csv": ("Every opening that shares a root with the recipient’s name", "recipient-names/README.md"),
    "recipient-names/roots-after.json": ("The same count on invocations only, in four versions", "recipient-names/README.md"),
    "recipient-names/roots-after-hits.csv": ("Every match in the four later versions", "recipient-names/README.md"),
    "recipient-names/divine-names.csv": ("Thirteen divine names and the share of their openings that go to a namesake", "recipient-names/README.md"),
    "recipient-names/formula.json": ("Last words of one opening formula and recipients named Akbar", "recipient-names/README.md"),
    "recipient-names/reader-1.json": ("First blind reading of twelve openings in INBA volumes", "recipient-names/README.md"),
    "recipient-names/reader-2.json": ("Second blind reading of twelve openings in INBA volumes", "recipient-names/README.md"),
    "recipient-clues/dev.csv": ("The 844 predictions on the development half with the catalogue’s names and the score", "recipient-clues/README.md"),
    "recipient-clues/dev.json": ("Totals of the rule on the development half, by cue and language", "recipient-clues/README.md"),
    "recipient-clues/test.csv": ("The 847 predictions on the held-out half with the catalogue’s names and the score", "recipient-clues/README.md"),
    "recipient-clues/test.json": ("Totals of the held-out test, with the shuffled comparison", "recipient-clues/README.md"),
    "recipient-clues/misses-sample.csv": ("Thirty held-out predictions that are not exact, drawn at random", "recipient-clues/README.md"),
    "recipient-clues/misses.csv": ("The same thirty misses with the class given to each", "recipient-clues/README.md"),
    "recipient-clues/companion-dev.csv": ("Development tablets with the tablet that greets the most of the same people", "recipient-clues/README.md"),
    "recipient-clues/companion-dev.json": ("Totals of the greeting-list match on the development half", "recipient-clues/README.md"),
    "recipient-clues/companion-test.csv": ("Held-out tablets with the tablet that greets the most of the same people", "recipient-clues/README.md"),
    "recipient-clues/companion-test.json": ("Totals of the greeting-list match on the held-out half", "recipient-clues/README.md"),
    "recipient-clues/predictions.csv": ("The 127 tablets with an empty Recipient field for which the rule names someone", "recipient-clues/README.md"),
    "recipient-clues/silent.json": ("Totals of the rule on the tablets with an empty Recipient field", "recipient-clues/README.md"),
    "recipient-clues/manuscript-sample.csv": ("The 22 predictions for silent tablets that have a photographed copy", "recipient-clues/README.md"),
    "recipient-clues/manuscript-kit.json": ("The 34 places given to the first reader of headings", "recipient-clues/README.md"),
    "recipient-clues/manuscript-key.json": ("Which tablet each place is, with the prediction and the catalogue’s names", "recipient-clues/README.md"),
    "recipient-clues/manuscript-kit-2.json": ("The 18 places given to the second reader of headings", "recipient-clues/README.md"),
    "recipient-clues/reader-1.json": ("First blind reading of the headings at 34 places in INBA volumes", "recipient-clues/README.md"),
    "recipient-clues/reader-2.json": ("Second blind reading of the headings at 18 places", "recipient-clues/README.md"),
    "recipient-clues/manuscript-results.csv": ("Both readings of each place with the verdict", "recipient-clues/README.md"),
    "recipient-clues/manuscript-results.json": ("Totals of the manuscript check for silent tablets and controls", "recipient-clues/README.md"),
    "letter-openings/candidates.json": ("The 81 words that follow the full invocation in the Báb’s other works", "letter-openings/README.md"),
    "letter-openings/judge-1.json": ("First reader’s sorting of the 81 words", "letter-openings/README.md"),
    "letter-openings/judge-2.json": ("Second reader’s sorting of the 81 words", "letter-openings/README.md"),
    "letter-openings/openings.csv": ("Nineteen groups of detached letters with their sums", "letter-openings/README.md"),
    "letter-openings/result.json": ("The 171 count on new openings", "letter-openings/README.md"),
    "letter-openings/wider.json": ("Paragraph openings by both authors that begin with alif–lām–mīm", "letter-openings/README.md"),
    "letter-openings/wider-judge-1.json": ("First reader’s sorting of the wider list", "letter-openings/README.md"),
    "letter-openings/wider-judge-2.json": ("Second reader’s sorting of the wider list", "letter-openings/README.md"),
    "letter-openings/readings.json": ("Two blind readings of 87 openings in INBA 3", "letter-openings/README.md"),
    "letter-openings/settled.json": ("Doubtful openings looked at again, with reasons", "letter-openings/README.md"),
    "letter-openings/photographs.csv": ("All 111 openings of INBA 3 as typed and as read", "letter-openings/README.md"),
    "letter-openings/photographs.json": ("Totals and the 171 count for INBA 3", "letter-openings/README.md"),
    "letter-openings/princeton-readings.json": ("Two blind readings of twelve openings in Princeton 41", "letter-openings/README.md"),
    "letter-openings/princeton.csv": ("Twelve openings in two manuscripts and two typed texts", "letter-openings/README.md"),
    "letter-openings/princeton.json": ("Totals for the two manuscripts", "letter-openings/README.md"),
    "quotation-copies/places.csv": ("Differences between the quotations, INBA 3 and the second text", "quotation-copies/README.md"),
    "quotation-copies/passages.csv": ("The 33 quoting passages found from either text", "quotation-copies/README.md"),
    "quotation-copies/three-texts.json": ("Totals of the three-text count", "quotation-copies/README.md"),
    "quotation-copies/key.json": ("Which text each unlabelled wording came from", "quotation-copies/README.md"),
    "quotation-copies/readings.json": ("Four readers’ answers at nineteen places in two photographed copies", "quotation-copies/README.md"),
    "quotation-copies/readings.csv": ("Nineteen places with both readings in each copy", "quotation-copies/README.md"),
    "quotation-copies/results.json": ("Totals of the photograph readings", "quotation-copies/README.md"),
    "quotation-copies/transcriptions.json": ("Two transcriptions of the quoted stretches in Princeton 41", "quotation-copies/README.md"),
    "quotation-copies/full-passages.csv": ("Every difference from the quotations in INBA 3, the second text and Princeton 41", "quotation-copies/README.md"),
    "quotation-copies/full-passages.json": ("Totals of the full comparison, as run and after checking", "quotation-copies/README.md"),
    "forty-two-verses/typed-counts.csv": ("Typed verse marks in each of the 111 chapters of the commentary on Joseph", "forty-two-verses/README.md"),
    "forty-two-verses/typed-summary.json": ("How many chapters carry each number of typed verse marks", "forty-two-verses/README.md"),
    "forty-two-verses/readings.json": ("First readers’ answers at every numbered place in seven chapters", "forty-two-verses/README.md"),
    "forty-two-verses/second-readings.json": ("Second readers’ answers at the disputed and control places", "forty-two-verses/README.md"),
    "forty-two-verses/places.csv": ("Every numbered place with the typed mark, both readings and the settled mark", "forty-two-verses/README.md"),
    "forty-two-verses/results.json": ("Verse-mark counts for the calibration chapter and six sampled chapters", "forty-two-verses/README.md"),
    "restored-runs/key.json": ("The 1,604-run population count, the 36 sampled runs and three controls, with their pages", "restored-runs/README.md"),
    "restored-runs/kit.json": ("What the readers were given at each place: pages and typed anchor words only", "restored-runs/README.md"),
    "restored-runs/readings.json": ("Two blind transcriptions of each of the 39 places", "restored-runs/README.md"),
    "restored-runs/confirmations.json": ("My own check on the image where both readers report the same departure", "restored-runs/README.md"),
    "restored-runs/results.csv": ("Each place with the typed run, both readings, their departures and the verdict", "restored-runs/README.md"),
    "restored-runs/results.json": ("Totals, control sensitivity and the estimated rate of hidden departures", "restored-runs/README.md"),
    "disputed-runs/key.json": ("The 41 placed runs, the one not placed and six controls, with the typed run, the second text and their pages", "disputed-runs/README.md"),
    "disputed-runs/kit.json": ("What the readers were given at each place: pages and typed anchor words only", "disputed-runs/README.md"),
    "disputed-runs/readings.json": ("Two blind transcriptions of each of the 47 places", "disputed-runs/README.md"),
    "disputed-runs/confirmations.json": ("My own check on the image where both readers report the same departure", "disputed-runs/README.md"),
    "disputed-runs/results.csv": ("Each place with the typed run, the second text, both readings and the verdict", "disputed-runs/README.md"),
    "disputed-runs/results.json": ("Totals, control checks and the share of disputed runs that the typist restored", "disputed-runs/README.md"),
    "disputed-runs/rerun.json": ("The frozen changed-word rule run again on the transcription corrected from the photographs", "disputed-runs/README.md"),
    "disputed-runs/chapter-57/key.json": ("The places in chapters 57 and 63 and the two controls, with typed runs, corrected pages and the second text", "disputed-runs/chapter-57/README.md"),
    "disputed-runs/chapter-57/kit-A.json": ("What the first reader of chapter 57 was given: crop names and typed anchor words", "disputed-runs/chapter-57/README.md"),
    "disputed-runs/chapter-57/kit-B.json": ("What the second reader of chapter 57 was given", "disputed-runs/chapter-57/README.md"),
    "disputed-runs/chapter-57/kit-C.json": ("What the first reader of chapter 63 was given", "disputed-runs/chapter-57/README.md"),
    "disputed-runs/chapter-57/kit-D.json": ("What the second reader of chapter 63 was given", "disputed-runs/chapter-57/README.md"),
    "disputed-runs/chapter-57/readings.json": ("Two blind transcriptions of each place in each round", "disputed-runs/chapter-57/README.md"),
    "disputed-runs/chapter-57/confirmations.json": ("My own check of the readings on the image", "disputed-runs/chapter-57/README.md"),
    "disputed-runs/chapter-57/results.csv": ("Each place with the typed run, both readings and the verdict", "disputed-runs/chapter-57/README.md"),
    "disputed-runs/chapter-57/results.json": ("Verdicts, control checks and the revised totals of disputed runs", "disputed-runs/chapter-57/README.md"),
    "loose-paraphrase/changed-words.csv": ("Every looser Qur’ánic paraphrase in the commentary on Joseph and its changed words, development and held-out chapters", "loose-paraphrase/README.md"),
    "loose-paraphrase/held-score.json": ("Join scores of the held-out changed words against block shuffles, and the power check on Arabic prose", "loose-paraphrase/README.md"),
    "loose-paraphrase/held.json": ("The gapped alignment of the 54 held-out chapters", "loose-paraphrase/README.md"),
    "loose-paraphrase/dev.json": ("The gapped alignment of the 57 development chapters", "loose-paraphrase/README.md"),
    "loose-paraphrase/reader-key.json": ("Which of the five unlabelled reader lists is the true order, the shuffles and the comparison", "loose-paraphrase/readers.md"),
    "doubled-letters/votes.csv": ("Stage-1 numbers near «عدد», «حساب» or «اسم» that equal a nearby word with a doubled letter counted once or twice", "doubled-letters/README.md"),
    "doubled-letters/stage2-votes.csv": ("Stage-2 votes with «عدّة» added and doubled words taken from a lexicon", "doubled-letters/README.md"),
    "doubled-letters/named.csv": ("Every place that names a doubled or repeated letter, with its context", "doubled-letters/README.md"),
    "doubled-letters/readings.csv": ("Both stage-1 readers’ answers for every vote and named place", "doubled-letters/README.md"),
    "doubled-letters/stage2-readings.csv": ("Both stage-2 readers’ answers for the seven new votes", "doubled-letters/README.md"),
    "doubled-letters/census.csv": ("Numbers collected by earlier studies for words with a doubled consonant, valued both ways", "doubled-letters/README.md"),
    "doubled-letters/census.json": ("Tally of the census by author and fit", "doubled-letters/README.md"),
    "doubled-letters/result.json": ("Planned test outcome, stated votes, named places and the overall tally", "doubled-letters/README.md"),
    "doubled-letters/prior.json": ("Reconstructed earlier paragraph addresses for both searches", "doubled-letters/replay.md"),
    "doubled-letters/search.json": ("Window counts, votes and chance means of stage 1", "doubled-letters/README.md"),
    "doubled-letters/stage2.json": ("Window counts, votes and chance means of stage 2", "doubled-letters/README.md"),
    "doubled-letters/lexicon.json": ("The 4,918 stems typed with a doubled letter in at least half their occurrences", "doubled-letters/README.md"),
    "doubled-letters/reader-key.json": ("What each stage-1 reader item was", "doubled-letters/README.md"),
    "doubled-letters/stage2-key.json": ("What each stage-2 reader item was", "doubled-letters/README.md"),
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
