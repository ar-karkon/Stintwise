"""Pit under this caution? A small physical model learned from past caution stops.

A stop under FCY or Safety Car gains time while the caution covers it: the field crawls
while the car sits in the pit lane. Under a Safety Car the car rejoins at the back of
the queue, so it loses the part of the queue that was behind it. The gain against
staying out (and stopping later under green) is modelled as::

    gain = b * pit_time * coverage                 (FCY)
    gain = b * pit_time * coverage - c * behind    (Safety Car)

* ``coverage``: expected share of the stop the caution will still cover, from how long
  past cautions of the same kind lasted, given how long this one has already run;
* ``behind``: seconds of queue behind the car at its last line crossing (under a
  caution the field crosses the line in a bunch; see :func:`queue_features`).

There is no constant term: a stop the caution does not cover is a green stop and gains
nothing. ``b`` is about 0.7 under FCY (the field runs at 80 km/h instead of racing
speed) and about 1 under a Safety Car (a covered stop costs only the queue behind).

Coefficients come from earlier races (see :func:`stintwise.fit.fit_caution_model`). The
chance the stop gains time, the middle half and a 90% range come from the model's errors
on races it had not seen (leave one race out), so they are honest about how often a
caution stop surprises. The errors are skewed (a caution that ends early costs a lot,
a long one gains a little more than expected), so the middle half need not be centred on
the estimate; the estimate itself is the least-squares one, which had the smaller error
on later races than the median of the outcomes. FCY errors grow with the length of the
stop (about 12% of the pit time for short and long stops alike), so FCY errors are kept
as a share of the pit time; Safety Car errors depend on the queue, not on the stop, and
stay in seconds.
"""
from __future__ import annotations

import bisect

THRESHOLD_S = 5.0
QUEUE_GAP_LAPS = 0.25  # a gap longer than this (in laps) splits two bunches
QUEUE_WINDOW_LAPS = 0.6  # crossings looked at around ours
COVERAGE_STEP_S = 10.0
RIDGE = 1.0
MIN_SAMPLES = 15
SPREAD_QUEUE_S = 150.0  # a Safety Car queue longer than this has not formed one train yet
RELATIVE_ERRORS = ("FCY",)  # flags whose errors scale with the pit time


def _quantile(values: list[float], q: float) -> float:
    values = sorted(values)
    pos = (len(values) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (pos - lo)


# --------------------------------------------------------------------- features
def queue_features(crossings: list[float], t_cross: float, known_until: float,
                   typical_lap: float | None) -> tuple[float | None, float | None]:
    """(queue length in s, our position in it 0..1) from the sorted line-crossing times
    of every car, using only crossings known by ``known_until``."""
    if not typical_lap:
        return None, None
    lo = bisect.bisect_left(crossings, t_cross - QUEUE_WINDOW_LAPS * typical_lap)
    hi = bisect.bisect_right(crossings,
                             min(known_until, t_cross + QUEUE_WINDOW_LAPS * typical_lap))
    near = crossings[lo:hi]
    if not near:
        return None, None
    gap = QUEUE_GAP_LAPS * typical_lap
    start = end = t_cross
    k = bisect.bisect_left(near, t_cross)
    while k > 0 and start - near[k - 1] < gap:
        start = near[k - 1]
        k -= 1
    k = bisect.bisect_right(near, t_cross)
    while k < len(near) and near[k] - end < gap:
        end = near[k]
        k += 1
    length = end - start
    return length, ((t_cross - start) / length if length > 0 else 0.5)


def race_crossings(race) -> list[float]:
    key = ("crossings",)
    if key not in race.cache:
        race.cache[key] = sorted(lap.elapsed for lap in race.laps if lap.elapsed is not None)
    return race.cache[key]


def typical_green_lap(race, until: float | None = None) -> float | None:
    laps = sorted(lap.lap_time for lap in race.laps if lap.green and lap.lap_time
                  and (until is None or (lap.elapsed is not None and lap.elapsed <= until)))
    return laps[len(laps) // 2] if laps else None


def stop_queue(race, car: str, in_lap: int, decided_at: float,
               typical: float | None = None) -> tuple[float | None, float | None]:
    """Queue features for a stop on ``in_lap``, as seen before the car reached pit entry
    (crossings up to ``decided_at``), measured at the car's previous line crossing."""
    prev = next((lap.elapsed for lap in race.car_laps(car) if lap.lap == in_lap - 1), None)
    if prev is None:
        return None, None
    typical = typical if typical is not None else typical_green_lap(race, decided_at)
    return queue_features(race_crossings(race), prev, decided_at, typical)


def coverage(durations: list[float], elapsed: float, pit_time: float) -> float:
    """Expected share of a stop of ``pit_time`` starting ``elapsed`` into a caution that
    the caution still covers, from the (sorted) durations of past cautions."""
    n = len(durations)
    alive = n - bisect.bisect_left(durations, elapsed)
    if alive <= 0:
        return 0.0
    total, steps, u = 0.0, 0, 0.0
    while u < pit_time:
        total += (n - bisect.bisect_left(durations, elapsed + u)) / alive
        steps += 1
        u += COVERAGE_STEP_S
    return total / steps if steps else 0.0


def behind_s(queue_s: float | None, queue_pos: float | None) -> float:
    """Seconds of queue behind the car (a spread field counts as a long queue)."""
    q = queue_s if queue_s is not None else 150.0
    p = queue_pos if queue_pos is not None else 0.5
    return q * (1.0 - p)


def features(flag: str, durations: list[float], elapsed: float, pit_time: float,
             queue_s: float | None, queue_pos: float | None) -> list[float]:
    x = [pit_time * coverage(durations, elapsed, pit_time)]
    if flag == "SC":
        x.append(behind_s(queue_s, queue_pos))
    return x


# ------------------------------------------------------------------- regression
def ridge_fit(rows: list[list[float]], targets: list[float], ridge: float = RIDGE) -> list[float]:
    """Least squares with a small ridge (closed form, Gauss-Jordan)."""
    n = len(rows[0])
    m = [[0.0] * (n + 1) for _ in range(n)]
    for x, y in zip(rows, targets, strict=True):
        for i in range(n):
            for j in range(n):
                m[i][j] += x[i] * x[j]
            m[i][n] += x[i] * y
    for i in range(n):
        m[i][i] += ridge
    for c in range(n):
        piv = max(range(c, n), key=lambda r: (abs(m[r][c]), -r))
        m[c], m[piv] = m[piv], m[c]
        if m[c][c] == 0:
            continue
        for r in range(n):
            if r != c:
                f = m[r][c] / m[c][c]
                for k in range(c, n + 1):
                    m[r][k] -= f * m[c][k]
    return [m[i][n] / m[i][i] if m[i][i] else 0.0 for i in range(n)]


def predict(coef: list[float], x: list[float]) -> float:
    return sum(a * b for a, b in zip(coef, x, strict=True))


def assess(entry: dict, elapsed: float, pit_time: float, queue_s: float | None = None,
           queue_pos: float | None = None, flag: str = "SC") -> dict | None:
    """Chance of gaining time, expected gain and ranges (seconds) for a stop starting now."""
    coef = entry.get("coef")
    res = entry.get("residuals")
    if not coef or not res:
        return None
    x = features(flag, entry["durations"], elapsed, pit_time, queue_s, queue_pos)
    gain = predict(coef, x)
    if entry.get("relative"):
        res = [r * pit_time for r in res]
    return {
        "p_gain": sum(1 for r in res if gain + r > THRESHOLD_S) / len(res),
        "gain_s": gain,
        "range_s": (gain + _quantile(res, 0.05), gain + _quantile(res, 0.95)),
        "middle_s": (gain + _quantile(res, 0.25), gain + _quantile(res, 0.75)),
        "coverage": x[0] / pit_time if pit_time else 0.0,
        "n": entry.get("n", 0),
        "spread_queue": flag == "SC" and queue_s is not None and queue_s >= SPREAD_QUEUE_S,
    }
