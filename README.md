<p align="center">
  <img src="docs/img/banner.jpg" alt="Stintwise. Strategy. Timing. Insight." width="100%">
</p>

<h1 align="center">The AI pit wall for endurance racing</h1>

<p align="center">
  <b>Box now or stay out? Who is really ahead once everybody has stopped?<br>
  Will our Bronze make the minimum drive time?</b><br>
  Stintwise answers from official timing in under a second, and shows the evidence.
</p>

<p align="center">
  <a href="docs/ACCURACY.md"><img alt="Backtest: 100 real races" src="https://img.shields.io/badge/backtest-100%20real%20races-E8081F?style=for-the-badge&labelColor=05070B"></a>
  <a href="docs/ACCURACY.md"><img alt="Accuracy targets: 13 of 13 met" src="https://img.shields.io/badge/accuracy%20targets-13%20%2F%2013%20met-2ED37D?style=for-the-badge&labelColor=05070B"></a>
  <a href="#race-day"><img alt="Series: Le Mans Cup and ELMS" src="https://img.shields.io/badge/series-Le%20Mans%20Cup%20%C2%B7%20ELMS-F8981A?style=for-the-badge&labelColor=05070B"></a>
  <a href="#your-race-engineer"><img alt="Race engineer: Claude" src="https://img.shields.io/badge/race%20engineer-Claude-F3F4F6?style=for-the-badge&labelColor=05070B"></a>
  <br>
  <a href="https://github.com/ar-karkon/Stintwise/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/ar-karkon/Stintwise/ci.yml?style=for-the-badge&labelColor=05070B&label=CI"></a>
  <a href="https://github.com/ar-karkon/Stintwise/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/ar-karkon/Stintwise?style=for-the-badge&labelColor=05070B&color=E8081F&label=release"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-C9CCD2?style=for-the-badge&labelColor=05070B">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-8D94A1?style=for-the-badge&labelColor=05070B"></a>
</p>

<p align="center">
  <a href="https://ar-karkon.github.io/Stintwise/"><b>▶ Live demo</b></a> ·
  <a href="#lights-out"><b>Install</b></a> ·
  <a href="#race-day"><b>Race day</b></a> ·
  <a href="#telemetry"><b>Accuracy</b></a> ·
  <a href="#your-race-engineer"><b>AI engineer</b></a> ·
  <a href="#how-it-works"><b>How it works</b></a> ·
  <a href="docs/CASE_STUDY_LMC_2026.md"><b>Case study</b></a> ·
  <a href="docs/FOR_TEAMS.md"><b>For teams</b></a>
</p>

<p align="center">
  <img src="docs/img/replay.gif" alt="The Stintwise pit wall replaying the 2026 Algarve Le Mans Cup race for car 34: the FCY comes out at 55:02, the pit wall calls BOX BOX, the car stops." width="100%">
  <br>
  <sub>Real timing, 2026 Algarve Le Mans Cup, LMP3 Pro/Am car #34. The FCY comes out at 55:02, the pit wall calls BOX BOX, the car boxes.</sub>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/divider-dark.svg">
  <img src="docs/img/divider-light.svg" alt="" width="100%">
</picture>

## Race day

Small endurance teams run strategy from live timing, a spreadsheet and experience. The
calls that decide their races come up every weekend. Stintwise makes them from the
official timing.

> **Today** Stintwise replays any race second by second from the official timing files,
> making the calls the pit wall would have made with what was known at that second. **Next**:
> reading the live timing feed during a race, which is what a pilot weekend with a team is for.

<table>
  <tr>
    <th width="33%">Before the race</th>
    <th width="34%">Race day</th>
    <th width="33%">After the flag</th>
  </tr>
  <tr valign="top">
    <td>
      <b>Rules from earlier rounds.</b> Stops per car, the pit window, the minimum drive time
      and what a stop costs under green, FCY and Safety Car, learned from the series' own timing.<br><br>
      <b>Stint planner.</b> Stint lengths, double stints within the tyre allocation and the
      driver order under minimum and maximum drive times, solved exactly.<br><br>
      <b>Caution what-if.</b> Pit or stay out, for any lap of a stint.
    </td>
    <td>
      <b>Caution calls.</b> FCY or Safety Car out: box or stay out, with the chance the stop
      gains time and the range it gains. It says when the window is not open, or when a driver
      change would leave a driver short of minimum drive time.<br><br>
      <b>Net order.</b> The class order once every car has made the stops it still owes.<br><br>
      <b>Drive-time watch.</b> Time per driver against the minimum, and the latest moment the
      change can happen.<br><br>
      <b>Radio.</b> Cautions, rival stops, pace drops, window warnings.
    </td>
    <td>
      <b>Debrief.</b> Each driver's clean pace ranked in the class.<br><br>
      <b>Every stop</b> against the class median stop under the same flag.<br><br>
      <b>Missed chances.</b> Cautions that came while the stop was still owed, and the time
      they would have saved.<br><br>
      One page that answers "where did the time go?".
    </td>
  </tr>
</table>

### Box, box

The radio feed for car #34 in the 2026 Algarve Le Mans Cup race, replayed with rules
learned only from earlier races. This is the engine's output, unedited:

```console
$ stintwise events data/races/lmc-2026-r6-autodromo-do-algarve.csv --class "LMP3 Pro/Am" --car 34 \
    --rules rules.json --only-focus
0:34:59 !  SC deployed
0:34:59    Stay out: pit window not open; pit window opens at 0:49:53; Alexander BUKHANTSOV still needs 15 min of drive time
0:43:46    SC ending, green flag
0:49:01 !  Pace drop: last 3 laps +1.8s on stint median
0:52:28 !  Driver change needed by 1:07:00 so Christian DANNEMAND JÖRGENSEN can reach minimum drive time
0:55:02 !  FCY deployed
0:55:02 !! BOX BOX: stopping under FCY saves ~80s (95% of similar stops gained time)
0:56:49 !  We in the pits (lap 28, under FCY)
0:57:10    FCY ending, green flag
1:01:31    #34 out of the pits: service stop, pit lane 173s, Alexander BUKHANTSOV -> Christian DANNEMAND JÖRGENSEN
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/divider-dark.svg">
  <img src="docs/img/divider-light.svg" alt="" width="100%">
</picture>

## Telemetry

<p align="center">
  <img src="docs/img/telemetry.png" alt="Accuracy on 100 real races: caution calls right 94.1% of the time when the outcome was clear; caution gain error 8.1 s; class order 99.6% against official results; who is ahead after the stop cycle 80.2%, against 72.9% for the timing screen. 13 of 13 targets met." width="100%">
</p>

Every number comes from a chronological backtest on **100 real races** (Michelin Le Mans
Cup and ELMS, 2019–2026, with the official classification of each race). Each race is
predicted only from the races before it, and in-race facts only up to the second of each
decision. Run it yourself with `stintwise benchmark data/races`.

<details>
<summary><b>All 13 accuracy targets</b></summary>

| What the pit wall says | Result | Target |
|---|---:|---:|
| Class order agrees with the official results (penalised cars excluded) | 99.6% | ≥ 99% |
| Laps match the official classification | 99.3% | ≥ 99% |
| Driver-change stops inside the predicted pit window | 95.2% | ≥ 95% |
| Stops per car | 90.3% | ≥ 85% |
| Minimum drive time predicted exactly | 100% | ≥ 90% |
| Drivers our drive-time count puts below the official minimum | 1.3% | ≤ 2% |
| Green stop: cost beyond pit-lane time, median error | 4.6 s | ≤ 8 s |
| Caution stop: gain, median error | 8.1 s | ≤ 30 s |
| Caution stop: outcome inside the stated 90% range | 83.9% | ≥ 75% |
| Caution stop: probability of gaining time, calibration error | 0.029 | ≤ 0.10 |
| Caution call right when the outcome was clear (> 10 s either way) | 94.1% | ≥ 85% |
| One car stopped, the other not: who is ahead after the cycle | 80.2% | ≥ 80% |
| Service stops with a measured cost | 94.9% | ≥ 90% |

Full method, per-series results and what changed along the way: [docs/ACCURACY.md](docs/ACCURACY.md).
</details>

**What timing cannot see is said out loud.** A Safety Car queue that has not formed yet, a
post-race penalty, the first race of a new length: the pit wall flags each one instead of
guessing. Caution calls are scored mostly on ELMS, because in Le Mans Cup the whole field
usually stops under the same caution and nobody is left to compare with.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/divider-dark.svg">
  <img src="docs/img/divider-light.svg" alt="" width="100%">
</picture>

## Your race engineer

Claude is the race engineer, and it runs on **your own Claude plan**.

- **On claude.ai.** The pit wall runs as a claude.ai page. Ask by typing or by voice, in
  English or Persian: *"Should we box under this caution?"*, *"Who is really leading once
  the stops are done?"*, *"Is our drive time OK?"*. It can read the calls aloud.
- **Every number is checked.** Claude takes every figure from the engine's tools, and the
  page checks each number in the answer against the engine's data. Anything it cannot
  trace is flagged.
- **In Claude Desktop and Claude Code.** An MCP server gives Claude the same tools: race
  state at any second, the radio feed, the debrief, the stint planner.

```bash
pip install -e ".[mcp]"
claude mcp add stintwise -- stintwise mcp        # Claude Code
```

For Claude Desktop, add `{"command": "stintwise", "args": ["mcp"]}` under `mcpServers` in
`claude_desktop_config.json`, then ask: *"Debrief car 71 in
data/races/lmc-2026-r6-autodromo-do-algarve.csv"*.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/divider-dark.svg">
  <img src="docs/img/divider-light.svg" alt="" width="100%">
</picture>

## How it works

<p align="center">
  <img src="docs/img/how-it-works.png" alt="Official Al Kamel timing feeds the Stintwise engine, which replays the race with only the timing that existed at each second and drives the pit wall, the Claude race engineer, the MCP tools and the command line." width="100%">
</p>

The live engine only uses timing that existed at the replayed second, so a replay shows
exactly what the pit wall would have seen. The same engine runs in Python and in the
browser, and the tests check that both give the same numbers on real Le Mans Cup and ELMS
races. [Method and limits](docs/METHOD.md)

<p align="center">
  <img src="docs/img/pitwall.png" alt="The Stintwise pit wall: race clock, flag, timing tower with net order, our car with the pit window and the caution call, radio." width="100%">
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/divider-dark.svg">
  <img src="docs/img/divider-light.svg" alt="" width="100%">
</picture>

## Lights out

<p align="center">
  <img src="docs/brand/lights-out.svg" alt="Start lights: five red lights, then lights out" width="100%">
</p>

**0. Just look.** The [live demo](https://ar-karkon.github.io/Stintwise/) runs the pit wall in
your browser on a demo race. Nothing to install.

**1. Install.** Pick one.

```bash
# Docker: nothing else to install
docker run --rm -p 8000:8000 ghcr.io/ar-karkon/stintwise

# pip (Python 3.10 or later)
pip install "stintwise[mcp] @ git+https://github.com/ar-karkon/Stintwise@v0.2.0"

# from source, with the tests and the downloader
git clone https://github.com/ar-karkon/Stintwise.git stintwise && cd stintwise
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

**2. Open the pit wall.** It starts with a demo race loaded.

```bash
stintwise serve        # pit wall: http://127.0.0.1:8000/pitwall/   planner: /   API: /docs
```

With Docker, open the same address; timing files go in a folder mounted at `/data`
(`-v "$PWD/data/races:/data"`).

**3. Load real timing.** Whole seasons of official timing and results from the Al Kamel
results sites. The files stay on your machine and are never committed.

```bash
python scripts/fetch_alkamel.py lemanscup 2025 2026
python scripts/fetch_alkamel.py elms 2021 2022 2023 2024 2025 2026    # caution history
```

**4. Learn the rules from earlier rounds, then replay a race as the pit wall saw it.**

```bash
stintwise fit data/races/lmc-2025-*.csv data/races/lmc-2026-r[1245]-*.csv --class "LMP3 Pro/Am" --length 2h \
    --caution-from data/races/*-202[1-5]-*.csv data/races/*-2026-r[1-5]-*.csv > rules.json
stintwise events  data/races/lmc-2026-r6-autodromo-do-algarve.csv --class "LMP3 Pro/Am" --car 34 --rules rules.json --only-focus
stintwise replay  data/races/lmc-2026-r6-autodromo-do-algarve.csv --class "LMP3 Pro/Am" --car 34 --rules rules.json --at 55m
stintwise debrief data/races/lmc-2026-r6-autodromo-do-algarve.csv --car 34
stintwise benchmark data/races        # the accuracy report
```

Any Al Kamel lap-analysis CSV can be added on the pit wall page (**+ Add timing CSV**) and replayed there.
Timing file details: [docs/DATA.md](docs/DATA.md).

<details>
<summary><b>Under the hood</b></summary>

| Part | |
|---|---|
| `stintwise/timing.py` | Al Kamel lap-analysis parser (flags normalised, Safety Car = `SF`) |
| `stintwise/live.py` | race state at any second: net order, drive time, caution calls, radio |
| `stintwise/costs.py`, `caution_model.py` | stop cost against the cars that stayed out; the caution model |
| `stintwise/fit.py`, `official.py` | rules learned from earlier races; official classifications |
| `stintwise/debrief.py`, `evaluate.py` | post-race debrief; the accuracy benchmark |
| `stintwise/planner.py`, `caution.py` | stint, tyre and driver optimiser; caution what-if |
| `stintwise/mcp_server.py` | MCP tools for Claude Desktop and Claude Code |
| `stintwise/static/engine.js`, `pitwall.html` | the same engine in JavaScript, and the pit wall |

The README art is rendered from [docs/art](docs/art). [Roadmap](docs/ROADMAP.md)
</details>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/divider-dark.svg">
  <img src="docs/img/divider-light.svg" alt="" width="100%">
</picture>

## Run it on your next race weekend

Stintwise is looking for a Le Mans Cup or ELMS team to run it on the pit wall at a race
weekend. Read [the one-page brief for teams](docs/FOR_TEAMS.md), then
[ask for a pilot](https://github.com/ar-karkon/Stintwise/issues/new?template=pilot.yml) to set
it up for your class, your drivers and your series' rules.

<p align="center">
  <img src="src/stintwise/static/img/stintwise-mark-192.png" alt="Stintwise" width="64"><br>
  <b><i>Strategy. Timing. Insight.</i></b><br>
  <sub>MIT licensed. Not affiliated with any championship, team or timing provider.
  Timing data belongs to the championships and their timing provider and is never redistributed here.</sub>
</p>
