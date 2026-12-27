#!/bin/bash
# two queues, resumable: finished frames are skipped
H=$(cd "$(dirname "$0")" && pwd); cd /tmp; P=${BPY_PYTHON:-$H/../bpyenv/bin/python}; O=$H/frames; mkdir -p $O
go() { $P $H/tour.py $H/house.blend $O $1 $2 --size 648x1152 --spp 10 --exr 2>&1 | grep --line-buffered -E "FRAME|Error" >> $H/run.log; }
q1() { go full 0:9:1; go car 0:37:1; go inside 0:38:1; go full 31:41:1; go light 25:36:1; go mats 18:30:1; }
q2() { go blocks 5:16:1; go model 11:23:1; go walk 0:22:1; go entry 15:27:1; go pool 0:35:1; go inside 38:75:1; go dusk 0:21:1; }
q1 & q2 & wait; echo DONE >> $H/run.log
