#!/bin/bash
# ./uni.sh <име> — атлас + модел + снимки (nash_atlas_<име>.py, nash_<име>.py)
cd "$(dirname "$0")"; mkdir -p out/$1
python3 nash_atlas_$1.py && timeout 400 blender -b --factory-startup --python nash_$1.py -- --render > out/$1/log.txt 2>&1; grep -E "^OK|Traceback|rror:|line" -A2 out/$1/log.txt | head -20
