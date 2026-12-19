# ground-zero-hud

A small pixel-art game screen engine for a solo tabletop game played in chat. No personal data lives here, only drawing code.

```html
<div id="gz"></div>
<script src="https://cdn.jsdelivr.net/gh/HecticMedic/ground-zero-hud@v1/engine.js"></script>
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
