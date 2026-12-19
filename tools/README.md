# Art pipeline (Blender, headless)

Needs `pip install bpy pillow` (Blender 5.x as a Python module; Cycles on CPU).

- Sprites: `python3 chars.py -- crew.json` (or `npc.json`) renders raw sprites to `/home/claude/gz-assets/spr/raw`, then `python3 post.py` pixelates them into `/home/claude/gz-assets/spr`. Copy the results into `spr/`. Each entry in the JSON is one character: height, bulk, skin/top/pants colors, hair style (cap, shaggy, bob, pony, mohawk, buzz, white, hood, bald, short), extras (goggles, mask, seams, cyberarm, crutches, stump, bag, stetho, vest, coat, stripe, item: rifle/pistol/smg/pipe/deck) and poses (stand, punch, block, aim, crutch, down).
- Backdrops: `S=48 python3 scenes.py <bay|alley|street|counter|docks|roof>` (helpers in `bgkit.py`). Output is 320x180 with the feet line at y=160; a 1.8 m person is about 57 px.

## v5 pipeline (2x art, animation, portraits)
- Sprites: `python3 chars2.py -- crew2.json` (and `npc2.json`; `ONLY=dec,keys` limits it) renders every animation frame and portrait to `raw2/`, then `python3 post2.py` builds `spr/NAME_ANIM.png` strips (192 px square frames) and `por/NAME.png` portraits (128 px). Anims: stand, walk, punch, kick, aim, shoot, block, crutch, down; set per character with `"anims"` and `"portrait": true`.
- Backdrops: `S=40 python3 scenes.py NAME` (640x360, feet line y=320) or `V=day|rain|fire S=40 python3 scenes.py bay|alley|street`. `RS=1` and `OUTDIR` for other sizes and folders.

## v7: Aseprite pass (Dec 18, 2026)
Aseprite runs on Aiden's PC through the `aseprite` connector; the shared folder is `Documents\Ground Zero Art` (`work\` for PNGs passed back and forth, `src\` for .aseprite sources, also copied to `art/` here).
- Dec is done: `tools/px/dec_build.py` renders headless body frames with real proportions (Char attributes hipU/shU/wU/hdU/waistW; Dec 20.5/35.5/22.5/41.5/6.6, bulk 1.3, extras traps+belt+tattoos), then the 11x12 hand-pixeled head goes on its own `head` layer in `art/dec_body.aseprite` (tags stand/walk/punch/kick/block/down). Strips are exported per tag from Aseprite.
- Portrait: `tools/px/por_dec.py` builds the 64x64 base, hand touch-ups live on the `touchup` layer of `art/por_dec.aseprite`; exported at 2x to por/dec.png.
- Next: the rest of the cast still uses the old chibi head (12 px). Give each the same treatment (proportions + hand head + 64px portrait) so they match Dec.

## v8 (Dec 18, 2026): whole cast at 1.56x
`tools/px/v8_build.py` holds the CAST table (height px, bulk, skin, clothes, hair, head style, face, head extras, body extras, anims) and writes `NAME_body.png` + `NAME_head.png` sheets plus `meta.json` (tags). On Aiden's PC, the Aseprite Lua step turns each pair into `src/v8/NAME.aseprite` and exports per-tag strips; those strips go in `spr/`. `sprite.py` now adds form shading (lit left band, shadow right band, dithered seam) so big shapes don't go flat.
