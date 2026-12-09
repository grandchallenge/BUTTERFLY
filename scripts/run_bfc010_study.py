"""Replay ADR-0004 on CPU. Run at the repository root."""

import hashlib
import json
import platform
import subprocess
from pathlib import Path
from statistics import median

import numpy as np

from bclosure.operators.callable import CallableLinearOperator
from bclosure.probes.randomized import estimate_block_rank


def measure(matrix, seed, exact_threshold):
    adjoint = matrix.conj().T
    operator = CallableLinearOperator(
        matrix.shape, lambda x: matrix @ x, lambda y: adjoint @ y, dtype=matrix.dtype
    )
    estimate = estimate_block_rank(
        operator, np.arange(matrix.shape[0]), np.arange(matrix.shape[1]),
        tolerance=1e-4, rank_budget=2, oversampling=0, seed=seed,
        exact_threshold=exact_threshold,
    )
    singular = np.linalg.svd(matrix, compute_uv=False)
    exact = int(np.count_nonzero(singular > 1e-4 * singular[0]))
    return {
        "exact_rank": exact, "estimated_rank": estimate.rank,
        "relative_error": abs(estimate.rank - exact) / exact,
        "decision": "accept" if estimate.rank <= 2 else "reject",
    }


def fixture(rng, m, n, family, complex_input):
    def sample(shape):
        real = rng.standard_normal(shape)
        return real + 1j * rng.standard_normal(shape) if complex_input else real

    if family == "low_rank":
        return sample((m, 2)) @ sample((2, n))
    return sample((m, n))


def main():
    trials = []
    for family in ("low_rank", "dense"):
        for complex_input in (False, True):
            m, n = (32, 48) if complex_input else (40, 40)
            for seed in range(64):
                rng = np.random.default_rng(seed)

                matrix = fixture(rng, m, n, family, complex_input)
                trials.append({
                    "family": family, "shape": [m, n], "dtype": str(matrix.dtype),
                    "matrix_seed": seed, "sketch_seed": seed + 1000,
                    **measure(matrix, seed + 1000, 0),
                })
    identity = measure(np.eye(513), 23, 262_144)
    summary = {}
    for family in ("low_rank", "dense"):
        subset = [row for row in trials if row["family"] == family]
        summary[family] = {
            "trials": len(subset),
            **{key: sum(row["decision"] == key for row in subset)
               for key in ("accept", "reject", "inconclusive")},
            "median_relative_error": median(row["relative_error"] for row in subset),
        }
    error = median(row["relative_error"] for row in trials)
    dense = summary["dense"]
    passed = (identity["decision"] != "accept" and error <= 0.2
              and dense["accept"] / dense["trials"] < 0.05)
    result = {
        "protocol": "ADR-0004", "command": "python scripts/run_bfc010_study.py",
        "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "python": platform.python_version(), "numpy": np.__version__,
        "platform": platform.platform(), "processor": platform.processor(),
        "uv_lock": "absent", "identity_513": identity, "families": summary,
        "pooled_median_relative_error": error, "gate": "go" if passed else "no_go",
        "trials": trials,
    }
    path = Path("artifacts/BFC-010-BOUNDED-001.json")
    path.write_bytes((json.dumps(result, indent=2) + "\n").encode())
    print(json.dumps({k: result[k] for k in ("gate", "families", "pooled_median_relative_error", "identity_513")}))
    print(hashlib.sha256(path.read_bytes()).hexdigest(), path)


if __name__ == "__main__":
    main()
