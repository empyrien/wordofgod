"""Produce the text-reviewed shortlist from coordinate CSV without reprinting any text."""
from pathlib import Path
import csv,sys

# The general lexical census retains numerous metaphorical and administrative cases.
# This shortlist records some explicit instructions and genuinely editorial annotations.
NOTES = {
    'BB00044.1':'starting heading, separately written words at the head',
    'BB00334.1':'marginal name stated at opening',
    'BB00005.1568':'central text has different genres in a named invocation design',
    'BB00002.579':'line above a line, symbolic/ambiguous',
    'BB00002.1839':'line above a line, symbolic/ambiguous',
    'BB00002.1852':'line above a line, symbolic/ambiguous',
    'BB00002.1885':'line above a line, symbolic/ambiguous',
    'BB00002.1910':'writing above the center of the line, symbolic/ambiguous',
    'BB00002.1959':'line above a line, symbolic/ambiguous',
    'BB00001.1098':'instruction to write nineteen letters in circles',
    'BB00046.10':'discussion of the five lines of a pentagon',
    'BB00047.59':'hidden points and visible letters said to have been shown in the circle',
    'BB00090.18':'figure engraved on the seal of Solomon',
    'BH00197.19':'enclosed circle; first two lines and central prayer of haykal',
    'BH00197.33':'enclosed circle sent with two written communications',
    'BH00831.15':'first-line verse and second-line names, recitation instruction',
    'BH00902.12':'older Tablet copied at head of current letter',
    'BH00407.21':'separate sheets for revealed verses',
    'BH00426.14':'first-line textual reference',
    'BH01015.4':'copy of beginning written separately and enclosed with booklet',
    'BH00116.22':'short passage written separately',
    'BH01201.5':'separate sheet with revealed words sent',
    'BH00045.53':'Tablet present in letter and separately on a sheet',
    'BH00048.21':'two verses mentioned in margin of prior letter',
    'BH00093.21':'separately written list of names missing from envelope',
    'BH00113.21':'line reference to a hidden-words passage',
    'BH00113.39':'line reference to a hidden-words passage',
    'BH00113.51':'line reference to a ruby-tablet passage',
    'BH01794.13':'separate letter for each person, unrealized intention',
    'BH03223.6':'material written on separate sheet',
    'BH01145.9':'prayer copied into letter and separately',
    'BH01653.7':'editor describes words from margin inserted between brackets, original reading different',
    'BH00052.65':'editor describes words from margin inserted between brackets, original reading different',
    'BH05258.2':'editor describes erased bracketed phrase',
    'BH08276.5':'editor describes words erased in original Tablet',
    'BH08566.2':'editor describes unreadable bracketed words',
    'BH05209.4':'editor describes absent phrase',
    'BH07624.3':'editor describes absent bracketed phrase',
    'AB02054.1':'margin of received letter',
    'AB00948.3':'following letter embedded below',
    'AB02195.2':'requested prayer follows below',
    'AB00989.6':'square seal ordered in beautiful script',
    'AB02442.1':'administrative table of names, times and meeting places',
    'AB01586.5':'writing in lower part of father’s letter',
    'AB00027.3':'names signed below',
    'AB01688.3':'own-hand prayer below letter',
    'AB05860.1':'letter appended below prior correspondence',
    'AB09643.1':'line reference to a ruby-tablet passage',
    'AB09643.2':'line reference to a hidden-words passage',
    'AB09643.3':'line reference to a hidden-words passage',
    'AB11780.1':'short line in margin of father’s letter',
    'AB11909.1':'letter appended below another letter',
}

def run(path):
    src=list(csv.DictReader((path/'heading-coordinates.csv').open(encoding='utf8')))
    found=set()
    with (path/'heading-reviewed.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['panel','work','start','screen','cue','assessment'])
        for r in src:
            h=r['work']; p=r['start'].split(':')[1].split('.')[0]
            key=h+'.'+p
            assessment=NOTES.get(key)
            if h=='BB00003' and r['screen']=='editor_phrase' and r['cue']=='4':
                assessment='explicit marker for marginal material, repeated through work'
            if r['screen']=='editor_phrase' and r['cue'] in ('66','67','68','69','70','71'):
                assessment=assessment or 'explicit bracket or parenthesis phrase, editorial candidate'
            if not assessment:continue
            # Candidate coordinates are preserved rather than selecting the desired word from unknown images.
            label=(h,r['start'],assessment)
            if label in found:continue
            found.add(label)
            w.writerow([r['panel'],h,r['start'],r['screen'],r['cue'],assessment])
if __name__=='__main__':run(Path(sys.argv[1]))
