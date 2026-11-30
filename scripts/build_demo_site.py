"""Build the static live demo of the pit wall (GitHub Pages).

    python scripts/build_demo_site.py _site

The demo replays a synthetic Le Mans Cup-style race (invented data: real timing is not
redistributed). The AI engineer answers when the page is opened on claude.ai.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from stintwise import __version__, store

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "stintwise" / "static"
SITE_URL = "https://ar-karkon.github.io/Stintwise/"
DESCRIPTION = ("AI pit wall for endurance racing teams: caution calls, net order and "
               "drive-time watch from official timing. Live demo on a synthetic race.")

HEAD = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{DESCRIPTION}">
<meta name="generator" content="stintwise {__version__}">
<meta property="og:type" content="website">
<meta property="og:title" content="Stintwise: the AI pit wall for endurance racing">
<meta property="og:description" content="{DESCRIPTION}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{SITE_URL}social.jpg">
<meta name="twitter:card" content="summary_large_image">
<style>:root{{padding-block:env(safe-area-inset-top,0px) env(safe-area-inset-bottom,0px)}}
body{{margin:0;font:14px system-ui,sans-serif}}img{{max-width:100%}}
[hidden]{{display:none!important}}</style>
</head>
<body>
"""


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
    if out.exists():
        shutil.rmtree(out)
    (out / "img").mkdir(parents=True)
    page = (STATIC / "pitwall.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(HEAD + page + "\n</body>\n</html>\n", encoding="utf-8")
    for name in ("engine.js", "presets.json"):
        shutil.copy(STATIC / name, out / name)
    for img in (STATIC / "img").glob("*.png"):
        shutil.copy(img, out / "img" / img.name)
    shutil.copy(ROOT / "docs" / "brand" / "stintwise-social-preview.jpg", out / "social.jpg")
    (out / "demo.csv").write_text(store.race_csv(store.SAMPLE_LMC_ID), encoding="utf-8")
    (out / ".nojekyll").write_text("")
    print(f"demo site in {out}/")


if __name__ == "__main__":
    main()
