// Records the pit wall replaying the FCY of the 2026 Algarve Le Mans Cup race (car #34)
// as PNG frames; docs/art/replay_gif.py turns them into docs/img/replay.gif.
//   stintwise serve --port 8013 &   node docs/art/replay.js <frames-dir>
// Needs the real timing file data/races/lmc-2026-r6-autodromo-do-algarve.csv.
const fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const out = process.argv[2];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 760 } });
  await p.goto("http://127.0.0.1:8013/pitwall/"); await p.waitForTimeout(2500);
  const race = (await p.$$eval("#race option", (os) => os.map((o) => o.value))).find((v) => v.includes("lmc-2026-r6"));
  await p.selectOption("#race", race); await p.waitForTimeout(1500);
  await p.selectOption("#car", "34"); await p.waitForTimeout(800);
  await p.evaluate(() => { const s = document.getElementById("scrub"); s.value = 3255; s.dispatchEvent(new Event("input")); });
  await p.click('#speed button[data-v="30"]');
  await p.waitForTimeout(600);
  const meta = [];
  await p.click("#play");
  for (let i = 0; i < 200; i++) {
    const file = path.join(out, String(i).padStart(3, "0") + ".png");
    await p.screenshot({ path: file, clip: { x: 0, y: 0, width: 1280, height: 720 } });
    const info = await p.evaluate(() => ({ clock: document.getElementById("clock").textContent,
      radio: document.getElementById("radio").innerText.slice(0, 400) }));
    meta.push({ file, ...info });
    const [h, m, s] = info.clock.split(":").map(Number);
    if (h * 3600 + m * 60 + s >= 3470) break;
    await p.waitForTimeout(90);
  }
  await p.click("#play");
  fs.writeFileSync(path.join(out, "frames.json"), JSON.stringify(meta, null, 1));
  console.log("frames", meta.length, meta[0].clock, "->", meta[meta.length - 1].clock);
  await b.close();
})();
