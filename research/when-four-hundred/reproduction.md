# Rebuilding the four hundred comparisons

[Results](README.md) · [Source groups](plan.md) · [Count check](audit.py) · [Rebuild driver](replay.py)

## Check the archived calculations

In a checkout of this revision, from `research/when-four-hundred`, run

~~~sh
python3 -B audit.py
python3 -B records/audit.py
python3 -B specificity/audit.py
python3 -B requests/audit.py
~~~

No network or source downloads are required for this check. The first standard-library script parses 22 JSON files and 54 tables (1,103,432 data rows, counting both sides of paired ledgers and the compressed tables). It independently assigns the eastern letter values, counts selected dots, checks the paired locations, recomputes the principal scores, and counts the possible allocations in the rain comparison. It checks both treatments of final alif. The calculation of the rain tail gives **722/3,195** by enumerating the left positions within the two sets of right words. A passing audit on stored rows cannot validate the underlying transcriptions.

The [second audit](records/audit.py) reads another 18 JSON files and 821,185 rows in 28 tables. It checks alignment, recalculates letter sums, differences, counts and several alternative outcomes in the second sequence. All scripts use assertions. Leave Python optimization off. Together those first two groups comprise **1,924,617 data rows** across 82 tables and 40 JSON files. That is a file count and row count, not a sample size.

## Replay from original sources

The reference run used Python 3.12.14 on macOS with symlinks. Keep the other research directories from this checkout. No credentials, web calls or downloads are made by the driver. Supply directories containing the files below. Source material is listed by hash and identifier instead of republishing the collections.

| Option | Local files |
|---|---|
| --collection | [PI Browser, c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection), metadata.tar and 16 original archives. [Manifest](../partial-inventory/snapshot.json). |
| --updated | Same layout in a separate directory at [3d000ce](https://github.com/portlandiator/PI_browser/tree/3d000ce1471d5a85b8904fcece5e9aa2d7994618/data/collection). [Manifest](../sea-and-pearls/new-inventory.json). |
| --volumes | The 14 [Reference Library XHTML volumes](../alignments/volumes.json), named by the key with .xhtml appended. |
| --school | DOCX basenames in [the source list](../points-and-direction/school-sources.json). See [the reader](../points-and-direction/school.py) for the check on repackaged documents. |
| --history | The five Arabic texts in [the OpenITI list](../points-and-direction/earlier.json) under their URL basenames. |
| --typed | [27 INBA files](../calendar-turn/sources.json) with each corresponding UTF-8 text file alongside. Preserve the original extension and append .txt. See [the earlier review](../calendar-turn/review.md). |

On macOS the command used for each typed document was

~~~sh
textutil -convert txt -encoding UTF-8 -stdout "$f" > "$f.txt"
~~~

The two hashes in the typed manifest check file bytes and conversion. Point the following shell variables at the six directories and run from the study folder.

~~~sh
python3 -B replay.py \
  --collection "$COLLECTION" --updated "$UPDATED" \
  --volumes "$VOLUMES" --school "$SCHOOL" \
  --history "$HISTORY" --typed "$TYPED"
~~~

The [driver](replay.py) copies only the programs and the prior prose ID list into an empty temporary study directory. It links to the earlier research inputs. It runs 41 steps, including the three synthetic check suites, regenerating each set of forecasts before opening the corresponding answers. It checks filenames as well as bytes, then runs the independent calculation. Three complete isolated replays regenerated **all 76 outputs identically** in 677.5, 707.3 and 651.2 seconds. The separate audit passed. See [boundary cases](checks.py), [further tests](checks_more.py) and [the later cases](checks_final.py). Neither page images nor manual readings are inputs to those calculations.

Run the follow-up after checking the parent files, from the same directory with the same six inputs.

~~~sh
python3 -B records/replay.py \
  --collection "$COLLECTION" --updated "$UPDATED" \
  --volumes "$VOLUMES" --school "$SCHOOL" \
  --history "$HISTORY" --typed "$TYPED"
python3 -B records/agreement.py "$COLLECTION" "$UPDATED"
~~~

The [follow-up driver](records/replay.py) writes into a fresh temporary directory. Some programs consult previous ledgers in the checkout for exposure or comparison. The preceding results are verified before that reuse. In the complete 17-step run **46/46 files** matched byte for byte in 733.1 seconds and the second audit passed. The separate [agreement check](records/agreement.py) prints a post hoc comparison for different surrounding words and all 25 widths. It does not write a ledger. It checks the input words against the registered gate readings. The printed columns give the forecast, then training by noun alone, noun and next word, preceding word alone, preceding word and noun, all three, two fallbacks, and preceding word and noun with matching contexts withheld.

For the [specificity control](specificity/README.md), check the preceding ledgers first, then run the [third driver](specificity/replay.py) in the same manner.

~~~sh
python3 -B specificity/replay.py \
  --collection "$COLLECTION" --updated "$UPDATED" \
  --volumes "$VOLUMES" --school "$SCHOOL" \
  --history "$HISTORY" --typed "$TYPED"
~~~

Two replays matched **10/10** files in 72.0 and 72.1 seconds. The [third audit](specificity/audit.py) checks six tables with 70,506 rows and four JSON files. The first three groups therefore have 132 output files with 1,995,123 table rows. [reports.txt](specificity/reports.txt) fixes the earlier exclusions. The forecast script was given its own default output directory after the predictions were saved. Its computations and output bytes are unchanged.

For the [two forms of address](requests/README.md) and [pronoun test](requests/paired.md), the [fourth driver](requests/replay.py) uses the same six folders.

~~~sh
python3 -B requests/replay.py \
  --collection "$COLLECTION" --updated "$UPDATED" \
  --volumes "$VOLUMES" --school "$SCHOOL" \
  --history "$HISTORY" --typed "$TYPED"
~~~

Two clean runs reproduced **11/11** files in 93.6 seconds each. The [audit](requests/audit.py) checks five JSON files and 135,074 rows in six tables, 67,537 forecasts and their answers. Joint guesses, alternatives and different directions of comparison make these counts dependent. The four groups together have **143 files, 94 tables with 2,130,197 data rows and 49 JSON files**. This is the number replayed and checked, excluding supporting prose and additional console checks.

The optional [prior excerpt check](requests/prior.py) also needs the two relevant Git revisions available locally. It reads earlier text blobs from this repository without checking them out or fetching anything. Run from the same directory.

~~~sh
python3 -B requests/prior.py "$COLLECTION" "$UPDATED"
~~~

It uses the tree at d335bae for the suffix test and excludes the nine additional files in that tree to reproduce the coverage at c3e600a for the request test. Compressed data are read after decompression. It prints prior matches and the totals remaining for three groups, reported [here](requests/paired.md#earlier-excerpts). The excerpts are checked only after the scores are recorded.

## Which texts and which units?

The principal [reader](corpus.py) checks the public archive manifests, excludes withheld IDs from either release, requires a source reference, and uses the older collection except for [18 additions](../points-and-direction/changed.csv) and the previously blank BH03642. The two original solar examples and the previously tested BH01982 ¶1 are set aside. The [edition comparison](collation.py) explicitly restores those records for checking variants. Full comparison groups differ with the question. The following are the totals for the [named-letter comparison](named.json).

| Code | Content | Records, files or volumes | Normalized tokens |
|---|---|---:|---:|
| BB | The Báb, PI | 651 | 1,639,670 |
| BH | Bahá’u’lláh, PI | 11,677 | 4,522,204 |
| AB | ‘Abdu’l-Bahá, PI | 10,902 | 2,104,133 |
| BRL | Reference Library | 14 | 1,289,042 |
| INBA | Typed archive volumes | 27 | 1,436,956 |
| SA | Shaykh Aḥmad | 150 | 1,952,797 |
| SK | Siyyid Káẓim | 149 | 2,429,979 |
| ET | Five older Arabic works in volumes | 164 | 16,275,290 |

The sum **31,650,071** includes quotations, copies, overlapping compilations, multiple witnesses and editorial matter. It is not a count of independent words or of the whole writings of any author. The 11,677 BH records split into 19 additions, 3,865 exposed in the earlier solar comparison, 349 others named in preceding project prose and 7,444 other records. “Base” here normally means those last 7,793 together. Further exclusions, calibration splits and the graph of prior tests differ by analysis. The [coverage file](coverage.json) gives the original opportunities and the number that triggered each initial rule.

PI coordinates in reports are one-based paragraph.word, in their designated transcription. English glosses are for orientation only. The [normalizer](../blind/predict.py) folds common alif, kāf and yāʾ variants, notably ى to ي, and drops vowel marks and elongation. A word can belong to Arabic or Persian even inside a record with a different language label. Punctuation is not an independent word. A standalone و is counted unless the particular experiment says otherwise. A shadda does not double the written letter. The [value function](measure.py) abstains on any unassigned letter, including ة and standalone ء. This differs from the specified [letter-dot conventions](dots-plan.md). Never read a blank numeric field as zero. Source headings, orthography and paragraph division matter.

## What was known before the readings?

The study started from [d0e5578](https://github.com/empyrien/wordofgod/commit/d0e5578da38e0a1c8b703482e411ce5a7d677956). The [862 prior IDs](prose-ids.txt) were taken from research Markdown at that revision. This list is an input to the replay, retained so that later discussions of an example cannot silently make the example ineligible. The earlier solar IDs come from the [earlier reports and tables](../sea-and-pearls/README.md). Each later comparison declares its exclusions in its plan. “Strict” is local to that comparison. It generally adds checks on earlier exposure and identical contexts in the official volumes. It does not certify that a manuscript, paragraph or passage has never been read by anyone.

The first table is [predictions](predictions.csv) plus [answers](answers.csv). Later `*-guesses` and `*-answers` files match by row, as do `*-pairs` and `*-both`. A `masked` digest represents a hidden-word context or a specified visible input, not a measure of semantic equivalence. The `first` indicator depends on the rule. The broader [horizon coverage audit](other_horizons.py) checks possible earlier target positions in these ledgers. Its empty ledger field means no earlier forecast location detected for that word. It does not exclude the word having served as context or having been read by a previous corpus search.

The commits give the sequence of local decisions. Some were sent to the branch in batches. This is an audit trail rather than an independently administered blind study or public preregistration. Finding a new connection after a miss does not change the result of the earlier test.

| Question | Rule before comparison | Saved guesses | Readings or checks |
|---|---|---|---|
| Nouns and grammatical address | [0ddd8de](https://github.com/empyrien/wordofgod/commit/0ddd8de82d8b38ec5cab21764580a448bf0828a2) | [66073b7](https://github.com/empyrien/wordofgod/commit/66073b7e33ad32a0bd9ad16b0c96890ee20fcae6) | [0d4cc08](https://github.com/empyrien/wordofgod/commit/0d4cc084609d212a86730d50fd28ed5188ab81a4) |
| Calling and hearing | [4054edc](https://github.com/empyrien/wordofgod/commit/4054edc505b4e4d87e48e287f11cf15101991672) | [10cff75](https://github.com/empyrien/wordofgod/commit/10cff75d1e62a5ed829bda9ef074db155d46d816) | [9d2b56f](https://github.com/empyrien/wordofgod/commit/9d2b56f8e34ee2e974f821c4d96a6eea5ff88651) |
| Repeated frames and titles | [641398c](https://github.com/empyrien/wordofgod/commit/641398c3633b5d4d2d07ae41cba7aec432e3b667) | [cbe3da2](https://github.com/empyrien/wordofgod/commit/cbe3da255729a15d476144f9263a8343df72547f) | [5c07d4a](https://github.com/empyrien/wordofgod/commit/5c07d4a6386dc8b5b036cfcc4e89f4d8519ac9c5) |
| Five addresses | [3d4ae7b](https://github.com/empyrien/wordofgod/commit/3d4ae7b406ecc3f7aa43ee26c288a4b0646bdb2d) | [2231019](https://github.com/empyrien/wordofgod/commit/2231019ac773514b8ee0b51db84c71e4249b17b4) | [bb92395](https://github.com/empyrien/wordofgod/commit/bb92395408245071f7e60c4784ab524c9841a1ff) |
| Dāl and position four | [dcd6230](https://github.com/empyrien/wordofgod/commit/dcd6230704d061e42c3dd07516b69b6e4ff7f20c) | [bef1141](https://github.com/empyrien/wordofgod/commit/bef11412245372d3ef1e67fceb24fb7dac659e21) | [a6df2da](https://github.com/empyrien/wordofgod/commit/a6df2da6702f40e831d27fc9c06f87f908e539af) |
| Sea and rain | [9928b52](https://github.com/empyrien/wordofgod/commit/9928b5298cc3d994e3797b625dc0ce08b91fb45a) | [06da785](https://github.com/empyrien/wordofgod/commit/06da785b443ed2b70087472b628dd9ffef2439d8) | [19258db](https://github.com/empyrien/wordofgod/commit/19258db8d0b6c82a0ea4ee695638380bca135d6d) |
| Collation and further comparisons | [f21b39e](https://github.com/empyrien/wordofgod/commit/f21b39ee1310e94cce5b5d221d4690f4f0b22238) | Diagnostic | [fae7a8e](https://github.com/empyrien/wordofgod/commit/fae7a8e63e5d8162d8edff9f804d73fa630af5b4), [d8e9e96](https://github.com/empyrien/wordofgod/commit/d8e9e967f6afad21714994a3272f20469c61ec03) |
| Moon, sun and shining | [75ae2bb](https://github.com/empyrien/wordofgod/commit/75ae2bb8190d05e41deb7ecbd4f79e5e1c5cbad0) | [29b7807](https://github.com/empyrien/wordofgod/commit/29b7807dc01d91402a7055587fd71d87a1243d45) | [36abb37](https://github.com/empyrien/wordofgod/commit/36abb37fc6d6e699efd321934d1b7cbfb7ba0281) |
| Refrains | [5008173](https://github.com/empyrien/wordofgod/commit/5008173e18cc521df807c9551f53c80797f976d1) | [49ad93b](https://github.com/empyrien/wordofgod/commit/49ad93bc8ce6770847326cf9cc98aeb0d0743da1) | [879185e](https://github.com/empyrien/wordofgod/commit/879185ef22abd6c0dac39d689e3a5405ddfbf785) |
| Two endings and sixty | [9f03c3a](https://github.com/empyrien/wordofgod/commit/9f03c3a96f0f7cd8bbfe25b53914e9bb58468066) | [6a32986](https://github.com/empyrien/wordofgod/commit/6a32986543841ee5253cb16081b2e48beb105155) | [353ad9b](https://github.com/empyrien/wordofgod/commit/353ad9bf10766aa7c1bd83c48ae1e723c506b658) |
| Named letter | [f09d963](https://github.com/empyrien/wordofgod/commit/f09d9634a19bea8c81d3c46f2e1d23910a6116a3) | [5195f0b](https://github.com/empyrien/wordofgod/commit/5195f0bfe232629604b130f6123f2429b746a2c2) | [79b18a3](https://github.com/empyrien/wordofgod/commit/79b18a3235f2aa344b578bdc1ebd5012cec64d78) |
| Praise | [4a483c1](https://github.com/empyrien/wordofgod/commit/4a483c18d5c5d813a0f3cd38759e112c628bd36b) | [1ded4f0](https://github.com/empyrien/wordofgod/commit/1ded4f0ff3240e44d57b0fc1e6002162f90ff400) | [8412b77](https://github.com/empyrien/wordofgod/commit/8412b77239dbbd7c74f5ab7da32d180c344fca6a) |
| Points | [787f314](https://github.com/empyrien/wordofgod/commit/787f314c6054a49c28edebdfae7311a5f6779aac) | [12909b5](https://github.com/empyrien/wordofgod/commit/12909b57fc9c646b53f2143ce4ab2866037e1d6d) | [1dc2c97](https://github.com/empyrien/wordofgod/commit/1dc2c97343ff3ef554c4cd5961cf9c34fb387c1a) |
| Horizon | [5dd6e38](https://github.com/empyrien/wordofgod/commit/5dd6e389a50039540b3491d1ae9032bd9ad5b611) | [b0397c3](https://github.com/empyrien/wordofgod/commit/b0397c378930ae54d3c8bdead7d27628c90641df) | [5f055d6](https://github.com/empyrien/wordofgod/commit/5f055d601b94447bc722bd84f3886b9034a94ca6) |
| Governing subject | [f56b0fa](https://github.com/empyrien/wordofgod/commit/f56b0fac5b91b43748707d5843830747068da76f) | [58f103e](https://github.com/empyrien/wordofgod/commit/58f103e36fc4d478f8b2db2ae22e01949fee66f3) | [c7b85b2](https://github.com/empyrien/wordofgod/commit/c7b85b2580eeede1e82a2a2ba6e94b08ada9142c) |
| Alif and a thousand | [25e024d](https://github.com/empyrien/wordofgod/commit/25e024d5ab34e9e67c615613e9e45502bf4cab72), [d75f00f](https://github.com/empyrien/wordofgod/commit/d75f00f2f951f544ce0c6149fc804e45de0c9c29) | [a31ce2f](https://github.com/empyrien/wordofgod/commit/a31ce2f7b92355bb5c3b45a0341164613eab3c09) | [26660f4](https://github.com/empyrien/wordofgod/commit/26660f486ac88292c675ceaf2f6039c11dd46543) |
| Other horizon sources | [06bae20](https://github.com/empyrien/wordofgod/commit/06bae20bb4bea22157926cb47cdd14c2edf0e78b) | [d1d410a](https://github.com/empyrien/wordofgod/commit/d1d410af1d7aa87d037cf14a23dea885f745a74d) | [e728920](https://github.com/empyrien/wordofgod/commit/e7289203f4a18fd1b7603cff5745503a61104ea0) |
| The preposition | [4157380](https://github.com/empyrien/wordofgod/commit/4157380a6a21e212801c8b0b05d35f0b4492e910) | [0b325de](https://github.com/empyrien/wordofgod/commit/0b325de1487d21f05fe46b12c5e32348030e47c3) | [e8dfd8d](https://github.com/empyrien/wordofgod/commit/e8dfd8de862661dfb22cbb8aa2751064e697d917) |
| Two records and two realms | [fbff20a](https://github.com/empyrien/wordofgod/commit/fbff20a40feb232767b5f8ffe7bf5a2fd4d6a6c0) | [c62415b](https://github.com/empyrien/wordofgod/commit/c62415ba82d92f50453cb9b95ed011f655816fd8) | [0a9a80c](https://github.com/empyrien/wordofgod/commit/0a9a80c46c4539704e850af574b49aea28f82b5a) |
| Four corners | [45a1f6a](https://github.com/empyrien/wordofgod/commit/45a1f6ad6fae7e4841f5d7207cccf19d4ca125c9), [e789a71](https://github.com/empyrien/wordofgod/commit/e789a7192db43940fa6ee1a1d0ea72cfbf482dd1) | [59f3ad9](https://github.com/empyrien/wordofgod/commit/59f3ad99bcc1d333a7575b36eed4fabc4a88cc70) | [563092e](https://github.com/empyrien/wordofgod/commit/563092ec0db1873e6b4bf7fdd53377eb09b2a240) |
| Nineteenth word | [bfaf11f](https://github.com/empyrien/wordofgod/commit/bfaf11faa01e625874747f1fc8f81a329c90687c) | [1065554](https://github.com/empyrien/wordofgod/commit/1065554b1eb061d369d4ae3b5b4d08420a20fc6f) | [4772a84](https://github.com/empyrien/wordofgod/commit/4772a8445fcd2f29a9c8315df69ff839749cdb9b) |
| Mirror and sacrifice | [923fca4](https://github.com/empyrien/wordofgod/commit/923fca4d8b09f9c0f3b9d5ff5484429120d4cc6f) | [f87d868](https://github.com/empyrien/wordofgod/commit/f87d868b1623ae9ac377067a48c38c4b888763ae) | [d5164e9](https://github.com/empyrien/wordofgod/commit/d5164e9729a0b279913248a0558d9c9c093e1667) |
| Gates and speaker | [5dbb195](https://github.com/empyrien/wordofgod/commit/5dbb19526c9e4b33f5853ab2e98d054e5d09e0aa), [d09186d](https://github.com/empyrien/wordofgod/commit/d09186dfef696542b081f572d5401590d55d3e67) | [179e08d](https://github.com/empyrien/wordofgod/commit/179e08dad466087973f62ca9bddc7944add37ad9) | [bf6b08a](https://github.com/empyrien/wordofgod/commit/bf6b08a219dff4781ed841fa94291e33e7786233) |
| Recipient and speech | [9d673f2](https://github.com/empyrien/wordofgod/commit/9d673f2302b3e0d87686c1337b195d54f51db9a6) | [1939307](https://github.com/empyrien/wordofgod/commit/1939307a0dea34fdb536e3aae626596c5603385d) | [1e89be0](https://github.com/empyrien/wordofgod/commit/1e89be081a877a1c993c5c50f7928345112d87e2) |
| Three forms of opening | [54fb813](https://github.com/empyrien/wordofgod/commit/54fb8138c66c514577491d416006841c7cd72c5e) | [64009d6](https://github.com/empyrien/wordofgod/commit/64009d669b9ed6030e2a6ce1e76d882c66af4b14) | [862367b](https://github.com/empyrien/wordofgod/commit/862367b1060849427eadaa9eba918124beb3ca8f) |
| Counting and requests | [71318aa](https://github.com/empyrien/wordofgod/commit/71318aaa3563d10fae1a94d995937f96b4e12384) | [e189509](https://github.com/empyrien/wordofgod/commit/e189509a230337201206d7d50b5ef01b619f412d) | [910c8db](https://github.com/empyrien/wordofgod/commit/910c8db7b29fba365f19a6c8476ae4ce2b72ecc2) |
| Is 888 specific? | [b99cfde](https://github.com/empyrien/wordofgod/commit/b99cfde1ffef4b7bdd60452532b8cdda1607db87) | [1202ab3](https://github.com/empyrien/wordofgod/commit/1202ab3c0acab485d6a11425ceb948df0f183392) | [c3e600a](https://github.com/empyrien/wordofgod/commit/c3e600a731fbb64af94e7f39467ecd36dc0903d7) |
| Asking Thee and asking God | [ba2f310](https://github.com/empyrien/wordofgod/commit/ba2f310b07ccff2f754048d1aa2243ec4d94ba3d) | [787b703](https://github.com/empyrien/wordofgod/commit/787b70391fa32edd667e91351822c6530126751a) | [d335bae](https://github.com/empyrien/wordofgod/commit/d335bae55f5655822adbc983c56733232885cf19) |
| Later pronoun and earlier verb | [b4d9ac4](https://github.com/empyrien/wordofgod/commit/b4d9ac45a9371a3ce20b339221815ce20b15cf66) | [ddb2e8c](https://github.com/empyrien/wordofgod/commit/ddb2e8c56df9a4da546f1f35ad1b89a3e93e6b0c) | [0a0a1fe](https://github.com/empyrien/wordofgod/commit/0a0a1fedbe1838b0c3dce6db87c919ec1fcb3e08) |

In the follow-up, “unmarked” means no earlier target marker in the specified search history. Stricter checks also use paragraph, work, official-text and sometimes look-back flags. Read the individual plans for exact definitions. Cues can overlap other forecasts. The algorithm generates each open guess without using that row’s answer, but some parallel conditional guesses disclose words present in other trials. Counts by work and direction reselect the first eligible location per stratum. A position can contribute to more than one comparison. A result given the true price, base or candidate forms is conditional. It cannot demonstrate recovery of the word without that information.

One-sided paired tails use the exact binomial upper tail on disagreements. The floating-point output may round an extremely small tail to 0.0, for example against always using the bare word when only two longer alternatives are admitted. That value means numerical underflow. Recompute from wins and losses with integer binomial coefficients if needed. Binary conditional association fixes both margins. Specific diagnostics and permutations are described in the linked reports. Some analyses require five or more distinct successes per direction and superiority to **every** stated comparator. These are safeguards against weak leads. The projects, choices of context, follow-up questions and alternative spellings were not a single fixed statistical family. Repeated phrases across records further weaken independence. None of the tails measures the probability of design. No continuous new Arabic or Persian reading has been established.
