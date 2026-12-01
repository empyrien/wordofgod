# Measuring the Báb’s circular talisman

The Báb’s tablet prescribes 19 equal divisions, a graphical Greatest Name repeated 19 times in the third ring from the outside, and the letters of the basmala separated in the fifth ring. Denis MacEoin published a provisional translation. The same book reproduces a print incorporating the Báb’s handwriting, given by Ṣubḥ-i-Azal to E. G. Browne in 1896. The shelf identification is Browne Oriental Collection, Folder 3, item B.6, Cambridge University Library. The attribution of the calligraphy comes from the caption and catalogue history. The image measured here is a printed reproduction. [Tablet, Appendix III, p. 101](https://bahai-library.com/pdf/m/maceoin_rituals_babism_bahaism_ch-2_larger.pdf#page=50) · [Photograph, fig. 4, p. 22](https://bahai-library.com/pdf/m/maceoin_rituals_babism_bahaism_ch-2_larger.pdf#page=18) · [Stephen Lambden’s identification of the motif and collection](https://hurqalya.ucmerced.edu/node/2621/)

## Results

- A radial-line count found **19 sectors** with estimated angular widths of **18.3–19.4°**. The design target is 360° / 19, or 18.95°. Paper distortion, hand ruling, book reproduction and the chosen centre all affect measurements.
- Inspecting the third ring cell by cell in an unwrapped image showed **one star-flanked group in each of the 19 sectors**. The individual pen strokes vary. Lambden identifies this recurrent group as the graphical Greatest Name. This check counted whole groups and used the published identification.
- The outer text fixes a starting point and direction independently of the lettering test. The sector near twelve o’clock begins the Qur’anic Throne Verse with Allāh. The next two in counterclockwise order continue the verse. In the fifth ring, the predicted forms read in that order are those of **بسم الله الرحمن الرحيم** (3 + 4 + 6 + 6 written letters). The three plain alifs occupy positions 4, 8 and 14. Four lāms occupy positions 5, 6, 9 and 15. The other forms are visually compatible with the formula. Some dots are faint. The prediction was known during inspection, so the whole-formula result is a guided reading. The CSV labels the expected forms as predictions.
- The English translation of the instructions enables a reader to test these particular features of the physical design. The test supports this prescribed circular layout on this artifact. It supplies no general inference about page geometry elsewhere.

## Reproduction

The PDF checksum (SHA-256) is `523428855c2408d15f09d12431c6648f7a597ba3c13d410d7063ef423b340f32`. Download the linked chapter PDF and render **PDF page 18** at 220 dpi, for a 1238 × 1964 pixel page. With Poppler, Python, NumPy and Pillow installed, run these commands from this directory.

```sh
pdftoppm -f 18 -l 18 -singlefile -r 220 -png chapter.pdf figure4
python3 measure_circle.py figure4.png --csv sectors.csv --montage reading-order.png
```

The program samples 230 radii along rays spaced 0.1° apart. Ink within 0.8° either side of a ray contributes toward its coverage. Nearby high-coverage rays are grouped into one divider. The count is free to vary. The centre and thresholds were developed while inspecting this scan. A sensitivity check uses three centres and requires ink across 60%, 65%, or 70% of the radial band. All nine combinations gave 19. The montage orders the extracted cells using the outer-ring reading direction.


## The central square

MacEoin’s translation gives a second instruction. A square in the middle is to bear the written shape 1114 in every compartment, accompanied by additional points. The source draws attention to the figure’s shape. It gives no row sum. [Tablet, Appendix III, p. 104](https://bahai-library.com/pdf/m/maceoin_rituals_babism_bahaism_ch-2_larger.pdf#page=53)

I inspected a fresh rendering of Fig. 4 and rectified the four outer corners of the grid. **Eight long rulings in either direction enclose 7 × 7 = 49 cells.** The orientation here follows the printed page. On the fixed sample of four corners and the center, the upper-left and lower-right cells clearly show the repeated motif, with three uprights and a distinctive rightmost stroke. The upper-right and center cells show the general outline with intersecting strokes. The lower-left cell is too heavily marked for a confident individual reading. The dots and other marks surrounding the motif vary. These observations support the prescribed construction, while an independent 49-cell transcription remains unavailable from this check. [Fig. 4, printed p. 22](https://bahai-library.com/pdf/m/maceoin_rituals_babism_bahaism_ch-2_larger.pdf#page=18)

If the principal symbol in each cell is assigned the decimal value 1,114, **any seven cells** total 7,798. This follows immediately from the constant entries, including for every row, column and main diagonal. It gives no further evidence of a magic-square arrangement or a concealed message. A test of a normal magic square would require a layout of distinct entries.

To repeat the measurement and inspect the five fixed cells, use the same PDF and run the following in this directory.

```sh
pdftoppm -f 18 -l 18 -singlefile -r 460 -png chapter.pdf grid-page
python3 measure_grid.py grid-page.png --montage five-cells.png
```

The script projects the grid onto a 701 × 701 pixel field, with a 5% margin around the four measured corners, and finds long ruled lines by ink coverage. Thresholds 125 and 130 on a 0–255 grayscale both find eight rulings per direction. At 135 the detector also picks up a band of writing as a ninth horizontal line. The photograph and the two darker thresholds distinguish the eight actual rules.
