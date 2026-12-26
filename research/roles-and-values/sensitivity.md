# Sensitivity of the complete decision

The [original controls](test/plants.csv) checked choice of numbers. Their zero-dose rows always give the same choices against random targets. They cannot measure a false-positive rate. The observed result is already negative.

In 100 simulations per scenario independently draw each marker-language row's four rates (next and previous N and V) with replacement from its own centering cell of at least five, using donors with preceding words where possible. Preserve missingness of previous words. Then choose two random eligible sums and mix the requested label into each corresponding right-hand rate. Multiply both old rates by the remaining fraction first. Preserve the previous-word rates. Run background only, 5% on every type, 20% on every type, then 20% on a random quarter of sorted-letter groups. Include empty trials in that last setting.

Repeat selection, the effect, language and direction requirements, then both 1,999-randomization tests for survivors. Stop at the first failed gate, including once too many randomizations beat the observed statistic for a pass to remain possible. Report both recovery and passing the complete decision. This calibrates observable rates under a model. It cannot simulate an unknown historical grammar or validate an interpretation. Separately recheck BB after omitting cross-author families.
