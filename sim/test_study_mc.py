"""Checks on the pilot-study Monte Carlo."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import study_mc  # noqa: E402


def results(lo, hi, k, runs=150, seed=3):
    rng = np.random.default_rng(seed)
    return np.array([study_mc.one_study(rng, lo, hi, k) for _ in range(runs)]).T


def test_useless_sensor_matches_the_mean_baseline():
    mae, _, base = results(9, 18, 0.0)
    assert abs(np.median(mae) - np.median(base)) < 0.3


def test_strong_sensor_beats_the_baseline_clearly():
    mae, bias, base = results(9, 18, 0.02)
    assert np.median(mae) < 0.5 * np.median(base)
    assert abs(np.median(bias)) < 0.3


def test_narrow_range_lets_a_useless_sensor_meet_mae_alone():
    mae, _, _ = results(10, 14, 0.0)
    assert (mae <= study_mc.MAE_LIMIT).mean() > 0.9


def test_stricter_rule_blocks_the_useless_sensor():
    mae, bias, base = results(10, 14, 0.0)
    strict = (mae <= 2) & (abs(bias) <= 1) & (mae <= study_mc.STRICT * base)
    assert strict.mean() < 0.05


def test_seeded_studies_repeat():
    assert np.array_equal(results(9, 18, 0.01, runs=20, seed=9), results(9, 18, 0.01, runs=20, seed=9))
