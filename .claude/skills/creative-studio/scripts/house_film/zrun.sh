#!/bin/bash
H=$(cd "$(dirname "$0")" && pwd); cd /tmp; P=${BPY_PYTHON:-$H/../bpyenv/bin/python}; O=$H/zframes; mkdir -p $O
go() { $P $H/tour.py $H/house.blend $O $1 $2 --size 648x1152 --spp 1 --exr --depth 2>&1 | grep --line-buffered -E "FRAME|Error" >> $H/zrun.log; }
(go car 0:37:1; go pool 0:35:1; go dusk 0:21:1) & (go inside 0:75:1; go full 0:9:1; go full 31:41:1; go light 25:36:1) & wait; echo DONE >> $H/zrun.log
