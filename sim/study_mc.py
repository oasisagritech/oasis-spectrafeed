"""Monte Carlo of the 30-lot SpectraFeed pilot in README.md: can 20 development lots and 10
blind lots tell a useful moisture sensor from a useless one?

    python sim/study_mc.py              # 1000 simulated studies per setting
    python sim/study_mc.py --runs 4000

Each simulated study follows the README: 30 lots, 3 cup fills per lot averaged, ridge regression
on the six channels with the penalty chosen by leave-one-lot-out inside the 20 development lots,
then scored on the 10 held-out lots. A study "passes" when held-out MAE <= 2 points, |bias| <= 1
point and MAE is lower than always predicting the development mean (the README's targets).

The unknown is how strongly moisture changes the light at each channel. The sweep varies that
sensitivity, from zero (a sensor that carries no moisture information) upward. Results are
predictions from assumptions, not data.
"""
import argparse
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DEV, HELD, FILLS = 20, 10, 3
MAE_LIMIT, BIAS_LIMIT = 2.0, 1.0
STRICT = 0.75  # proposed: held-out MAE at most 75% of the mean baseline
ALPHAS = np.logspace(-3, 3, 13)
# How each channel's response compares with 940 nm's (near the 970 nm water band); assumption.
SHAPE = np.array([0.0, 0.05, 0.1, 0.15, 0.4, 1.0])  # 730 760 810 860 900 940
RANGES = {"narrow (10-14%)": (10, 14), "moderate (9-18%)": (9, 18), "wide (8-24%)": (8, 24)}
SENSITIVITIES = [0.0, 0.0025, 0.005, 0.01, 0.02]  # fractional change at 940 nm per moisture point


def one_study(rng, lo, hi, k, repack_cv=0.05, lot_matrix=0.04, lab_sd=0.4):
    n = DEV + HELD
    m = rng.uniform(lo, hi, n)
    lab = m + rng.normal(0, lab_sd, n)
    # Lot-to-lot differences unrelated to moisture (leafiness, colour): mostly shared across channels.
    lot = rng.normal(0, lot_matrix, (n, 1)) + rng.normal(0, lot_matrix / 4, (n, 6))
    # Repacking a cup changes density and surface: 5% CV (the bench target), 90% shared across channels.
    fills = rng.normal(0, repack_cv * 0.95, (n, FILLS, 1)) + rng.normal(0, repack_cv * 0.3, (n, FILLS, 6))
    x = (-k * SHAPE * (m[:, None] - 12.0) + lot)[:, None, :] + fills
    x = x.mean(axis=1)  # average the three fills of each lot

    order = rng.permutation(n)
    d, h = order[:DEV], order[DEV:]
    mu, sd = x[d].mean(0), x[d].std(0) + 1e-12
    xd, xh = (x[d] - mu) / sd, (x[h] - mu) / sd
    yd = lab[d] - lab[d].mean()

    # Leave-one-lot-out over the penalty grid, using the ridge hat matrix (exact for ridge).
    best, best_err = ALPHAS[0], np.inf
    for a in ALPHAS:
        H = xd @ np.linalg.solve(xd.T @ xd + a * np.eye(6), xd.T)
        resid = (yd - H @ yd) / (1 - np.diag(H) + 1 / DEV)
        err = np.mean(resid ** 2)
        if err < best_err:
            best, best_err = a, err
    w = np.linalg.solve(xd.T @ xd + best * np.eye(6), xd.T @ yd)
    pred = xh @ w + lab[d].mean()
    err = pred - lab[h]
    mae, bias = np.mean(np.abs(err)), np.mean(err)
    baseline = np.mean(np.abs(lab[d].mean() - lab[h]))
    return mae, bias, baseline


def sweep(runs, seed):
    out = {}
    for name, (lo, hi) in RANGES.items():
        row = {}
        for k in SENSITIVITIES:
            rng = np.random.default_rng(seed)
            res = np.array([one_study(rng, lo, hi, k) for _ in range(runs)])
            mae, bias, base = res.T
            passed = (mae <= MAE_LIMIT) & (np.abs(bias) <= BIAS_LIMIT) & (mae < base)
            strict = (mae <= MAE_LIMIT) & (np.abs(bias) <= BIAS_LIMIT) & (mae <= STRICT * base)
            row[f"{k * 100:g}%/point"] = {
                "p_pass": float(passed.mean()),
                "p_pass_strict": float(strict.mean()),
                "p_mae_le_2_only": float((mae <= MAE_LIMIT).mean()),
                "median_mae": float(np.median(mae)),
                "median_baseline_mae": float(np.median(base)),
            }
        out[name] = row
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=20261208)
    parser.add_argument("--output", type=Path, default=HERE / "results" / "study_mc.json")
    args = parser.parse_args(argv)
    result = sweep(args.runs, args.seed)
    print("P(study passes) by hay moisture range and 940 nm sensitivity "
          "(fractional reflectance change per moisture point)")
    ks = list(next(iter(result.values())))
    print(f"{'':20s}" + "".join(f"{k:>14s}" for k in ks))
    for name, row in result.items():
        print(f"{name:20s}" + "".join(f"{row[k]['p_pass']:14.0%}" for k in ks))
    print("\nMedian held-out MAE / mean-baseline MAE (points)")
    for name, row in result.items():
        print(f"{name:20s}" + "".join(f"{row[k]['median_mae']:7.2f}/{row[k]['median_baseline_mae']:.2f}" for k in ks))
    print(f"\nSame, with the stricter rule: held-out MAE <= {STRICT:.0%} of the mean baseline")
    for name, row in result.items():
        print(f"{name:20s}" + "".join(f"{row[k]['p_pass_strict']:14.0%}" for k in ks))
    print("\nA sensor with no moisture information (0%/point) still meets 'MAE <= 2' alone in:")
    for name, row in result.items():
        print(f"  {name:20s} {row[ks[0]]['p_mae_le_2_only']:.0%} of studies")
    report = {"note": "Predicted from assumptions; not measured data.", "runs": args.runs,
              "seed": args.seed, "targets": {"mae": MAE_LIMIT, "bias": BIAS_LIMIT, "beats_mean": True},
              "results": result}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nwrote {args.output}")
    return report


if __name__ == "__main__":
    main()
