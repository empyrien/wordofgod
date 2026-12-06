# Word of God

An open research archive on the Arabic and Persian Writings of the Báb and Bahá’u’lláh. Contributors compare passages, test abjad calculations and examine manuscript layouts. One open question is whether a reading rule drawn from the Báb’s Writings can identify a previously unrecognized passage of guidance in Bahá’u’lláh’s. [Public project and research status](https://www.empyrien.com/wordofgod/)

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

Edit the source reports and datasets in `research/`. Update the catalogue definitions in the build script when adding a dataset. Add each test’s method, assessment, outcome, significance, prior source status and evidence link to [test-register.json](public/wordofgod/test-register.json), then rebuild the repository register. The [public homepage](public/wordofgod/index.html) introduces features that readers can verify directly in the Writings, manuscript facsimiles or authoritative notes. Keep exploratory readings, test results and transcription corrections in the register. A future discovery belongs on the homepage when its evidence establishes a substantive advance toward decipherment. The contribution page lives alongside it. Python 3.9+ and Node.js 20+ can rebuild the project without downloading packages.

```sh
python3 scripts/build_register.py
python3 scripts/build_research.py
python3 scripts/check_site.py
python3 -m http.server 8000 --directory public
```

Open the local server at `/wordofgod/`. Pull requests run the build and link checks. Changes merged to `main` publish to the project's GitHub Pages origin. The existing Empyrien domain routes its `/wordofgod/` path to this origin.
