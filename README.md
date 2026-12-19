# ground-zero-hud

A small pixel-art game screen engine for a solo tabletop game played in chat. No personal data lives here, only drawing code.

```html
<div id="gz"></div>
<script src="https://cdn.jsdelivr.net/gh/HecticMedic/ground-zero-hud@v1/engine.js"></script>
<script>GZ.render(document.getElementById('gz'), {
  title: "Alley behind 31", right: "Round 2",
  scene: { place, sky: "night|dusk|day|dawn", set: "street|dock|interior|roof", weather: "none|rain|fog|cold", seed, props: [...] },
  bars: { hp: [59,65], sp: [11,11], hum: [66,66] },
  order: [{ n: "Keys", i: 15, now: true }, { n: "Blonde", i: 7, foe: true }],
  chips: ["LUCK 4", "Radio ON"],
  who: "", text: "...", ask: "What do you do?", roll: "Karate 25 vs 12, hit",
  choices: ["...", "..."]
})</script>
```

Props: lamp {x, off}, truck {x}, van {x}, shed {x,w,h,burnt}, barrel {x}, fire {x,y,w}, smoke {x,y,w}, heli {x,y}, person {x, who: dec|keys|gen, c:{H,J,L}, big, kid, down}. Canvas is 160x96, ground at y 86.
