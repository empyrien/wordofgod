# Computing the alternative distances

[Plan](mass-plan.md). The 52 positions have total 14,579 in the inventory and 14,578 after substituting the reference spelling at position 2. These are units of distance for this trial. They are not a result about meaning.

Use the portable 64-bit Mersenne Twister specified for C++17. Start trial j with seed 2412202603 + j, visit complete records in increasing inventory ID order, start from the original sequence each time, and shuffle in place from the last position to the second. At one-based index k select from 1 through k uniformly by rejecting draws below 2⁶⁴ mod k and using the remainder plus one. Use the same trial for both spellings and all three procedures. No shuffle for trial zero. Unavailable entries move as unavailable entries. Test every source index in order. An exact full pattern is counted once per matching start, irrespective of other shorter prefixes.

A direct forward Python calculation on invented numeric inputs and a C++ search through the candidate coordinate tree agreed on 800 naturally ending matches and 916 complete prefixes before the corpus run. This included a guaranteed positive case for every exercise, every comparison and each spelling, as well as extra chance matches. No assertion is made that all those invented integers occur as actual word values.

```sh
c++ -std=c++17 -O3 -pthread mass_scan.cpp -o "$D/mass_scan"
python3 -B mass.py verify "$D/raw" "$D/mass_scan"
python3 -B mass.py prepare "$D/raw" "$D/weighted"
"$D/mass_scan" "$D/raw" "$D/weighted" 4
python3 -B mass.py follow "$D/raw" "$D/weighted"
```

The last step recounts the stops from every reported start using the simple procedure, selects the predeclared subset, and writes the coordinates after §3. See [setup](opening-implementation.md).
