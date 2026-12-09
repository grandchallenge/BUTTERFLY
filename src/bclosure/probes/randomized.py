from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from bclosure.operators.base import LinearOperator


@dataclass(frozen=True)
class BlockRankEstimate:
    rank: int
    singular_values: NDArray[np.float64]
    tail_energy: float
    rows: tuple[int, ...]
    cols: tuple[int, ...]
    rank_censored: bool = False
    sketch_widths: tuple[int, ...] = ()


def _materialize_block(
    operator: LinearOperator,
    rows: NDArray[np.int64],
    cols: NDArray[np.int64],
) -> NDArray[Any]:
    explicit = getattr(operator, "matrix", None)
    if explicit is not None:
        return np.asarray(np.asarray(explicit)[np.ix_(rows, cols)])
    basis = np.zeros((operator.shape[1], len(cols)), dtype=operator.dtype)
    basis[cols, np.arange(len(cols))] = 1
    return operator.matmat(basis)[rows, :]


def estimate_block_rank(
    operator: LinearOperator,
    rows: NDArray[np.int64],
    cols: NDArray[np.int64],
    tolerance: float,
    rank_budget: int,
    oversampling: int = 8,
    seed: int = 0,
    exact_threshold: int = 262_144,
    max_refinement_width: int | None = None,
) -> BlockRankEstimate:
    """Estimate relative numerical rank for one block.

    Small blocks are materialized exactly. Large blocks use a randomized range sketch,
    preserving matrix-free access to the full operator.
    """
    if tolerance <= 0:
        raise ValueError("tolerance must be positive")
    if rank_budget <= 0:
        raise ValueError("rank_budget must be positive")
    if oversampling < 0:
        raise ValueError("oversampling must be nonnegative")
    if max_refinement_width is not None and (
        type(max_refinement_width) is not int or max_refinement_width < 1
    ):
        raise ValueError("max_refinement_width must be a positive integer or None")
    m, n = len(rows), len(cols)
    if m == 0 or n == 0:
        return BlockRankEstimate(0, np.zeros(0), 0.0, tuple(rows), tuple(cols))

    widths: list[int] = []
    censored = False
    if m * n <= exact_threshold:
        block = _materialize_block(operator, rows, cols)
        singular = np.linalg.svd(block, compute_uv=False).astype(np.float64)
    else:
        rng = np.random.default_rng(seed)
        # A budget-wide sketch cannot witness the first excess singular direction.
        dimension = min(m, n)
        width = min(dimension, rank_budget + max(1, oversampling))
        cap = width if max_refinement_width is None else min(dimension, max_refinement_width)
        if cap < width:
            raise ValueError("max_refinement_width is below the initial sketch width")
        y = np.empty((m, 0), dtype=operator.dtype)
        while True:
            extra = width - y.shape[1]
            omega = np.zeros((operator.shape[1], extra), dtype=operator.dtype)
            omega[cols, :] = rng.standard_normal((n, extra))
            y = np.column_stack((y, operator.matmat(omega)[rows, :]))
            q, _ = np.linalg.qr(y, mode="reduced")
            q_full = np.zeros((operator.shape[0], width), dtype=operator.dtype)
            q_full[rows, :] = q
            b = operator.rmatmat(q_full)[cols, :].conj().T
            singular = np.linalg.svd(b, compute_uv=False).astype(np.float64)
            widths.append(width)
            censored = width < dimension and bool(singular[-1] > tolerance * singular[0])
            if not censored or width == cap:
                break
            width = min(2 * width, cap)

    if singular.size == 0 or singular[0] == 0:
        rank = 0
    else:
        rank = int(np.count_nonzero(singular > tolerance * singular[0]))

    retained = min(rank_budget, singular.size)
    denom = float(np.sum(singular**2))
    tail = float(np.sum(singular[retained:] ** 2) / denom) if denom > 0 else 0.0
    return BlockRankEstimate(
        rank, singular, tail, tuple(map(int, rows)), tuple(map(int, cols)), censored, tuple(widths)
    )
