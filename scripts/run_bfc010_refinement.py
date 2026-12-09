"""Paired CPU replay of ADR-0005 using the admitted ADR-0004 fixture list."""

import hashlib
import json
import os
import platform
import subprocess
from pathlib import Path
from statistics import median

import numpy as np
from run_bfc010_study import fixture

from bclosure.operators.callable import CallableLinearOperator
from bclosure.probes.randomized import estimate_block_rank


def measure(matrix, seed, cap, threshold):
    counts = {"forward": 0, "adjoint": 0}
    adjoint = matrix.conj().T

    def forward(x):
        counts["forward"] += 1
        return matrix @ x

    def backward(x):
        counts["adjoint"] += 1
        return adjoint @ x

    operator = CallableLinearOperator(matrix.shape, forward, backward, dtype=matrix.dtype)
    estimate = estimate_block_rank(
        operator,
        np.arange(matrix.shape[0]),
        np.arange(matrix.shape[1]),
        1e-4,
        2,
        oversampling=0,
        seed=seed,
        exact_threshold=threshold,
        max_refinement_width=cap,
    )
    return dict(
        rank=estimate.rank, censored=estimate.rank_censored, widths=estimate.sketch_widths, **counts
    )


def main():
    original = Path("artifacts/BFC-010-BOUNDED-001.json").read_bytes()
    trials = []
    for row in json.loads(original)["trials"]:
        m, n = row["shape"]
        a = fixture(
            np.random.default_rng(row["matrix_seed"]),
            m,
            n,
            row["family"],
            row["dtype"] == "complex128",
        )
        s = np.linalg.svd(a, compute_uv=False)
        exact = int(np.count_nonzero(s > 1e-4 * s[0]))
        default = measure(a, row["sketch_seed"], None, 0)
        refined = measure(a, row["sketch_seed"], 48, 0)
        if exact != row["exact_rank"] or default["rank"] != row["estimated_rank"]:
            raise ValueError(f"baseline replay drift: {row}")
        trials.append(
            {
                key: row[key]
                for key in ("family", "matrix_seed", "sketch_seed", "shape", "dtype", "exact_rank")
            }
            | {"default": default, "refined": refined}
        )
    stats = {}
    for mode in ("default", "refined"):
        errors = [abs(t[mode]["rank"] - t["exact_rank"]) / t["exact_rank"] for t in trials]
        stats[mode] = {
            "median_relative_error": median(errors),
            "forward": sum(t[mode]["forward"] for t in trials),
            "adjoint": sum(t[mode]["adjoint"] for t in trials),
            "censored": sum(t[mode]["censored"] for t in trials),
        }
    dense = [t for t in trials if t["family"] == "dense"]
    low = [t for t in trials if t["family"] == "low_rank"]
    false_accepts = sum(t["refined"]["rank"] <= 2 for t in dense)
    decision_changes = sum(
        (t["default"]["rank"] <= 2) != (t["refined"]["rank"] <= 2) for t in trials
    )
    identity = measure(np.eye(513), 23, 12, 262_144)
    passed = (
        stats["refined"]["median_relative_error"] <= 0.2
        and false_accepts / len(dense) < 0.05
        and decision_changes == 0
        and all(t["default"] == t["refined"] for t in low)
        and identity["rank"] == 12
        and identity["censored"]
    )
    result = {
        "protocol": "ADR-0005",
        "gate": "go" if passed else "no_go",
        "summary": stats,
        "dense_false_accepts": false_accepts,
        "decision_changes": decision_changes,
        "identity_513": identity,
        "baseline_sha256": hashlib.sha256(original).hexdigest(),
        "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "uv_lock": "absent",
        "openblas_threads": os.getenv("OPENBLAS_NUM_THREADS"),
        "trials": trials,
    }
    Path("artifacts/BFC-010-REFINEMENT-001.json").write_bytes(
        (json.dumps(result, indent=2) + "\n").encode()
    )
    print(json.dumps({k: result[k] for k in ("gate", "summary", "identity_513")}))


if __name__ == "__main__":
    main()
