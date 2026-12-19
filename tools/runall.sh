#!/bin/bash
cd /home/claude/blender
for n in "$@"; do S=${S:-40} python3 scenes.py $n 2>&1 | grep -E "Traceback|Error|render [0-9]" ; done
