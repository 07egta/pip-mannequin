#!/bin/bash
# slice one STL with the shipped settings and check that its bodies stay apart in the toolpath:  slice.sh file.stl
cd "$(dirname "$0")"; n=$(basename "$1" .stl); prusa-slicer --export-gcode --load pla.ini --center 128,128 -o build/$n.gcode "$1" > build/$n.sl 2>&1; echo "== $n"; grep -A3 "stability" build/$n.sl | tail -1; grep -E "estimated printing time|filament used \[cm3\]" build/$n.gcode; python3 gcheck.py build/$n.gcode .05 ${2:-}
