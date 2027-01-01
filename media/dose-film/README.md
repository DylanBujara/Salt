# Dose film

The tray slides out of the pack, one tab is pushed through the foil, drops into the bottle and dissolves. 192 frames (8 seconds), loops. `pop.py` is the film; `scene.py` holds the bottle, water, tab and lights it is built on (and the earlier film).

Frames 85 to 148 have a still camera, so every third frame is enough there.

```bash
python3 pop.py frames 1 84 1 22 720
python3 pop.py frames 85 148 3 22 720
python3 pop.py frames 149 192 1 22 720
bash encode.sh frames
```
