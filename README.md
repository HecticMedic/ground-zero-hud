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
