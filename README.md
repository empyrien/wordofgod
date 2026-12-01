# Word of God

A collaborative inquiry into whether guidance that could not be divulged at the time was encoded as additional Arabic or Persian text. One hypothesis is that the Báb’s writings supply a key to a message in Bahá’u’lláh’s writings. The [decipherment criteria](research/decipherment.md) specify how to test a proposed key and how readers can assess the resulting words. The [public test register](https://www.empyrien.com/wordofgod/#results) and [open tests](https://www.empyrien.com/wordofgod/#open-tests) record what has been tried and what remains open.

## Join the investigation

Read the [existing issues](https://github.com/empyrien/wordofgod/issues), [propose a test or replication](https://github.com/empyrien/wordofgod/issues/new/choose), or submit a pull request with a source correction or new evidence. The [contributor guide](CONTRIBUTING.md) describes what a reader needs to check a result.

The [first open hypothesis](https://github.com/empyrien/wordofgod/issues/1) records six chamber names and positions to check on a third independently catalogued pentacle.

## Evidence and reproducibility

The [research directory](research/) contains source citations, tested hypotheses, methods, measurements, and scripts. Follow the [reproduction instructions](research/Reproduce.md) to rerun the textual experiments and manuscript checks. The [machine-readable catalogue](https://www.empyrien.com/wordofgod/records/index.json) indexes the published data, and the [downloadable archive](https://www.empyrien.com/wordofgod/research.zip) packages the study files.

## Publish an update

Edit the source reports and datasets in `research/`. Update the catalogue definitions in the build script when adding a dataset. For a result on the homepage, add its observation, significance, prior source status and evidence link to [test-register.json](public/wordofgod/test-register.json). The public landing and contribution pages live in `public/wordofgod/`. Python 3.9+ and Node.js 20+ can rebuild the site without downloading packages.

```sh
python3 scripts/build_research.py
python3 scripts/build_register.py
python3 scripts/check_site.py
python3 -m http.server 8000 --directory public
```

Open the local server at `/wordofgod/`. Pull requests run the build and link checks. Changes merged to `main` publish to the project's GitHub Pages origin. The existing Empyrien domain routes its `/wordofgod/` path to this origin.
