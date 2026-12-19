# Art pipeline (Blender, headless)

Needs `pip install bpy pillow` (Blender 5.x as a Python module; Cycles on CPU).

- Sprites: `python3 chars.py -- crew.json` (or `npc.json`) renders raw sprites to `/home/claude/gz-assets/spr/raw`, then `python3 post.py` pixelates them into `/home/claude/gz-assets/spr`. Copy the results into `spr/`. Each entry in the JSON is one character: height, bulk, skin/top/pants colors, hair style (cap, shaggy, bob, pony, mohawk, buzz, white, hood, bald, short), extras (goggles, mask, seams, cyberarm, crutches, stump, bag, stetho, vest, coat, stripe, item: rifle/pistol/smg/pipe/deck) and poses (stand, punch, block, aim, crutch, down).
- Backdrops: `S=48 python3 scenes.py <bay|alley|street|counter|docks|roof>` (helpers in `bgkit.py`). Output is 320x180 with the feet line at y=160; a 1.8 m person is about 57 px.
