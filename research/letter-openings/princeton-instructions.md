# Reading task: twelve groups of detached letters in Princeton 41

You are an independent reader. The manuscript is a long Arabic work in chapters. Each chapter opens with a heading, often in red, the invocation «بسم الله الرحمن الرحيم», a verse from the Qur'an's Sura of Joseph, and then a short group of detached letters like those that open some suras of the Qur'an. Find that group at the head of each chapter below and write down the letters the scribe wrote. No reading is offered. A group may be missing. Nobody needs a particular answer.

## Looking

Use the app's browser pane (`mcp__Claude_Browser__*` tools). Open your own tab once with `tabs_create` and pass its `tabId` in every call, because another reader uses the same browser. Do not download or save images, and open no other website.

1. Go to `https://figgy.princeton.edu/iiif/lookup/ark:/88435/m613n2720`. It is a list of 200 images. With `javascript_tool` read the address of image N (counted from 1): `JSON.parse(document.body.innerText).sequences[0].canvases[N-1].images[0].resource.service['@id']`. Read all the addresses you need at once.
2. Each image is an open spread with the right-hand page first. Any part can be enlarged by the address: `<address>/pct:<x>,<y>,<w>,<h>/<pixels wide>,/0/default.jpg`, with x, y, w and h in percent from the top-left corner. `/pct:50,0,50,100/1000,/0/default.jpg` is the right-hand page, `/pct:0,0,50,100/1000,/0/default.jpg` the left-hand page, `/pct:50,30,30,12/1400,/0/default.jpg` a band of two or three lines. Take a screenshot after each address loads.

The image numbers below are estimates and can be off by several images. Find the chapter by the words before and after the letters. Then enlarge the letters tightly, and decide from the enlargement.

## Judging the letters

Dots matter. A stroke or madda above the group is not a letter, and neither is a divider between verses. For the last letter, compare the same letter in ordinary words on the page: a final *ṣād* has a closed loop before its bowl, a final *sīn* has teeth or a flat stroke, and a final *mīm* can end in a long tail that looks like *rāʾ*. Do not decide from what the Qur'an has, or from what another chapter has.

Look only at these instructions and the photographs. Do not read other files and do not search the web.

## Output

One JSON file at the path you were given: `{"reader": "label", "places": [{"id": "q01", "letters": "ا ل م", "signs": "...", "where": "image 13, right page, line 4", "confidence": "high", "note": ""}]}`. Letters in order with spaces, `?` for one you cannot identify, empty if there are none, `"unread"` if you did not find the place. Every id once. Reply with a two-line summary.

## Places

- **q01**: near image 13. The words before end «وَ الشَّمْسَ وَ الْقَمَرَ رَأَيْتُهُمْ لِي سَاجِدِينَ». The words after begin «إِنَّا نحن قد أَريناه في الرّؤيا تلك»
- **q02**: near image 27. The words before end «لَتُنَبِّئَنَّهُمْ بِأَمْرِهِمْ هَذَا وَ هُمْ لَا يَشْعُرُونَ». The words after begin «اللّه قد أَنزل الكتاب فيه تبيان كلّ»
- **q03**: near image 29. The words before end «وَ جَاءُوا أَبَاهُمْ عِشَاءً يَبْكُونَ». The words after begin «ذَلِكَ الكِتَابُ لَا رَيْبَ فِيْهِ هُديً من»
- **q04**: near image 34. The words before end «دَرَاهِمَ مَعْدُودَةٍ وَ كَانُواْ فِيهِ مِنَ الزَّاهِدِينَ». The words after begin «اللّه الّذي لا إِله إِلَّا هو ذو»
- **q05**: near image 38. The words before end «رَبِّي أَحْسَنَ مَثْوَايَ إِنَّهُ لَا يُفْلِحُ الظَّالِمُونَ». The words after begin «اللّه قد أَنزل البيّنات في هذا الكتاب»
- **q06**: near image 44. The words before end «مِنْ قُبُلٍ فَصَدَقَتْ وَ هُوَ مِنَ الْكَاذِبِينَ». The words after begin «ذكر اللّه العليّ في السّرّ المسطّر حول»
- **q07**: near image 92. The words before end «مَا رَحِمَ رَبِّي إِنَّ رَبِّي غَفُورٌ رَحِيمٌ». The words after begin «قل إِنَّ اللهَ قد أَوْحَي إِلَي حجّته»
- **q08**: near image 113. The words before end «فَاللَّهُ خَيْرٌ حَافِظًا وَ هُوَ أَرْحَمُ الرَّاحِمِينَ». The words after begin «فَاتَّبِعْ لِمَا يُوحي إِليك من ربّك إِنِّي»
- **q09**: near image 137. The words before end «شَرٌّ مَكَانًا وَ اللَّهُ أَعْلَمُ بِمَا تَصِفُونَ». The words after begin «اللّه الّذي لا إِله إِلَّا هو البديع»
- **q10**: near image 161. The words before end «يَغْفِرُ اللَّهُ لَكُمْ وَ هُوَ أَرْحَمُ الرَّاحِمِينَ». The words after begin «يا أَهل الرّضوان اسمعوا ندآئي مِن هذا»
- **q11**: near image 169. The words before end «جَاءَ الْبَشِيرُ أَلْقَاهُ عَلَي وَجْهِهِ فَارْتَدَّ بَصِيرًا». The words after begin «يا أَيُّها المؤمنون إِنَّ اللهَ قد كتب»
- **q12**: near image 187. The words before end «الأَرض يَمُرُّونَ عَلَيْهَا وَ هُمْ عَنْهَا مُعْرِضُونَ». The words after begin «يا عباد الرّحمن استغفروا ربّكم الرّحمن الّذي»
