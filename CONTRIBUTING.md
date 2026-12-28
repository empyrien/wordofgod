# Contributing to Word of God

**Searching for new text?** [Extract a passage and judge what it says](READING.md#before-choosing-an-experiment). Keep the words and subject open. Predicting familiar wording is useful only as a separate calibration in this search.

**Contributing research?** [Start here](START_HERE.md) for current findings, reproducible checks and open work. Use [`research/order-clues`](https://github.com/empyrien/wordofgod/tree/research/order-clues) as your starting point and pull request base. The website publishes from `main`.

Readers can [share a passage or reading](https://github.com/empyrien/wordofgod/issues/new?template=reading.yml) from a study circle, personal reading or work with original-language texts. Describe what you noticed and include whatever reference you have. A question is welcome.

A new reading can start with ordinary numbers and two unremarkable passages. Show what a fixed procedure produces without choosing the desired words first. [Why start with a procedure?](READING.md#why-start-with-a-procedure) explains why no visible pattern is required and why cumulative counting is only one example. If the wording helped you choose the procedure, identify that exploration and set aside fresh material for testing.

Use the [reading protocol](READING.md) to evaluate intelligibility. Include fragments, all original positions and the comparisons that could give a similar impression by chance. Keep predictions of known wording as a separate check.

To propose a cross-author cipher, identify the Báb’s passage that supplies the key and Bahá’u’lláh’s passage to decode. Publish the full original-script output, including uncertain letters, and explain how independent readers can check the proposed meaning. [Decipherment criteria](research/decipherment.md) · [Reviewed experiments from the contributor handoff](research/handoff-review.md)

Search the [issues](https://github.com/empyrien/wordofgod/issues) and the [published record index](https://www.empyrien.com/wordofgod/records/index.json) to find related work. Choose a [hypothesis, replication, or correction form](https://github.com/empyrien/wordofgod/issues/new/choose) to start a discussion. An account is required to submit on GitHub. Anyone can read the site, the evidence, and public discussions.

For a separate calibration or an explicitly requested prediction, identify the unit of analysis and what counts as a hit before inspecting a fresh passage or manuscript. If you have already seen the pattern, document that and propose a new test. Include the author's name, original language and edition, the passage number or shelfmark, the spelling convention, and any exclusions. For a grid, include its dimensions, orientation, starting point, and reading order. Explain what outcome would count against your reading.

A replication should reference the earlier claim, record the expected and observed result, and explain differences in normalization, source selection or transcription. Include negative results and uncertainty about damaged or faint writing. A correction can be as small as identifying a misread letter on a particular folio.

When citing the [Partial Inventory browser](https://portlandiator.github.io/PI_browser/), include the catalogue ID, paragraph link in the original language and the manuscript or edition where possible. Check the [source guide](research/partial-inventory/README.md) for examples and record the revision when counting letters.

## Recording a test or a stopped attempt

Before starting, check the [study plans](research/landscape/plans.md) and [method ledger](research/methods.md) for the closest earlier run. An independent replication can repeat the same rule. For a new variant, link the earlier result and name the change that could affect the answer, such as a different manuscript, a source-supported key, a corrected transcription or a fresh passage chosen in advance.

For every completed test or stopped eligibility check, add a row to the [experiment register](public/wordofgod/test-register.json). Select a `method` and an `assessment` from the [classification key](research/method-families.json). Give the rule, source and extent searched, outcome, evidence link, comparison and any correction for multiple tests. For a `fixed-miss`, give a `scope` naming the exact prediction and inputs that contradicted it. For `not-testable`, identify the missing input or the unmet eligibility threshold. Where plausible spellings disagree, record the readings individually.

For a swarm handoff, distinguish a suggestion, a screen that actually stopped, a reported run and a result with inspectable evidence. Cite a shareable report or public source and attribute any unverified measurements. Keep the original row when adding a replication and cross-reference it in the new report. If new evidence changes an assessment, record what changed and cite the earlier decision. Regenerate both indexes with `python3 scripts/build_register.py`. Edit [series.json](research/landscape/series.json) for each series you change and run `python3 research/landscape/build.py` to generate [the one-line map](research/landscape/map.md) and plan index. Verify the results with `python3 -B scripts/check_research.py`. Revisit [the ranked findings](research/landscape/README.md) when new evidence changes the conclusion.

The [eight checks for a proposed numerical reading](research/pitfalls.md) give worked examples of repeated formulas, edition boundaries and chance comparisons.

For a pull request, link the relevant issue if one exists. Update the study record, include reproducible measurements where available, and show how the evidence supports the wording. Where a third party controls a manuscript image or translation, cite the public source and share material you are entitled to redistribute. The archive’s readers need a precise source location even when the primary material stays with its publisher.

Research pull requests target `research/order-clues`. Publishing a reviewed selection from `main` is a separate step.
