# Stintwise for team engineers

**An AI pit wall for endurance racing.** Stintwise reads the official Al Kamel timing and
answers the strategy calls of a race in under a second, with the evidence on screen.
Built for Le Mans Cup and ELMS teams (LMP3, LMP2, GT3).

[Live demo](https://ar-karkon.github.io/Stintwise/) · [Accuracy report](ACCURACY.md) ·
[Case study: 2026 Le Mans Cup](CASE_STUDY_LMC_2026.md) · [Repository](https://github.com/ar-karkon/Stintwise)

## What it does for your pit wall

| Call | What you see |
|---|---|
| **Box under this caution?** | FCY or Safety Car out: box or stay out, the chance the stop gains time, the expected gain and its range. It says "stay out" when the window is not open, or when a driver change would leave a driver short of minimum drive time. |
| **Who is really ahead?** | The class order once every car has made the stops it still owes. |
| **Drive time** | Time per driver against the minimum from the official classification, and the latest moment the driver change can happen. |
| **Radio** | Cautions, rival stops, pace drops and window warnings for your car. |
| **Before the race** | Stops per car, pit window, minimum drive time and stop cost, learned from the earlier rounds of your series. |
| **After the flag** | Each driver's clean pace ranked in the class, every stop against the class median, and the cautions that came while the stop was still owed. |

You can ask Claude, the race engineer, in plain language, by voice or text: *"Should we box
under this caution?"*. Every number in its answer is checked against the engine.

## How good it is

Measured on **100 real races** (Le Mans Cup and ELMS, 2019–2026). Each race is predicted only
from the races before it.

- Caution calls right when the outcome was clear: **94.1%**
- What a caution stop gains: within **8.1 s** (median error)
- Class order against the official results: **99.6%**
- Who is ahead after the stop cycle: **80.2%** (the timing screen alone: 72.9%)

All 13 accuracy targets are met. The weak spot is stated in the report: in Le Mans Cup the
whole class often stops under the same caution, so few caution stops there can be scored.

## Where it stands today

- **Today:** it replays any race second by second from the official timing files, making the
  calls with only what was known at that second. That is how it is measured, and how you
  can check it on your own past races.
- **Next:** reading the live timing feed during a race. A pilot weekend with a team is where
  that gets connected and tested.

## Try it in two minutes

- **In the browser:** open the [live demo](https://ar-karkon.github.io/Stintwise/).
- **On your laptop:** `docker run --rm -p 8000:8000 ghcr.io/ar-karkon/stintwise`, then open
  http://localhost:8000/pitwall/ and add any Al Kamel lap-analysis CSV with **+ Add timing CSV**.

## Your data

Stintwise runs on your own laptop. Timing files and your drivers' settings stay there. The
AI race engineer is optional: it runs on claude.ai with your team's own Claude account, and
only the race data needed for each answer is sent to Claude.

## A pilot weekend

1. **Before:** we learn your series' rules from the earlier rounds and set your drivers' drive
   times.
2. **During:** the pit wall runs on a laptop next to your timing screen.
3. **After:** we compare every call with what happened in the race, and you keep the debrief.

[Ask for a pilot](https://github.com/ar-karkon/Stintwise/issues/new?template=pilot.yml).

*Not affiliated with any championship, team or timing provider. MIT licensed.*
