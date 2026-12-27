#!/bin/bash
# bake3.sh SIZE SAMPLES [name]   Lights him, a few quarters at a time, each time in a fresh Blender so the memory is given back. Stopped halfway? Run it again, it goes on where it was
export CYCLES_CONCURRENT_STATES_MAX=1048576   # a quarter of the working space Blender would take: half the memory, and the screen stays smooth
cd "$(dirname "$0")"; D=../${HIM:-him3}; L=$D/lit${DESK:+-desk}${ONLY:+-$ONLY}.blend
[ $L -nt $D/ready.blend ] || nice -n 10 ./run.sh bake3.py $1 0 $3 || exit 1
for i in $(seq 40); do R=$(T=4 nice -n 10 ./run.sh bake3.py "$@"); echo "$R" | grep -E "READY|BAKED|GRAIN|Error|line"; echo "$R" | grep -q "^MORE" || break; sleep ${REST:-3}; done
echo "$R" | grep -q "^GRAIN DONE" || { echo "NOT FINISHED"; exit 1; }
