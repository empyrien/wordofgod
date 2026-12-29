# Protocol: places named by a letter

Written on 13 December 2026, after counting the places and before any letter was compared with a town.

## The question

Both authors write of “the land of Ṭá’” or “the land of Káf and Rá’” in place of a town’s name. Does one fixed rule read these letters? Is it the same rule in both?

This is an open device. The word “land” or “city” stands before the letter. A hit would recover no hidden text. It would show a letter code that both authors use and how far it can be trusted for a place nobody has identified.

## What was known before

The usual readings of the letters in the *Aqdas* are well known: Ṭá’ is Ṭihrán, Khá’ is Khurásán, and Káf and Rá’ are Kirmán. I also knew that Ṣád is commonly read as Iṣfahán. The rule below allows for this. I had seen how often each letter occurs, the list of towns in the catalogue, and the list of surnames, each by itself.

## The rule

The first letter named is the first letter of the town’s name in Arabic script. If the name begins with alif, its second letter is allowed as well. Any further letters follow later in the name in the same order. `towns.csv` has the spellings, fixed here. `towns.py` finds the places: a word for land, city, country or region, followed by a letter or by letters joined with “and”. Letters that are also common words (را, يا, با, تا, ها, ا, و) are not read as the first letter, except ها followed by another letter. So some real cases are lost.

## Where the answers come from

The catalogue has a column for the recipient’s place. It still has undecoded letters in it, such as “Kaf” and “M Sh”, so other entries may have been decoded from the same letters. It is therefore **not used for a test**.

1. **Surname.** The recipient’s surname from a town, such as Qazvíní, or a town given after “in” or “of” in the name.
2. **Same text.** A town written out in full anywhere in the same text. Towns whose names are common words are left out.

## Tests, for Bahá’u’lláh

1. The unit is a distinct recipient with such a surname. It is a hit if any place letters in the texts to that recipient fit one of the towns. The towns are then dealt again at random among the same recipients.
2. The unit is a pair of a text and a distinct letter group in it. It is a hit if the group fits a town written out in that text. The sets of towns are dealt again at random among texts of similar length, in five groups.

99,999 deals each, one-sided, with Holm correction for the two. A hit is an adjusted p of .05 or less. If neither test is a hit, the rule is not supported by independent evidence.

A surname says where a family came from, and not always where a person lived. A text can write out one town and use a letter for another. So many misses are expected, and the share of hits is no measure of how often the rule is right.

## The Báb

Only 28 texts and six with either kind of answer. That is too few for a test. I read all the places in context and list every one where something other than the letter says which town is meant. Then I ask whether Bahá’u’lláh uses the same letter for the same town.

## Reported without a test

- Hits for each letter, and how many towns in the table fit each letter.
- The catalogue’s place column, with the warning above.
- Groups of two or more letters.
- Places where the author himself explains the letter.

## What this cannot show

It finds no hidden message. The towns in the table come from the catalogue, so a village missing there cannot be found.

## Addendum: what was done after the tests

`score.py` was run once, with the hashes in `frozen.sha256`. The order of work after that was:

1. `after.py` checked how far the two results depend on single letters, on countries, and on the rule itself. A wrong rule, the last letter of the name, was counted for comparison.
2. I read all 57 places of the Báb. I noticed that he never writes “the land of Shín” and that “the land of Fá’” is where his Cause began.
3. I then read every place where Bahá’u’lláh has “the land of Fá’”. That led to BH02858 ¶5, to the question about it in BH01102 ¶7 and, by a search for the rare word ولج, to the explanation in BH00843 ¶9.
4. `explained.py` listed places with a word of explanation near the letter. I read the list, and `identified.csv` has the places where the history of a person, a date or the author says which town is meant.
5. Two readers who were not told the question copied the key sentences from photographs.

Points 2 to 5 were not predicted and have no p-value.

A fault of `towns.py` was seen in the reading and left as it is: «ارض طا و يا عراق», “the land of Ṭá’ or ‘Iráq”, is taken as two letters, since يا is also the name of a letter. Two lands named together, as in “the land of Yá’ and Shín”, are also taken as one group. Such places can only lose a hit or add a chance one, and the random deals have them too.
