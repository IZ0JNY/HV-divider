#!/bin/bash
# usage: tools/check.sh DIR NAME  -> DRC summary + PNG preview in /tmp
set -e
D=$1; N=$2
/usr/bin/python3 - "$D/$N.kicad_pcb" <<'PY'
import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); pcbnew.WriteDRCReport(b,"/tmp/drc_%s.rpt"%b.GetFileName().split('/')[-1],pcbnew.EDA_UNITS_MILLIMETRES,True)
PY
R=/tmp/drc_$N.kicad_pcb.rpt
grep -E '^\[|^\*\* Found' $R | sort | uniq -c | sort -rn
kicad-cli pcb export svg --layers F.Cu,B.Cu,F.SilkS,Edge.Cuts --exclude-drawing-sheet --page-size-mode 2 -o /tmp/$N.svg $D/$N.kicad_pcb >/dev/null
node /tmp/svg2png.js /tmp/$N.svg /tmp/$N.png 1800
