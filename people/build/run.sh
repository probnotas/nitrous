#!/bin/bash
# run.sh script.py args...   runs one build script in its own Blender window-less copy, showing only what matters
cd "$(dirname "$0")"; f=$1; shift
/Applications/Blender.app/Contents/MacOS/Blender -b -t ${T:-0} --disable-autoexec --python "$f" -- "$@" 2>&1 | grep -E "Error|Traceback|line [0-9]|^[A-Z][A-Z ]{3,}[: ]"
