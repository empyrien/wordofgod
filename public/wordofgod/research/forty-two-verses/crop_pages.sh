#!/bin/sh
# crop_pages.sh <written page> ...  : six overlapping crops per manuscript page (two columns by three bands).
# Build the renderer first on macOS: swiftc -O render.swift -o render
# PDF page = written page + 4, except that the scan carries written pages 62-63 before 56-61.
PDF=${PDF:-inba3-facsimile.pdf}
mkdir -p crops
for p in "$@"; do
  pdf=$((p + 4))
  if [ $p -ge 56 ] && [ $p -le 61 ]; then pdf=$((p + 6)); fi
  if [ $p -eq 62 ] || [ $p -eq 63 ]; then pdf=$((p - 2)); fi
  if [ $((pdf % 2)) -eq 0 ]; then R="0.61 0.87"; L="0.40 0.66"; else R="0.38 0.68"; L="0.12 0.42"; fi
  b=1
  for band in "0.00 0.33" "0.29 0.62" "0.58 0.91"; do
    set -- $band; y0=$1; y1=$2
    set -- $R; ./render "$PDF" $pdf "crops/p${p}_b${b}_right.png" 30 $1 $y0 $2 $y1 >/dev/null
    set -- $L; ./render "$PDF" $pdf "crops/p${p}_b${b}_left.png" 30 $1 $y0 $2 $y1 >/dev/null
    b=$((b + 1))
  done
done
