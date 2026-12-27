#!/bin/bash
# all.sh   makes every picture of the opening again, one after the other (about 25 minutes on this Mac), into raw/. pack.py then makes the files for the page out of them
cd "$(dirname "$0")"; export STATES=${STATES:-2097152}
S="tubes+key+sign"
case "${1:-all}" in
all) for p in station hall passage tall; do "$0" $p; done;;
station) ./run.sh station.py raw/station 2560 96 wide $S; ./run.sh station.py raw/station-small 640 64 wide $S tubes;;
hall) for h in full dull; do ./run.sh hall.py raw/hall 2304 88 wide $h 4.9; done; ./run.sh hall.py raw/hall 2304 16 wide relief 4.9;;
passage) ./run.sh passage.py raw/passage 2048 88 dull left floor lid; ./run.sh passage.py raw/passage 2048 16 relief left floor;;
tall) ./run.sh station.py raw/station-tall 960 96 tall $S; ./run.sh station.py raw/station-tall-small 240 64 tall $S tubes; for h in full dull; do ./run.sh hall.py raw/hall-tall 960 88 tall $h 5.4; done; ./run.sh hall.py raw/hall-tall 960 16 tall relief 5.4;;
esac
