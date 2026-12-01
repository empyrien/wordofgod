# Word of God

A collaborative research archive on abjad, manuscript geometry, and translation in the writings of the Báb and Bahá’u’lláh. Start with the [public research hub](https://www.empyrien.com/wordofgod/) or the [full report](research/Findings.md).

## Join the investigation

Read the [existing issues](https://github.com/empyrien/wordofgod/issues), [propose a test or replication](https://github.com/empyrien/wordofgod/issues/new/choose), or submit a pull request with a source correction or new evidence. The [contributor guide](CONTRIBUTING.md) describes what a reader needs to check a result.

The [first open hypothesis](https://github.com/empyrien/wordofgod/issues/1) records six chamber names and positions to check on a third independently catalogued pentacle.

## Evidence and reproducibility

The [research directory](research/) contains source citations, tested hypotheses, methods, measurements, and scripts. Follow the [reproduction instructions](research/Reproduce.md) to rerun the textual experiments and manuscript checks. The [machine-readable catalogue](https://www.empyrien.com/wordofgod/records/index.json) indexes the published data, and the [downloadable archive](https://www.empyrien.com/wordofgod/research.zip) packages the study files.

## Publish an update

Edit the source reports and datasets in `research/`. Update the catalogue definitions in the build script when adding a dataset. The public landing and contribution pages live in `public/wordofgod/`. Python 3.9+ and Node.js 20+ can rebuild the site without downloading packages.

```sh
python3 scripts/build_research.py
python3 scripts/check_site.py
python3 -m http.server 8000 --directory public
```

Open the local server at `/wordofgod/`. Pull requests run the build and link checks. Changes merged to `main` publish to the project's GitHub Pages origin. The existing Empyrien domain routes its `/wordofgod/` path to this origin.
