"""Turn the frames recorded by docs/art/replay.js into docs/img/replay.gif.

    python docs/art/replay_gif.py <frames-dir>
"""
import json
import sys
from pathlib import Path

from PIL import Image

frames_dir = Path(sys.argv[1])
meta = json.loads((frames_dir / "frames.json").read_text())
WIDTH = 1100
seen_box = seen_pit = False
images, durations = [], []
for k, f in enumerate(meta):
    im = Image.open(f["file"]).convert("RGB")
    im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
    hold = 110
    if k == 0:
        hold = 900
    if "BOX BOX" in f["radio"] and not seen_box:
        seen_box, hold = True, 2600  # the call: give it time to be read
    if "in the pits" in f["radio"] and not seen_pit:
        seen_pit, hold = True, 1300
    if k == len(meta) - 1:
        hold = 2200
    images.append(im)
    durations.append(hold)
# one palette for every frame, taken from the frame with the call on screen
key = next((i for i, f in enumerate(meta) if "BOX BOX" in f["radio"]), len(images) // 2)
palette = images[key].quantize(colors=255, method=Image.Quantize.MEDIANCUT)
frames = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in images]
out = Path(__file__).resolve().parents[1] / "img" / "replay.gif"
frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations, loop=0,
               optimize=True, disposal=1)
print(out, out.stat().st_size, len(frames), "frames")
