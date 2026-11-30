// Renders the README art in this folder to docs/img/*.png with the brand fonts.
//   node docs/art/render.js            (needs Playwright with Chromium)
// then shrink them (about 10x smaller, no visible change):
//   python -c "from PIL import Image as I; [I.open(p).quantize(256, method=I.Quantize.FASTOCTREE).save(p, optimize=True) for p in ('docs/img/telemetry.png', 'docs/img/how-it-works.png')]"
// The replay GIF: docs/art/replay.js, then docs/art/replay_gif.py.
const path = require("path");
const { chromium } = require("playwright");
const ART = __dirname, OUT = path.join(__dirname, "..", "img");
(async () => {
  const browser = await chromium.launch();
  for (const name of ["telemetry", "how-it-works"]) {
    const page = await browser.newPage({ viewport: { width: 1300, height: 900 }, deviceScaleFactor: 2 });
    await page.goto("file://" + path.join(ART, name + ".html"));
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(400);
    await page.locator("#art").screenshot({ path: path.join(OUT, name + ".png"), omitBackground: true });
    console.log("wrote", name + ".png");
  }
  await browser.close();
})();
