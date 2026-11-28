"""Rebuild src/stintwise/static/presets.json: the rules the pit wall starts from.

    python scripts/make_presets.py data/races

Per series (Le Mans Cup, ELMS) and class: rules learned from that series' 14 most recent
races (the same history the benchmark uses), at the series' usual race length. The
caution model is learned from every race. Only learned numbers are written; no timing.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from stintwise.evaluate import load_dataset
from stintwise.fit import fit_caution_model, fit_rules

KEEP = ("duration_s", "required_service_stops", "pit_lane_s", "service_loss_s", "cost_extra_s",
        "window_open_s", "window_close_s", "min_drive_s", "max_stint_s")
OUT = Path(__file__).resolve().parents[1] / "src/stintwise/static/presets.json"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", default="data/races")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    items = load_dataset(args.folder)
    presets: dict = {"caution_model": fit_caution_model([i.race for i in items])}
    for series in ("lmc", "elms"):
        recent = [i for i in items if i.series == series][-14:]
        length = Counter(i.race.scheduled_duration for i in recent).most_common(1)[0][0]
        classes = sorted({c for i in recent for c in i.race.classes})
        presets[series] = {}
        for cls in classes:
            hist = [i for i in recent if cls in i.race.classes]
            fitted = fit_rules([i.race for i in hist], cls, duration=length,
                               officials=[i.official for i in hist], caution_races=[])
            rules = fitted["rules"]
            if fitted["evidence"].get("same_length_races", 0) < 3:
                continue  # class rarely raced at this length: no preset
            out = {k: rules[k] for k in KEEP
                   if rules.get(k) is not None or k == "required_service_stops"}
            green = rules.get("cost_extra_s", {}).get("GREEN")
            out["cost_extra_s"] = {"GREEN": green} if green is not None else {}
            presets[series][cls] = out
    Path(args.out).write_text(json.dumps(presets, separators=(",", ":")) + "\n")
    print(json.dumps({s: presets[s] for s in ("lmc", "elms")}, indent=1))
    print({k: (v["coef"], v["n"]) for k, v in presets["caution_model"].items()})


if __name__ == "__main__":
    main()
