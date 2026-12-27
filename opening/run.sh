#!/bin/bash
# run.sh script.py args...   runs one script in its own Blender without a window. Low priority, few threads and a small working space: this Mac has 8 GB
export CYCLES_CONCURRENT_STATES_MAX=${STATES:-1048576}
cd "$(dirname "$0")"; f=$1; shift
nice -n 12 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t ${T:-4} --disable-autoexec --python "$f" -- "$@" 2>&1 | grep -vE "^(Fra:|Saved|Blender |Read|$)|\| (Mem|Sample|Render)" | grep -E "Error|Traceback|line [0-9]|^[A-Z][A-Z ]{2,}[: ]|rror:"
