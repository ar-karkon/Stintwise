import pytest

from stintwise.caution_model import assess, coverage, queue_features, ridge_fit
from stintwise.costs import stop_costs
from stintwise.evaluate import evaluate, load_dataset
from stintwise.fit import fit_caution_model, fit_rules
from stintwise.official import min_drive_time, parse_classification, penalised_cars
from stintwise.sample import generate_lmc, write_sample
from stintwise.timing import parse_text

CLASSIFICATION = (
    "POSITION;NUMBER;STATUS;LAPS;TOTAL_TIME;CLASS;DRIVER1_FIRSTNAME;DRIVER1_SECONDNAME;"
    "DRIVER1_LICENSE;DRIVER1_*Extra 4;DRIVER2_FIRSTNAME;DRIVER2_SECONDNAME;DRIVER2_LICENSE;"
    "DRIVER2_*Extra 4\n"
    "1;71;Classified;60;2:01:39.456;LMP3 Pro/Am;Stefan;AUST;B;00:50:00;Felipe;LASER;S;00:50:00\n"
    "2;34;Classified;60;2:01:46.662;LMP3 Pro/Am;Alex;BUK;B;00:50:00;George;KING;S;00:50:00\n"
    "3;62;Classified;60;2:02:30.000;LMP3 Pro/Am;Jacek;ZIEL;B;00:50:00;Leo;ROB;S;00:50:00\n"
    "4;9;Not classified;12;;LMP3 Pro/Am;A;B;S;00:50:00;C;D;S;00:50:00\n"
)


def test_official_classification():
    entries = parse_classification(CLASSIFICATION)
    assert entries["71"].classified and not entries["9"].classified
    assert entries["71"].drivers[0].name == "Stefan AUST"
    assert entries["71"].drivers[0].category == "B"
    assert min_drive_time(entries) == 3000
    finish = {"71": 7299.456, "34": 7306.662, "62": 7310.0}  # 62 got a ~40 s penalty
    assert penalised_cars(entries, finish) == {"62"}


@pytest.fixture(scope="module")
def lmc_races():
    return [parse_text(generate_lmc(seed), f"lmc-{seed}") for seed in (3, 4, 5, 6)]


def test_stop_costs_use_neighbours(lmc_races):
    costs = [c for c in stop_costs(lmc_races[0]) if c.stop.kind == "service"]
    assert costs
    measured = [c for c in costs if c.cost_s is not None]
    assert len(measured) / len(costs) > 0.8
    green = [c for c in measured if c.method == "neighbours" and c.stop.flag == "GF"]
    # a green stop costs about its pit-lane time
    for c in green:
        assert abs(c.cost_s - c.stop.pit_time) < 60


def _crossings_csv(cars: dict) -> str:
    """Al Kamel lap CSV from {car: [(elapsed, flag, in_pit, pit_time), ...]}."""
    def clock(t):
        h, rem = divmod(t, 3600)
        m, sec = divmod(rem, 60)
        return f"{int(h)}:{int(m):02d}:{sec:06.3f}"

    head = ("NUMBER;DRIVER_NUMBER;LAP_NUMBER;LAP_TIME;LAP_IMPROVEMENT;CROSSING_FINISH_LINE_IN_PIT;"
            "S1;S2;S3;KPH;ELAPSED;HOUR;TOP_SPEED;DRIVER_NAME;PIT_TIME;CLASS;GROUP;TEAM;"
            "MANUFACTURER;FLAG_AT_FL")
    lines = [head]
    for car, laps in cars.items():
        prev = 0.0
        for n, (t, flag, in_pit, pit) in enumerate(laps, start=1):
            pit_in = "B" if in_pit else ""
            lines.append(f"{car};1;{n};{clock(t - prev)};0;{pit_in};;;;;{clock(t)};;;DRIVER {car};"
                         f"{clock(pit) if pit else ''};LMP3;;Team {car};Proto;{flag}")
            prev = t
    return "\n".join(lines) + "\n"


def safety_car_race():
    """Six cars 10 s apart; a Safety Car (laps of 200 s) closes them up to 1 s apart and
    they restart 2 s apart. Car 3 boxes under it (120 s) and rejoins at the back."""
    sc_start, sc_end = 1150.0, 1556.0
    cars = {}
    for k in range(6):
        times = [100.0 * n + 10 * k for n in range(1, 10)]  # green
        times += [1150 + 5 * k, 1350 + k, 1550 + k]  # behind the Safety Car
        times += [1660 + 2 * k, 1760 + 2 * k, 1860 + 2 * k]  # restart
        cars[str(k + 1)] = times
    cars["3"][10:12] = [1380.0, 1556.0]  # out-lap, then the back of the queue
    cars["3"][12:] = [1672.0, 1772.0, 1872.0]
    data = {}
    for car, times in cars.items():
        laps = []
        for n, t in enumerate(times, start=1):
            flag = "SF" if sc_start <= t <= sc_end else "GF"
            ours = car == "3"
            laps.append((t, flag, ours and n == 10, 120.0 if ours and n == 11 else None))
        data[car] = laps
    return parse_text(_crossings_csv(data), "sc-test")


def test_safety_car_stop_cost_allows_for_the_queue_closing_up():
    race = safety_car_race()
    cost = next(c for c in stop_costs(race) if c.stop.car == "3")
    assert cost.stop.flag == "SC" and cost.method == "neighbours"
    # Staying out, car 3 would restart third (1664); it restarts last (1672): the stop
    # cost the three cars that were behind it. Raw neighbour times would say 16 s,
    # crediting the stop with the field closing up behind the Safety Car.
    assert cost.cost_s == pytest.approx(8.0)


def test_caution_model_parts():
    assert coverage([100, 200, 300], 0, 20) == pytest.approx(1.0)
    assert coverage([100, 200, 300], 150, 100) == pytest.approx(0.8)
    assert coverage([100, 200], 250, 50) == 0.0
    length, pos = queue_features([100, 101, 102, 103, 150, 300], 101, 1000, 100)
    assert length == pytest.approx(3) and pos == pytest.approx(1 / 3)
    assert ridge_fit([[1], [2], [3]], [2, 4, 6], ridge=0.0) == pytest.approx([2.0])
    assert ridge_fit([[1], [2], [3]], [2, 4, 6]) == pytest.approx([28 / 15])
    sc = {"durations": [600] * 5, "coef": [1.0, -0.4], "residuals": [-10, 0, 10],
          "relative": False, "n": 3}
    a = assess(sc, 0, 120, 60, 0.5, flag="SC")
    assert a["gain_s"] == pytest.approx(120 - 0.4 * 30) and a["p_gain"] == 1.0
    assert a["middle_s"][0] <= a["gain_s"] <= a["middle_s"][1] and not a["spread_queue"]
    assert assess(sc, 0, 120, 300, 0.5, flag="SC")["spread_queue"]
    fcy = {"durations": [600] * 5, "coef": [0.7], "residuals": [-0.1, 0.0, 0.1],
           "relative": True, "n": 3}
    a = assess(fcy, 0, 100, flag="FCY")  # errors are a share of the pit time
    assert a["gain_s"] == pytest.approx(70) and a["range_s"] == pytest.approx((61, 79))
    skewed = {**fcy, "residuals": [-0.4, 0.1, 0.2, 0.3]}  # outcomes spread around the estimate
    a = assess(skewed, 0, 100, flag="FCY")
    assert a["gain_s"] == pytest.approx(70) and a["middle_s"] == pytest.approx((67.5, 92.5))
    assert a["p_gain"] == 1.0


def test_caution_model_fit_on_races():
    races = [safety_car_race() for _ in range(16)]
    model = fit_caution_model(races)
    sc = model["SC"]
    assert sc["n"] == 16 and len(sc["coef"]) == 2 and not sc["relative"]
    # every race has the same stop: 120 s covered, gain 5.5 - (8 - 120) = 117.5 s
    a = assess(sc, 10.0, 120, *_queue(races[0]), flag="SC")
    assert a["gain_s"] == pytest.approx(117.5, abs=1.0)


def _queue(race):
    from stintwise.caution_model import stop_queue
    return stop_queue(race, "3", 10, 1160.0)


def test_rules_learned_from_mandatory_stop_races(lmc_races):
    rules = fit_rules(lmc_races, "LMP3 Pro/Am", duration=7200)["rules"]
    assert rules["required_service_stops"] == 1
    assert 45 * 60 <= rules["window_open_s"] <= rules["window_close_s"] <= 70 * 60
    assert rules["pit_lane_s"] > 150 and "GREEN" in rules["cost_extra_s"]


def test_benchmark_runs_on_a_folder(tmp_path):
    for k, seed in enumerate((3, 4, 5, 6), start=1):
        path = write_sample(tmp_path / f"lmc-2030-r{k}-test.csv", seed=seed, profile="lmc")
        assert path.exists()
    items = load_dataset(tmp_path)
    assert [i.key[2] for i in items] == [1, 2, 3, 4]
    result = evaluate(items)
    assert result["green_cost_mae_s"]["n"] > 0
    assert result["window_coverage"]["value"] >= 0.8
