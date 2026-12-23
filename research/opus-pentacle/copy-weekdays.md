# The missing day in a copyist’s calendar

A co-occurrence of the number three and the name for three hundred looked intriguing. It occurs in a copyist’s note after the Báb’s writing. In [Princeton 7](https://catalog.princeton.edu/catalog/99131595489006421), the note says that copying ended on Saturday, 19 Rajab, **three and three hundred after a thousand**. The catalogue agrees on the date, 19 Rajab 1303. The [tabular calendar](https://aa.usno.navy.mil/data/islamic_observances) puts that on **Friday**, April 23, 1886. The [strict forecast](date-audit-plan.md) missed by one day. Local months need not start at the tabular date. Would the one-day difference hold up on three other pages?

Before reading them I took their dates from the catalogue and [committed the three weekdays](copy-weekdays-plan.md) assuming Saturday for the first and a full month of 30 days in Rajab. No fitting a new starting day after opening another page.

| Source, in order | Civil table | Forecast | Short Rajab alternative | What the copyist actually wrote | Year form |
|---|---|---|---|---|---|
| [14v, right](https://iiif-cloud.princeton.edu/iiif/2/2d%2Ff4%2F86%2F2df4865213f943508be75a28e7859db8%2Fintermediate_file/full/full/0/default.jpg) | Fri, Apr 23 | Given | Given | يوم السبت التاسع عشر, Sat 19 Rajab | Words |
| [28v, right](https://iiif-cloud.princeton.edu/iiif/2/e5%2Ff3%2F03%2Fe5f30364034e4f0bb4b037bbb6424771%2Fintermediate_file/full/full/0/default.jpg) | Thu, Apr 29 | **Fri** | Fri | يوم الجمعة الخامس والعشرين, Fri 25 Rajab | Words |
| [110r, left](https://iiif-cloud.princeton.edu/iiif/2/dc%2F57%2Fa6%2Fdc57a6288d3546eb8538532f0791719b%2Fintermediate_file/full/full/0/default.jpg) | Mon, May 24 | **Tue** | Mon | يوم الثلثاء العشرين, Tue 20 Shaʿbán | Digits |
| [117v, right](https://iiif-cloud.princeton.edu/iiif/2/e6%2F9e%2F50%2Fe69e5024876f4c84a0b4da76c5500767%2Fintermediate_file/full/full/0/default.jpg) | Wed, May 26 | **Thu** | Wed | يوم الخميس الثاني والعشرين, Thu 22 Shaʿbán | Digits |

Inspect the short centered lines at the end of each piece. Weekday labels and day numbers here are my normalized readings, not a diplomatic edition. In the last two the year **۱۳۰۳** is underlined, appearing in a different place in each line. Spelling out the year as **ثلث و ثلثمائة بعد الألف** transferred only once in three. All three weekday forecasts were correct. The Friday checks the original offset within Rajab. The Tuesday distinguishes the two proposed month lengths, then the Thursday agrees with the Tuesday.

The four dates fit a single calendar displaced a day from the civil table. This is what successful independent checks of a small discrepancy can look like. It does not tell us whether a crescent sighting, a convention, or a common antecedent caused it. These are linked checks within one manuscript. The month length is tested once. Treating the three as independent random draws out of seven would give an inflated impression of the strength of the test.

### Why this matters for later searches

* In this inventory snapshot [BB00023 ¶167](https://portlandiator.github.io/PI_browser/?id=BB00023&paragraph=167&lang=original) preserves the dated note **after** the ending at ¶166. Its date belongs to the copy. Do not move this text of the Báb into the year 1886. The catalogue describes the first work as unidentified. The title *Treatise on the four pillars* comes from the Partial Inventory.
* The other three [inventory records](https://portlandiator.github.io/PI_browser/) BH00012 ¶119, BB00036 ¶59 and BB00037 ¶74 stop at their respective earlier endings. They omit the corresponding notes, though the scan preserves them. Other witnesses may underlie the digital texts. The catalogue’s title for the last work also differs from the inventory title. Match the coordinates and closing words before comparing. A uniform rule that takes the last line of every digital work can inadvertently read words of a different person.
* Keep BB00023 ¶167 when reproducing any previous test. Also show a sensitivity check without it if an answer depends on that paragraph. Retain a record of both decisions. [The date concordance](history-base.csv) gives the position even though the initial small-number matcher missed ثلث.

### Calculation and limits

[copy_calendar.py](copy_calendar.py) uses the civil epoch of Friday 16 July 622 Julian and a 30-year cycle of alternating month lengths with 11 leap days. It checks the closed expression against an explicit cycle for every month of years 1–1519. See [the numbers](copy-days.json), and the [U.S. Naval Observatory’s distinction between table and crescent](https://aa.usno.navy.mil/data/islamic_observances). [All three U.S. Naval Observatory tabulations for 1886](https://aa.usno.navy.mil/api/observances/islamic?year=1886) agree with this implementation at 1 Ramaḍán (June 3), 1 Shawwál (July 3) and 1 Muḥarram of 1304 (September 30). That verifies the arithmetic against another table. The dates refer to daylight. With this table **10/61** years from 1260 through 1320 have a Saturday on 19 Rajab, including 1263. Allow one day and **28/61** fit. For 1003, 1203, 1263, 1260, 1261 the weekdays are Thursday, Wednesday, Saturday, Sunday, Thursday respectively. The separate correspondence dated 9 Rajab 1308 gives Wednesday 18 February 1891 in the table, agreeing with the PI conversion. That conversion could have used the same arithmetic. There is no basis for carrying the 1886 day adjustment to other years.

Run `python3 -B copy_calendar.py copy-days.json` from here. Image digests and numbering follow the [public manifest](https://figgy.princeton.edu/iiif/lookup/ark:/88435/3197xr17w). A leaf and a scan number are different. The offset changes inside this volume.

| Image | SHA-256 of full image |
|---|---|
| 19 | `eef9f36eb26ea98b39694fec0edfaf8eb4cda1b0a4934e366c3c098661b6075b` |
| 33 | `a3d774277e9a21c2ec0868ed354436ffb5ab45db2309a6daea41a9758050462e` |
| 117 | `fe2de4a94ff284ae35f9f3bfb15b9488efbebf94a996b270069782e265140b0a` |
| 125 | `4b74a9d23a92248a2dd4989be419e4f1220c5dd8852060ec3e6b51e498a44191` |
