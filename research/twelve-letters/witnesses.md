# How much of the twelve-letter example is in the source?

Short extracts transcribed without full vocalization. The counts refer to letters on the page. No claim here about a pronunciation of a mnemonic or the intentions of a copyist.

## Ibn Shahráshúb

Compare *Manáqib Ál Abí Ṭálib*, [Najaf, I, p. 261, lines 25–27](https://mc.dlib.nyu.edu/files/books/princeton_aco001261/princeton_aco001261_lo.pdf#page=269) with the other edition, [I, p. 367](https://download.almohsinlibrary.com/SerM/SeEAli/SerEAli1207.pdf#page=367) continuing on [p. 368](https://download.almohsinlibrary.com/SerM/SeEAli/SerEAli1207.pdf#page=368) and a [searchable text](https://babelmadina.com/livre/manaqib/25).

| Reading | Najaf | Other print |
|---|---|---|
| Letters of their names | 42 | 42 |
| Repeated | 28 | 28 |
| Unrepeated | 12 | 12 |
| Last word in the four-word expression | رؤف | رؤوف |
| Dotted, “from Muḥammad to Muḥammad” | 12 | 12 |

In the first spelling **علي حسن مجد رؤف** has exactly the twelve letters if ؤ counts as و. In the second spelling the extra و increases 561 to 567. Normalizing the hamza on the seat never deletes a second letter.

The [ordinary twelve names](inventory.csv) total 42. Keeping one of each after treating final ى as ي leaves 12, with **30** occurrences beyond the first ones. Counting *all positions* of letters that recur gives **38**. Distinguishing ى gives 13 types, 29 excess positions and 37 positions of recurring types. None reproduces the printed 28. Both editions retain the problem. Treating 28 as an instruction to remove exactly that many would leave fourteen letters.

### Two different things one could count

Each خ or ج has one dot. A ب and a ت each count as one dotted position but have different numbers of dots. Here علي contributes one dotted position and two dots with final ي. The last letter in موسى contributes neither in the spelling used for [dot counts](dots.csv).

| Scope | Dotted positions | Actual dots |
|---|---:|---:|
| Imáms 1–12 | 10 | 15 |
| Prepend Muḥammad, include Fáṭimih after ‘Alí | 12 | 18 |
| Same with final ه for ة | 11 | 16 |
| Same fourteen with undotted final yā and ة | 8 | 10 |

One explanation is a change of scope. The first Imám is ‘Alí. Starting with the Prophet Muḥammad and ending at Muḥammad the twelfth Imám gives two endpoints with that name. Include Fáṭimih in the count and **ف** and **ة** supply exactly two more dotted positions. Adding the Prophet alone changes no dots. This reconstruction depends on both the scope and the spelling. The printed line supplies the endpoints. It does not state the intermediate list, or resolve the 28.

## Al-Kaf‘amí and an earlier work

[Ṣafwat al-ṣifāt, p. 386](https://archive.org/download/isdar_turath363/isdar_turath363.pdf#page=386) attributes the observation to *al-Anwār al-muḍīʾa*. The editor identifies a work of al-Nílí in note 2. We checked the attribution as printed here. We have yet to verify the reading against the earlier book itself.

* The main text describes removing repeated letters and combining the remaining twelve, then prints **علم حني فسر وجد**. Note 3 records **المكرر** and **المركز**. Note 4 explains the treatment of alif maqṣúra by its resemblance to yā.
* Note 5 describes a reconstruction using three copies, an omission in a fourth and various phrases written in one margin. Its alternative suggestion **علم حفي سر وجد** has only eleven different letters and lacks ن. The type count can detect the omission. It cannot select a particular ordering of twelve complete letters.
* In a separate [manuscript image, Majlis 12459/1, image 112, lower lines](https://archive.org/details/1200390_201403/page/n111/mode/1up) we read **المركز**. The text proceeds directly from the twelve letters to extracting a name. It supplies no four-word expression at that spot. This one image does not establish which form is the earliest. We have not mapped it to any of the edition’s sigla.

## A later account of fourteen

Ḥasanzāda Ámulí’s *Hazār va yak kalima*, [III, §343, p. 419](https://ablibrary.net/book_content/b/15608/419?lang=ar) gives **علم حين فسّر وجد**, reversing the two final letters in the second word of the edited Arabic reading. It reports an extension from ‘Alí Qáḍí, **طه علم حين فسر وجد**, adding that he did not explain it. Compare [p. 379](https://ablibrary.net/book_content/b/15608/379?lang=ar), where the Qur’anic opening ṭā and hā have values nine and five, and [‘Azízí’s excerpt](https://peyambareomid.blogfa.com/post/69). These are page-numbered digital text and a derivative account. We could not check a photograph of p. 419. An [informal transcription](https://telegram.me/s/SalehiBooks?before=4020&q=%23%D8%B7%DB%8C_%D8%A7%D9%84%D8%A7%D8%B1%D8%B6) gives طاها.

These are testable differences. Muḥammad adds no new type. With ة treated as ه, the fully written **فاطمة** adds **ا ط ه** to the twelve types. The short طه lacks ا and the expanded طاها supplies **two** alifs. Neither fits the fifteen distinct letters exactly. Writing فطمه instead would make the first example work, but the report does not give that spelling or say to drop the alif. We keep the discrepancy visible in [the comparison](expressions.csv).

[Return to the ordering test](README.md)
