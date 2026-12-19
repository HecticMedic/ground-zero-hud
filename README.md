# ground-zero-hud

A small pixel-art game screen engine for a solo tabletop game played in chat. No personal data lives here, only drawing code.

```html
<div id="gz"></div>
<script src="https://cdn.jsdelivr.net/gh/HecticMedic/ground-zero-hud@COMMIT/engine.js"></script>
<script>GZ.render(document.getElementById('gz'), {
  title: "Alley behind 31", right: "Round 2",
  scene: { place, sky: "night|dusk|day|dawn", set: "street|dock|roof|interior|bay|counter", weather: "none|rain|fog|cold", seed, props: [...] },
  bars: { hp: [59,65], sp: [11,11], hum: [66,66] },
  order: [{ n: "Keys", i: 15, now: true }, { n: "Blonde", i: 7, foe: true }],
  chips: ["LUCK 4", "Radio ON"],
  pages: [{ who: "", text: "...", roll: "Karate 25 vs 12, hit" }, { who: "Keys", text: "..." }], ask: "What do you do?",
  choices: ["...", "..."]
})</script>
```

Speaker portrait: `who` (Dec, Keys, Rina, Mateo, Rooster, Nico, Dell, Abbess, Sayer) or `face: {skin,hair,style,top,bg}`.

People presets for `person.who`: dec, keys, rina, mateo, rooster, nico, dell, abbess, sayer, kid, gen. Effects: flash {x,y}, hit {x,y}, water_tower {x}. Any prop with `front: true` draws in front of people.

Props: lamp {x, off}, truck {x}, van {x}, shed {x,w,h,burnt}, barrel {x}, fire {x,y,w}, smoke {x,y,w}, heli {x,y}, person {x, who: dec|keys|gen, c:{H,J,L}, big, kid, down}. Canvas is 160x96, ground at y 86.

v3: the text box takes `pages` (tap the box or Next to advance; speaker portrait and roll per page; `ask` shows on the last page). `who`/`text`/`roll` still work for a single page.

## v4: image mode (Blender art)
Set `scene.bg` to a backdrop name and the screen switches to a 320x180 canvas that draws `bg/NAME.png`, then sprites, then effects.

- Backdrops (`bg/`): bay, alley, street, counter, docks, roof. Feet line `scene.feet` (default 160).
- Sprites (`spr/NAME_POSE.png`, 96x96, feet at row 90, centered at x 48): add `{t:"p", s:"dec_punch", x:160, flip:false, z:0, hit:false}`. `x` is where the feet go; `flip` faces left; `z` moves a sprite down (closer) and draws it later; `hit` flashes the sprite white; `sc` scales it (1 = normal).
  - Crew: dec (stand, punch, block, down), keys / mateo / rooster / nico (stand, aim, down), rina (crutch, down; she has no `_stand`, use `rina_crutch`).
  - Kit: ganger, ganger2, masked, suit, guard, thug, borg, worker, firefighter, medic, elder, cop, civilian, runner, kid, dell, abbess, sayer (stand, down, plus punch or aim where it fits; see `spr/`).
- Effects: fire {x,y,w}, smoke {x,y,w}, flash {x,y}, hit {x,y}, glow {x,y,r,c}, light {c,a,blink} (whole-screen tint, e.g. a siren), `scene.weather: "rain"`, `scene.tint: [color, alpha]`.

- Speaker portraits in the text box are drawn in code (not Blender), keyed by `who` (dec, keys, rina, mateo, rooster, nico, dell, abbess, sayer) or a custom `face`.


## v5: 2x art, sprite strips, animation, portraits, sound
Everything below is additive; old data keeps working (non-image scenes, 96 px single-frame sprites).

- **640x360 backdrops.** In image mode the canvas is 640x360 device pixels, but ALL data coordinates stay in the same 320x180 logical space (x 0..320, feet line `scene.feet` default 160). Draw `bg/NAME.png` at 640x360 (a 320x180 one still works, it is just scaled up). Effects (rain, flash, fire, smoke, glow, light, tint) are drawn in logical coordinates and look crisp at 2x.
- **Sprite strips.** `spr/NAME_POSE.png` may be a horizontal strip of N square frames. Frame size = image height (192 for new art, 96 for old); frame count = width / height. Every frame is drawn as 96x96 logical with feet at row 90 and center x 48, so a 192 px frame is drawn at half scale. A plain 96x96 file is just a 1-frame strip.
- **Playback.** Poses `stand`, `crutch`, `idle` loop at 3 fps and `walk` loops at 8 fps. Every other pose (punch, kick, aim, shoot, block, hit, down...) plays once at 10 fps and holds its last frame. Playback restarts whenever the text-box page changes, so a punch replays when you tap to the next page. Per-sprite overrides: `fps`, `loop` (true/false), `frame` (force a fixed frame index).
- **Movement.** `move:{to:200,secs:1}` slides the sprite from `x` to `to` once (restarts on page change). With `walkWith:"dec_walk"` that file is drawn while moving and `s` is drawn once it arrives: `{t:"p", s:"dec_stand", x:100, move:{to:200,secs:1}, walkWith:"dec_walk"}`. `flip`, `z`, `sc`, `hit` work as before.
- **Page props.** A page may carry `props` which replaces `scene.props` while that page is shown. A page without `props` keeps the previous page's props (going Back restores the right ones). One turn can show a short sequence.
- **Portraits.** For a page, `por` (or else `who`, lowercased) first tries `por/NAME.png` (128x128, drawn pixelated into the portrait slot). If it fails to load, the code-drawn face (`LOOKS` or a custom `face`) is used. A page with a custom `face` and no `por` keeps its custom face.
- **Sound** (WebAudio, synthesized, no audio files). A `SOUND OFF/ON` button sits in the top row (44 px target). Default off; the choice is saved in localStorage (`gz_sound`). The AudioContext is only created/resumed inside a tap, as iOS requires, so if the saved choice is ON the first tap in the widget wakes it. Master gain is about 0.35 with a compressor.
  - `page.sfx`: a name or an array of names, played when that page is shown (only if sound is ON and running). Names: `punch`, `kick`, `shot`, `smg` (3 rapid shots), `horn` (air horn), `radio`, `hit`, `door`, `glass`, `siren`, `beep`. Choice buttons play a soft `beep` when sound is on.
  - `scene.ambient`: `"rain"`, `"fire"`, `"city"` or `"hum"`; a loop that starts when sound is on and stops when it is turned off.
- Nothing throws if images fail to load or `window.sendPrompt` is missing. `GZ._sfx` exposes `play`, `names`, `AU` for testing.


## v5 reference (current)
- Backdrops (`scene.bg`, 640x360 art, data in 320x180 logical coords, floor at y=160): bay, alley, street, counter, docks, roof, okoro, kess, pumphouse, terminal, market, achebe; plus `bay_day`, `bay_rain`, `bay_fire`, `alley_day`, `alley_rain`, `alley_fire`, `street_day`, `street_rain`, `street_fire`. The `_rain` art has wet floors but no streaks, so add `weather:"rain"` for falling rain.
- Sprite strips (`spr/NAME_ANIM.png`, 192 px square frames, drawn 96x96 logical):
  - dec: stand, walk, punch, kick, block, down
  - keys: stand, walk, aim, down
  - mateo, rooster, nico: stand, walk, aim, shoot, down
  - rina: crutch, down (no walk)
  - dell, abbess, sayer: stand, walk, plus punch or aim/shoot, down
  - NPC kit (ganger, ganger2, masked, suit, guard, thug, borg, worker, firefighter, medic, elder, cop, civilian, runner, kid): stand, down, plus punch or aim+shoot
  - stand/crutch/walk loop; aim and block are single frames; punch, kick, shoot, down play once and replay when the page's props change.
- Portraits (`por/`): dec, keys, rina, mateo, rooster, nico, dell, abbess, sayer. Other speakers use the code-drawn face (`face` or the built-in looks), or none.


## Art style v6 (current, Dec 18, 2026): one 320x180 pixel grid
- Backdrops: the Blender renders cropped closer (x 64-576, y 64-352 of the 640x360 render), cut to 320x180 with a 40-color palette (no dither), then doubled to 640x360 with no smoothing, so every backdrop pixel is 2 screen pixels. Floor/feet line stays at logical y=160.
- Characters: built in code by `tools/px/humanoid.py` (pose-driven body from round shapes, shading lit from the top-left, 4 tones per material, inner and outer outlines) and listed in `tools/px/castall.py`. Strips are 96x96 frames with the sprite at 1:1 (one sprite pixel = one logical pixel), feet (outline) at row 91. Engine 6.0 sizes the canvas so each logical pixel is a whole number of device pixels and rounds sprite positions. Run `python3 tools/px/castall.py` to rebuild everything into out/spr and out/por.
- Heights (outline included, about +4 px): Dec 46 px and the widest by far (bulk 1.25) (6'6"), Sayer 44, Mateo 42, Rooster 41, Dell 40, Rina 39, Nico 38, Keys and the Abbess 37, kid 30.
- Anims: dec stand/walk/punch/kick/block/down; keys stand/walk/aim/shoot/down; rina crutch/down; mateo, rooster, nico, dell stand/walk/aim/shoot/down; abbess, sayer stand/walk/punch/down; NPC kit (ganger, thug, borg, worker, firefighter, medic, elder, civilian, runner, kid) stand/punch/down; (ganger2, masked, suit, guard, cop) stand/aim/shoot/down.
- Portraits: 21x21 pixel busts scaled 6x into 128x128, for dec, keys, rina, mateo, rooster, nico, dell, abbess, sayer.
- To add someone: add a line to CAST in castall.py (height, bulk, skin, top, sleeves, pants, hair palette, style cap/bob/mohawk/ponytail/short/bald/hood, extras), rerun it, copy the files in, commit, bump the pin.

- Master palette (Dec 18, 2026): every backdrop, sprite and portrait is remapped to the 48-color cyberpunk palette in `tools/px/palette.py` (nearest color in Lab space). castall.py does it automatically; for new backdrops, run `remap()` on the 320x180 image before doubling.

## Art v8 (Dec 18, 2026): bigger cast, one style
- Every character redrawn about 1.56x bigger in the same 96x96 frames (feet at row 90, 1 sprite px = 1 logical px). Real heights at ~0.92 px per inch: Dec 72 px (6'6"), Sayer and the borg ~71-72, Mateo 65, Rooster 64, Nico and Dell 62, Keys and the Abbess 58, Rina 59, the kid 48. No engine change.
- Same proportions for everyone (Dec's v7 skeleton) and hand-pixeled heads from one shared kit (`tools/px/heads.py`: face shapes, hairstyles, caps, hoods, helmet, beards, stubble, goggles, glasses, masks).
- Built in Aseprite: each character is `art/v8/NAME.aseprite` (layers body + head, tags per animation). Rebuild with `python3 tools/px/v8_build.py` (ONLY=dec,keys to limit).
- Portraits: only Dec's is the new 64x64 style so far.
- v8.1 detail pass: neon rim light on each figure's back edge, outlines tinted by what they wrap, knee/elbow creases, cuffs, knuckles, boot soles and laces, zips and collars, belt buckles, cargo pockets (Dec), denim stitching, bare-arm muscle lines, Dec's chrome forearm seams and traditional tattoos, tank straps and neckline.
- Dec is hand-built (Dec 18, 2026): `tools/hand/dec_rig.py` holds his hand-drawn parts (arms, forearms, fists, thighs, shins, boots, torso, tank, traps, head) with per-muscle volume shading, posed at the shoulder, elbow, hip and knee for every frame; Aseprite source `art/hand/dec_anim.aseprite`. Next: the same for Keys, Rina, Mateo, Rooster, Nico.
- Main cast hand-rigged (Dec 18, 2026): Dec, Keys, Rina, Mateo, Rooster, Nico come from `tools/hand/` (Dec's hand-drawn parts in `rig.py`; `hcast.py` scales them per person with cloth vs muscle shading; `build_cast.py` poses them). Dec slimmed back to huge-but-human; red 31 stencil on his cap (sprite and portrait). Aseprite sources in `art/hand/`.
- Chunkdown pass (Dec 18, 2026, Aiden picked a Huntdown-style direction over The Last Night): `tools/hand/grade.py` hue-shifts every sprite (shadows lean purple and get richer, highlights lean warm), near-black outlines on the hand cast, bigger fists and boots, taller mohawk, and hand-drawn smear frames on Dec's punch and kick (punch and kick are now 4 frames each).
- Own builds (Dec 18, 2026, Aiden: "everyone has the same body"): `tools/hand/hcast2.py` builds Keys, Rina, Mateo, Rooster and Nico from per-person measurements (shoulder/chest/waist/hip widths, arm and leg thickness, limb length, slump, stance) instead of scaling Dec. Keys small with a slouch, Rina scrawny, Mateo lean in a tactical vest, Rooster stocky with a gut and a wallet chain, Nico lanky with the bag strap. Dec keeps his own rig (`rig.py`).
- Portraits (Dec 18, 2026): all nine are 64x64 hand-shaped busts shown at 2x (128). Dec's from `art/por_dec.aseprite` (red 31 on the cap); the other eight from `tools/hand/portrait.py` + `build_portraits.py` (volume-shaded faces, hair, clothes, signature details), Aseprite sources in `art/por/`.


## Art v9 (Dec 19, 2026): high-detail look, double-size characters, smoother moves
The new direction (dark, detailed pixel art; Aiden's references were Blasphemous and The Last Night). Characters are 192 px frames (shown at half scale, so one sprite pixel is one screen pixel); backdrops stay on the 320x180 grid, doubled.

- **Cast (`spr/NAME_MOVE.png`, 192 px frames, feet at row 181):** dec, keys (combat bodysuit, goggles down), keys_home (hoodie and shorts, for the Station), rina, mateo, rooster, nico, agnes, dell, and rolled enemies ganger1-3, soldier1-3, suit1-3, borg1-3, saint1-3. Heights: Dec 77 px (6'6"), Mateo 69, Rooster 67, Nico and Dell 66, Rina 62, Keys and Agnes 61.
- **Moves, the same set for everyone:** stand, walk, punch, kick, block, hit, down, pistol_aim, pistol_shoot, rifle_aim, rifle_shoot, shotgun_aim, shotgun_shoot, sword_guard, sword_slash, throw. Rina has no walk or kick. Example: `{t:"p", s:"mateo_rifle_shoot", x:150}`.
- **Old names still work** and now show the new art: `X_aim` / `X_shoot` (keys, nico, dec, agnes pistol; mateo rifle; rooster, dell shotgun), `rina_crutch`, and the old kit names ganger (=ganger1), ganger2, masked (=saint1), suit (=suit1), guard (=soldier1), thug (=ganger3), borg (=borg1), cop (=soldier2). Still in the OLD style (no new art yet): abbess, sayer, worker, firefighter, medic, elder, civilian, runner, kid.
- **Backdrops (`scene.bg`):** station (Station 31 front, hose tower), kitchen (Station 31 kitchen), okoro, dell (Dell's Counter), docks (container homes), agnes (Agnes's office). Feet line 160 as before. Older backdrops are unchanged and in the old style.
- **Portraits (`por/`):** dec, keys, rina, mateo, rooster, nico, agnes, dell, plus a basic one per rolled enemy (ganger1 ... saint3).
- **Engine changes:** 192 px frames sit with feet at row 181. They play faster so the in-between frames read as motion: stand 6 fps, walk 12, one-shot moves 12; aim and sword_guard loop at 5 (a slow breathing sway). Sprites are tinted by the room's light so they sit in the backdrop: each new backdrop has a default tint, `scene.amb:"#rrggbb"` overrides it, `scene.amb:false` turns it off. Old 96 px sprites behave exactly as before.
- **Sources:** `tools/hd/` (Python, no Aseprite needed). `rig2.py` shading core, `rigx.py` / `rigx2.py` the shared rig and move list at 1x / 2x, `heads2.py` double-size heads, `gen.py` Agnes, Dell and the enemy roller, `portrait.py`, `kit.py` + `bg_*.py` backdrops. Rebuild a character: `mkdir -p out2 && python3 rigx2.py dec`; the NPCs: `GZ_2X=1 python3 gen.py full`. These do not use the 48-color master palette.

### v9.1 (Dec 19, 2026): phone fixes
- **Phone zoom.** When the scene is shown narrower than 480 px (a phone), the view zooms in on the people: up to 2x when they stand within about 68 px of each other (2-3 people), about 1.3x within about 148 px (4 people), no zoom when they are spread wider. So for a phone, stage the people who matter close together. `scene.zoom:false` turns it off, `scene.zoom:1.5` forces a zoom anywhere, `scene.cam:160` sets the centre x. The canvas is now drawn at the screen's real pixel size.
- **Backdrop per page.** A page may carry `bg:"kitchen"` (and optionally `amb`) to switch the backdrop from that page on, the same way page `props` work.
- **Sound button** moved from the top-right corner to the Back / Next row, because the chat app puts its own button over that corner.
- **Portraits** (`por/`) are now cut straight from the double-size sprites (`tools/hd/por2.py`), so the face in the text box matches the figure on screen: every v9 character has one (`por:"ganger1"` etc.; `keys_home` too).

### v9.2 (Dec 19, 2026): everyone in the new look, injuries, real knockdowns
- **Cast, all v9 now (36 characters):** dec, keys, keys_home, rina, mateo, rooster, nico, agnes (= `abbess`, same person), dell, sayer, lowell (Iyer's big man), oscar (Suit Shoes), brandauer, iyer, kid, firefighter, medic, worker, civilian, elder, runner, and the rolled ganger1-3, soldier1-3, suit1-3, borg1-3, saint1-3. Old kit names ganger, masked, suit, guard, thug, borg, cop still work. Brandauer's look (gray hair, long dark coat) is invented; nothing was on record.
- **Injured versions:** `NAME_hurt` (standing wounded: hunched, hand pressed to a bleeding side, dressing on the arm; loops) and `NAME_limp` (wounded walk; loops). Rina has `hurt` but no `limp`.
- **Knockdown:** `NAME_down` is now 7 frames: hit, topple backwards in three steps, land flat with a small bounce. Plays once and holds.
- **Rina:** `rina_walk` is a crutch walk (10 frames); she keeps one crutch tucked under her arm while aiming or shooting.
- **Effects:** `sword_slash` leaves a blade trail on the two fast frames; `throw` shows the object leaving the hand.
- **Backdrops, all v9 now:** station, kitchen, bay, alley, street, roof, okoro, kess, dell (= `counter`), docks, agnes, pumphouse, terminal, market, achebe; plus `_day`, `_rain`, `_fire` for bay, alley and street (`_fire` is fire-lit; add fire props for flames, and `weather:"rain"` for falling rain).
- Sources: `tools/hd/bg_more.py` (new places), `gen.py` (NAMED), `rigx2.py` (moves), `sync_repo.py` (copies renders into the repo under every name).
