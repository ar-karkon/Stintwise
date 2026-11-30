# Changelog

All notable changes to Stintwise. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[semantic versioning](https://semver.org/).

## [0.2.0] - 2026-11-30

The first public release: an AI pit wall for endurance racing teams, measured on 100 real
races.

### Added
- **Pit wall** (browser, or a claude.ai page): race clock and flag, timing tower with net
  order, our car with the pit window, drive-time watch, caution call and radio feed, and a
  post-race debrief. Replays any race second by second, using only the timing that existed
  at that second.
- **Caution calls** under FCY and Safety Car: the chance a stop gains time, the expected
  gain and a calibrated range, learned from every earlier race. The model is physical: gain
  is proportional to the pit time the caution will still cover, minus the queue behind the
  car under a Safety Car.
- **Rules learned from earlier rounds**: stops per car, the driver-change window, minimum
  drive time from the official classification, and stop cost under green, FCY and Safety Car.
- **Claude as the race engineer** on the viewer's own Claude plan, with voice, and a check of
  every number in each answer. An MCP server gives Claude Desktop and Claude Code the same
  tools.
- **Accuracy benchmark** (`stintwise benchmark`): a chronological backtest on 100 Le Mans Cup
  and ELMS races (2019-2026) against official results. All 13 targets met; see
  [docs/ACCURACY.md](docs/ACCURACY.md).
- **Stint planner**: stint lengths, double stints within the tyre allocation and driver order,
  solved exactly.
- Downloader for Al Kamel results (`scripts/fetch_alkamel.py`); timing stays local.
- `stintwise --version`; Docker image; live demo on GitHub Pages.
- The Stintwise livery across the pit wall and the planner.

### Fixed
- Caution-stop cost: the whole caution now lies inside every car's comparison window, and the
  field closing up behind a Safety Car is no longer credited to the stop.

## [0.1.0] - 2026-11-25

- Stint planner, caution what-if and race analysis on Al Kamel timing files; API and dashboard.

[0.2.0]: https://github.com/ar-karkon/Stintwise/releases/tag/v0.2.0
[0.1.0]: https://github.com/ar-karkon/Stintwise/commits/main
