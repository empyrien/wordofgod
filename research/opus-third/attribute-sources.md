# The fifteen-word sheets

The plan is [here](attribute-reading-plan.md). This supplements the trials. Each session sees only its own fifteen unlabelled pictures. They are repeated readings by one model. Some cursive words run together or over the preceding line. Preserve a partial reading when a crop obscures strokes. The control positions are fixed.

* **BE** and **BD** refer to the eve and day in [Miscellaneous B](https://bayanic.com/lib/scan/sacred/Point/Misc-b/MISCB105.jpg), respectively. Use the last three digits from the manifest, e.g. MISCB106.jpg for miscB106.jpg. The inventory of positions starts at one. The file also includes a comparison between two index records and one copy of the evening prayer.
* **IE** and **ID** refer to the corresponding series in [INBA 58](https://www.datocms-assets.com/74307/1659042403-inba_v058.pdf#page=66), saved as inba58.pdf.
* **A**, **N** and **C** are the affirmation prayer, the negation prayer and isolated words in the same hand in [MKI 4515](http://bluefin.live/wp-content/uploads/2024/08/MKI-34-Ae-Arabi-4515.pdf#page=41), saved as mki4515.pdf. C1 and C2 are the two readings forecast in [the earlier plan](number-or-enemy-plan.md). C3, C4, C5, C6, C7 and C8 supply comparison words, including the strokes in يدعو, عندك, بعد, وهبنا, اللهم and تنصرنه. C6 may have a conjunction.

Recreate by saving the sources in a directory and running in this folder, with new destination names.

```
python3 -B alpha.py PLATES sheets positions.csv
cmp positions.csv trial/edges/attributes.csv
```

The run uses Pillow 13.0.0, pypdfium2 5.13.0, PDFium 153.0.7999.0. Page numbers are PDF positions (one-based) or JPEG file numbers. Boxes are half-open in the displayed page orientation starting at the top left in PDF points or original JPEG pixels. No deskewing, thresholding or rewriting of the letters. Rendering is followed by cropping and enlargement. Differences in rendering libraries may change hashes. Neither the book scans nor their individual clips are redistributed.
