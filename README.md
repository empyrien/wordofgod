# Word of God

**Searching for new text?** [Extract a passage and judge what it says](READING.md#before-choosing-an-experiment). Keep the words and subject open. Predicting familiar wording is useful only as a separate calibration in this search.

**Contributing research?** [Start here](https://github.com/empyrien/wordofgod/blob/research/order-clues/START_HERE.md) for current findings, reproducible checks and open work. Use [`research/order-clues`](https://github.com/empyrien/wordofgod/tree/research/order-clues) as your starting point and pull request base. The website publishes from `main`.

Can a reproducible procedure recover a previously unknown, intelligible passage from the Arabic or Persian Writings of the Báb and Bahá’u’lláh? We test different ways of reading and ask [what the words actually say](READING.md#what-does-it-say). A numerical or visual symmetry alone cannot answer that question.

**The research has yet to establish a cipher or decode a message.** Word of God is an independent research project with no Bahá’í institutional affiliation. [Project homepage](https://www.empyrien.com/wordofgod/)

**How to test an unknown reading.** Fix the method and leave the wording open. Can readers independently make sense of the Arabic or Persian in the order recovered, even when it is only part of a longer sentence? [Standing reading protocol](READING.md)

## Sources, methods, and results

- **Original texts.** Read the editions in the Bahá’í Reference Library and manuscript facsimiles of corresponding chapters of the two Bayáns. [Qayyúmu’l-Asmáʾ selections](https://www.bahai.org/fa/library/authoritative-texts/the-bab/selections-writings-bab/3) · [Kitáb-i-Aqdas](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas) · [Hidden Words](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words) · [Arabic Bayán VII.1](https://www.datocms-assets.com/74307/1659043380-inba_v043.pdf#page=31) · [Persian Bayán VII.1](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=242)
- **Partial Inventory.** Use the [original-language reading guide](research/partial-inventory/README.md), [file coverage](research/partial-inventory/coverage.csv) and [expanded comparisons](research/partial-inventory/comparisons.md). The [PI Browser repository](https://github.com/portlandiator/PI_browser) supplies the pinned catalogue and original files.
- **Methodology.** Find the editions, reading rules, and controls used in the studies. [Method ledger](research/methods.md) · [Decipherment criteria](research/decipherment.md) · [Reproduction instructions](research/Reproduce.md)
- **Results.** In a held-out *Kitáb-i-Aqdas* test, text matching ranked an existing editorial cross-reference first for 20 of 65 eligible questions. The proposed *Qayyúm* key missed both prespecified predictions on the first 71 Arabic paragraph endings of the *Súriy-i-Haykal*. The *Kitāb al-Rūḥ* abjad transfer remains **unscored** pending manuscript and prior-exposure checks on the 40 candidate locations in BB00009. [Research report](research/Findings.md) · [Experiment register](research/test-register.md) · [Aqdas retrieval result](research/aqdas-question-links/README.md) · [Súriy-i-Haykal result](research/plaintext/haykal-result.md) · [Kitāb al-Rūḥ eligibility record](research/abjad-transfer/eligibility.md)

Bahá’u’lláh’s image of diving into an ocean of words for pearls of wisdom is a guiding passage for this project. In paragraph 180 He uses the image when speaking about the Bayán. In paragraph 182 He invites readers to immerse themselves in His own words. [The Kitáb-i-Aqdas, ¶180](https://www.bahai.org/r/085561333) · [¶182](https://www.bahai.org/r/912049805)

## Before running another test

1. Start with the [method ledger](research/methods.md) for scoped misses and conditions for retesting. Read the [full experiment register](research/test-register.md) or its [machine-readable JSON](public/wordofgod/test-register.json) for previous attempts, results, significance and prior art.
2. Check the [open questions](research/frontiers.md) and [decipherment criteria](research/decipherment.md) when choosing a new test.
3. Use the [reproduction instructions](research/Reproduce.md) for source editions, scripts and previous measurements. Record the complete output so another reader or AI researcher can check it.

## Join the investigation

Bahá’ís and other readers can [share a passage or reading](https://github.com/empyrien/wordofgod/issues/new?template=reading.yml) in ordinary language. You can also read the [existing discussions](https://github.com/empyrien/wordofgod/issues), [propose a test or replication](https://github.com/empyrien/wordofgod/issues/new/choose), or submit a pull request with new evidence. The [contributor guide](CONTRIBUTING.md) describes how to document a result.

The [first open hypothesis](https://github.com/empyrien/wordofgod/issues/1) records six chamber names and positions to check on a third independently catalogued pentacle.

## Evidence and reproducibility

The [research directory](research/) contains source citations, tested hypotheses, methods, measurements, and scripts. Follow the [reproduction instructions](research/Reproduce.md) to rerun the textual experiments and manuscript checks. The [machine-readable catalogue](https://www.empyrien.com/wordofgod/records/index.json) indexes the published data, and the [downloadable archive](https://www.empyrien.com/wordofgod/research.zip) packages the study files.

## Publish an update

Edit the source reports and datasets in `research/`. Update the catalogue definitions in the build script when adding a dataset. Add each test’s method, assessment, outcome, significance, prior source status and evidence link to [test-register.json](public/wordofgod/test-register.json), then rebuild the repository register. The [public homepage](public/wordofgod/index.html) introduces the project, links to original sources and reports the current research status. Keep detailed exploratory readings, test results and transcription corrections in the register. Python 3.9+ and Node.js 20+ can rebuild the project without downloading packages.

```sh
python3 scripts/build_register.py
python3 scripts/build_research.py
python3 scripts/check_site.py
python3 -m http.server 8000 --directory public
```

Open the local server at `/wordofgod/`. Pull requests run the build and link checks. Changes merged to `main` publish to the project's GitHub Pages origin. The existing Empyrien domain routes its `/wordofgod/` path to this origin.
