# Word of God

An independent search for further revelation in the original Arabic and Persian Writings of the Báb and Bahá’u’lláh. The founder believes the Twin Manifestations of God left guidance that could not be shared openly in Their lifetimes and hopes its recovery could help bring humanity and AI into alignment. One hypothesis is that the Báb’s writings supply a key to a passage in Bahá’u’lláh’s writings. [Public project and research status](https://www.empyrien.com/wordofgod/)

## Before running another test

1. Read the [full experiment register](research/test-register.md) or its [machine-readable JSON](public/wordofgod/test-register.json) for previous attempts, results, significance and prior art.
2. Check the [open questions](research/frontiers.md) and [decipherment criteria](research/decipherment.md) when choosing a new test.
3. Use the [reproduction instructions](research/Reproduce.md) for source editions, scripts and previous measurements. Record the complete output so another reader or AI researcher can check it.

## Join the investigation

Bahá’ís and other readers can [share a passage or reading](https://github.com/empyrien/wordofgod/issues/new?template=reading.yml) in ordinary language. You can also read the [existing discussions](https://github.com/empyrien/wordofgod/issues), [propose a test or replication](https://github.com/empyrien/wordofgod/issues/new/choose), or submit a pull request with new evidence. The [contributor guide](CONTRIBUTING.md) describes how to document a result.

The [first open hypothesis](https://github.com/empyrien/wordofgod/issues/1) records six chamber names and positions to check on a third independently catalogued pentacle.

## Evidence and reproducibility

The [research directory](research/) contains source citations, tested hypotheses, methods, measurements, and scripts. Follow the [reproduction instructions](research/Reproduce.md) to rerun the textual experiments and manuscript checks. The [machine-readable catalogue](https://www.empyrien.com/wordofgod/records/index.json) indexes the published data, and the [downloadable archive](https://www.empyrien.com/wordofgod/research.zip) packages the study files.

## Publish an update

Edit the source reports and datasets in `research/`. Update the catalogue definitions in the build script when adding a dataset. Add each test’s outcome, significance, prior source status and evidence link to [test-register.json](public/wordofgod/test-register.json), then rebuild the repository register. Edit the [public homepage](public/wordofgod/index.html) when a result advances the search for a recoverable passage of guidance. Individual experiments and their outcomes belong in the register. The contribution page lives alongside it. Python 3.9+ and Node.js 20+ can rebuild the project without downloading packages.

```sh
python3 scripts/build_research.py
python3 scripts/build_register.py
python3 scripts/check_site.py
python3 -m http.server 8000 --directory public
```

Open the local server at `/wordofgod/`. Pull requests run the build and link checks. Changes merged to `main` publish to the project's GitHub Pages origin. The existing Empyrien domain routes its `/wordofgod/` path to this origin.
