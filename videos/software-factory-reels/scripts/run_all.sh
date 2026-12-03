#!/bin/zsh
# build graphics -> audio -> preview + FCPXML -> sheets, per reel. Usage: scripts/run_all.sh [reel ...]
cd "${0:A:h}/.."; PY=~/.cache/fast-rpn/venv/bin/python
R=(${@:-prs notthis sandbox tokens}); [[ $# -eq 0 ]] && R=(prs notthis sandbox tokens); for r in $R; do
  $PY scripts/build.py $r all && $PY scripts/audio.py $r && $PY scripts/finish.py $r all && $PY scripts/stills.py $r || { echo "FAILED $r"; exit 1; }
done
echo ALL DONE
