"""One-at-a-time sensitivity analysis of the simulation (Supplementary Table S1).

Each parameter is moved to a lower and a higher value while the others stay at
their defaults. For each setting the script reports accuracy under Accept and
Verify, the share of Verify runs in which the first name was later replaced,
and the share of Choose-for-information runs that depart from the fixed song
order. A uniform prior over the six winds is also tested.
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from . import model
from .model import DEFAULT, summarise

GRID = {
    "p_hit": (0.5, 0.9),
    "p_fa": (0.05, 0.30),
    "q": (0.3, 0.9),
    "s_true": (0.70, 0.95),
    "s_false": (0.10, 0.40),
    "stop": (0.80, 0.95),
}


def _row(label, value, P, n, seed):
    a = summarise("accept", P, n, seed)
    v = summarise("verify", P, n, seed)
    e = summarise("epistemic", P, n, seed)
    return dict(
        parameter=label,
        value=value,
        accept_accuracy=round(a["accuracy"], 3),
        verify_accuracy=round(v["accuracy"], 3),
        verify_gain=round(v["accuracy"] - a["accuracy"], 3),
        verify_revised=round(v["revised"], 3),
        epistemic_order_deviation=round(e["order_deviation"], 3),
        verify_order_deviation=round(v["order_deviation"], 3),
    )


def run(n: int = 2000, seed: int = 3) -> list[dict]:
    rows = [_row("default", "", DEFAULT, n, seed)]
    for name, values in GRID.items():
        for val in values:
            rows.append(_row(name, val, dict(DEFAULT, **{name: val}), n, seed))
    saved = model.PRIOR.copy()
    try:
        model.PRIOR = np.full(model.K, 1 / model.K)
        rows.append(_row("prior", "uniform", DEFAULT, n, seed))
    finally:
        model.PRIOR = saved
    return rows


def save(rows, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return path


if __name__ == "__main__":
    import sys

    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    rows = run(n)
    print(save(rows, "results/sensitivity.csv"))
    for r in rows:
        print(r)
