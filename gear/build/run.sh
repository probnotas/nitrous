#!/bin/bash
# run.sh script.py args...   runs one build script in its own Blender without a window
cd "$(dirname "$0")"; f=$1; shift
export CYCLES_CONCURRENT_STATES_MAX=${CYCLES_CONCURRENT_STATES_MAX:-1048576}   # keeps Blender small on an 8 GB Mac
nice -n 10 /Applications/Blender.app/Contents/MacOS/Blender -b -t ${T:-0} --disable-autoexec --python "$f" -- "$@" 2>&1 < /dev/null | grep --line-buffered -E "Error|Traceback|line [0-9]|^[A-Z][A-Z ]{3,}[: ]"
