#!/bin/zsh
# both reels: inserts -> cut -> faces -> render -> audio -> preview + FCPXML -> stills -> DTD check
set -e; V=~/.cache/fast-rpn/venv/bin/python; G=~/Movies/FCP/sf-0049-0050; DTD=~/.cache/fast-rpn/FCPXMLv1_14.dtd
cd "${0:A:h}"
[[ -n $SCREENS ]] && $V screens.py ${=SCREENS}
$V cut.py; $V faces.py
for r in ${=REELS:-a b}; do
  echo "== $(date +%T) $r render"; $V build.py $r all
  $V build.py $r cheat; cp ../renders/$r/cheat_sheet.png $G/sf_part6_cheat_sheet.png
  echo "== $(date +%T) $r audio"; $V audio.py $r
  echo "== $(date +%T) $r finish"; $V finish.py $r all
  cp ../renders/$r/sf_part6_${r}_preview.mp4 $G/sf_part6_${r}_preview.mp4
  $V stills.py $r 1.0 4.0 8.0 14.0 20.0 30.0 40.0 50.0
  xmllint --noout --dtdvalid $DTD $G/sf_part6_$r.fcpxml && echo "DTD OK $r"
done
echo "== $(date +%T) done"
