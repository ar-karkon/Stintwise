# Accuracy report

Every number below comes from `stintwise benchmark data/races`: a chronological backtest
on **100 real races** (Michelin Le Mans Cup and ELMS, 2019–2026; 3,978 entries, 276,203
laps) with the official classification of each race. Timing files before mid-2021 carry
no flag data, so caution and stop-cost metrics use the 66 races from mid-2021 on.

**How it is scored.** Each race is predicted with what a pit wall could have known: rules
and costs are learned only from *earlier* races, and in-race facts only up to the moment
of each decision. Truth comes from the race's own timing and from the official results.

| What the pit wall says | Result | Target | Cases | Met |
|---|---:|---:|---:|:---:|
| Class order agrees with official results (pairs of cars, penalised cars excluded) | **99.6%** | ≥ 99% | 19,716 | yes |
| Laps match the official classification | **99.3%** | ≥ 99% | 3,452 | yes |
| Driver-change stops inside the predicted pit window | **95.2%** | ≥ 95% | 1,183 | yes |
| Stops per car (mandatory stop exact; fuel-limited races within one) | **90.3%** | ≥ 85% | 2,804 | yes |
| Minimum drive time predicted exactly | **100%** | ≥ 90% | 31 | yes |
| Drivers our drive-time count puts below the official minimum | **1.3%** | ≤ 2% | 1,257 | yes |
| Green stop: cost beyond pit-lane time, median error | **4.6 s** | ≤ 8 s | 3,442 | yes |
| Caution stop: gain, median error | **8.1 s** | ≤ 30 s | 261 | yes |
| Caution stop: outcome inside the stated 90% range | **83.9%** | ≥ 75% | 261 | yes |
| Caution stop: probability of gaining time, calibration error | **0.029** | ≤ 0.10 | 261 | yes |
| Caution call right when the outcome was clear (> 10 s either way) | **94.1%** | ≥ 85% | 255 | yes |
| One car has stopped, the other not: who is ahead after the cycle | **80.2%** | ≥ 80% | 1,249 | yes |
| Service stops with a measured cost | **94.9%** | ≥ 90% | 6,103 | yes |

All 13 targets are met. Two are met with little margin: the pit window (95.2%) and net order
during the stop cycle (80.2%; the timing screen gets 72.9% on the same pairs).

## By series

| | Le Mans Cup | ELMS |
|---|---:|---:|
| Net order, mixed pairs (timing screen) | 77.9% (68.4%), 730 | 83.4% (79.2%), 519 |
| Green stop cost error | 6.8 s, 756 | 4.3 s, 2,686 |
| Caution gain error | 71 s, 17 | 7.7 s, 244 |
| Caution range coverage | 47%, 17 | 86.5%, 244 |
| Caution calibration error | 0.151, 17 | 0.021, 244 |
| Caution calls on clear cases | 81%, 16 | 95.0%, 239 |

**Caution calls in Le Mans Cup are the weak spot, and the sample is small.** Only 17 Le
Mans Cup caution stops can be scored: in a two-hour race the whole field usually takes the
mandatory stop under the same caution, so nobody stays out to compare with. Six of the 17
are from one Safety Car at the 2026 Road to Le Mans. Le Mans runs three Safety Cars, and five
of those cars stopped before the field had formed into queues (queue over 150 s at their
last crossing). What a stop gains then depends on which queue the car rejoins. In the whole
dataset only six stops were made in that situation. Where the queue had formed, the median
error on Safety Car gains was 7.5–8.9 s. The pit wall now says "field still spread out behind
the Safety Car: less certain" in that situation instead of trusting its range.

## What changed in this round

**1. The caution-stop truth was mis-measured, and so were the training data.** A stop's
cost is the time lost against nearby cars that stayed out. Two problems corrupted that for
caution stops:

* *Frame.* The comparison window started one lap before the in-lap. When the caution
  started inside that lap for some cars but not others, a car that met the caution a lap
  later looked faster or slower than it was. Now the whole caution, plus any caution that
  follows straight on (an FCY turned into a Safety Car), lies inside the window of our car
  and of every reference.
* *Closing up.* Behind a Safety Car the field closes up whether a car stops or not: a car
  60 s ahead before the caution is a few seconds ahead after it. Raw neighbour times
  credited that to the stop, about 1 s per second of gap, in either direction. Now the
  closing-up is measured from the cars that stayed out (median slope of their
  after-caution against their before-caution crossing times; about 1 under FCY), and our
  car's would-be time is read off that line.

The check that the new measurement is right comes from physics, not from the targets.
FCY stops fully covered by the caution should all gain about the same share of their pit
time (the field runs at 80 km/h instead of racing speed). With the old measurement the
middle half of those stops spread over 0.39–0.68 × pit time; with the new one, 0.19.
Covered Safety Car stops spread over 0.74 × pit time before and 0.14 now. They gain
almost their whole pit time, because a car that pits rejoins at the back of the queue and
loses only the cars that were behind it. The new measurement scores fewer Safety Car stops
(127 instead of 189: it needs two stay-out references whose windows hold the whole
caution) and more FCY stops (226 instead of 198: references are found by track position,
whatever their class or lap count).

**2. The model now has the physical form.** Gain = b × pit time covered by the caution
(− c × queue behind under a Safety Car), with no constant term: a stop the caution does
not cover is a green stop. Learned from every earlier race: b = 0.67 under FCY; b = 1.02
and c = 0.39 under a Safety Car. The earlier free constant let ELMS fuel stops of about
65 s set the slope (40 s + 0.12 × pit time under FCY), which was wrong for 160-second Le Mans
Cup driver changes. FCY errors are about 12% of the pit time for short and long stops
alike, so FCY ranges now scale with the stop.

How much each part contributed (clear-case calls / gain error / calibration):

| | Calls | Gain error | Calibration |
|---|---:|---:|---:|
| Before (old measurement, constant-term model) | 73.1% | 25.7 s | 0.037 |
| New measurement, same model | 92.2% | 12.4 s | 0.072 |
| New measurement, physical model | 94.1% | 8.1 s | 0.029 |

Most of the jump in calls comes from measuring the outcome correctly, not from a cleverer
model. No target was changed.

## What changed during development

| Metric | First measurement | Now |
|---|---:|---:|
| Green stop cost error | 18.0 s | 4.6 s |
| Caution stop gain error | 58.2 s | 8.1 s |
| Caution calls on clear cases | 72.0% (uncalibrated) | 94.1%, calibrated to 0.029 |
| Pit window coverage | 94.1% | 95.2% |
| Stops per car | 68.9% | 90.3% |
| Minimum drive time | 76.2% | 100% |
| Net order, mixed pairs (timing screen: 72.9%) | 73.8% | 80.2% |

The main fixes:

* stop cost measured against neighbouring cars instead of the field's median lap;
* the mandatory stop counted only inside its window;
* rules learned from races of the same length;
* red-flagged races and pre-2021 races without flags left out where it matters;
* the minimum drive time read from the official classification;
* net order computed in a stop-free time frame;
* caution stops measured with the caution inside every window and the Safety Car
  closing-up removed;
* the physical caution model with calibrated probabilities and conformal ranges.

## Where the pit wall says "I don't know"

- **First race of a new length** (18 class entries, e.g. the first 3-hour Road to Le Mans in
  2026): stop count, window and minimum drive time are flagged as having no history instead
  of being scaled from other race lengths.
- **Red-flagged races** (21 class entries): left out of rule learning. Whether the race clock stopped during
  the stoppage differs from race to race and is not in the timing data.
- **Safety Car before the queue has formed**: flagged as less certain (see above).
- **Post-race penalties** are not in lap timing. 3.2% of class-order pairs differ from the
  official results; with the cars the stewards penalised left out, 99.6% agree.

## Reproduce

```bash
python scripts/fetch_alkamel.py lemanscup 2019 2020 2021 2022 2023 2024 2025 2026
python scripts/fetch_alkamel.py elms 2019 2020 2021 2022 2023 2024 2025 2026
stintwise benchmark data/races
python scripts/make_presets.py data/races   # the rules the pit wall starts from
```
