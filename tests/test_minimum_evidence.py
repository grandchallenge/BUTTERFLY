import numpy as np
import pytest

from bclosure.certification import certify_operator
from bclosure.inspection import inspect_closure
from bclosure.operators.callable import CallableLinearOperator
from bclosure.operators.dense import DenseLinearOperator
from bclosure.probes.randomized import estimate_block_rank
from bclosure.trees.balanced import ClusterTree, balanced_binary_tree


@pytest.mark.parametrize("count", [0, -1])
def test_nonpositive_evidence_budget(count: int) -> None:
    target = DenseLinearOperator(np.eye(8))
    with pytest.raises(ValueError, match="probes"):
        certify_operator(target, DenseLinearOperator(np.zeros((8, 8))), probes=count)
    with pytest.raises(ValueError, match="blocks_per_level"):
        inspect_closure(target, blocks_per_level=count)


def test_empty_tree_cannot_supply_a_decision() -> None:
    with pytest.raises(ValueError, match="measured block"):
        inspect_closure(DenseLinearOperator(np.eye(8)), input_tree=ClusterTree(8, ()))


def test_large_identity_rejected_with_zero_requested_oversampling() -> None:
    identity = CallableLinearOperator((513, 513), lambda x: x, lambda y: y)
    tree = balanced_binary_tree(513, max_depth=0)
    report = inspect_closure(identity, tree, tree, rank_budget=2, oversampling=0, seed=23)
    assert not report.accepted
    assert report.max_rank == 3
    assert report.max_tail_energy > 0
    assert report.estimates[0].rank_censored
    assert "at least 3" in report.reason
    refined = inspect_closure(identity, tree, tree, rank_budget=2, oversampling=0,
                              seed=23, max_refinement_width=7)
    assert refined.estimates[0].sketch_widths == (3, 6, 7)
    assert refined.to_dict()["estimates"][0]["rank_censored"]


@pytest.mark.parametrize("rank,widths", [(2, (3,)), (4, (3, 6)), (8, (3, 6, 8))])
def test_refinement_stops_on_resolved_complex_spectrum(rank, widths):
    matrix = np.zeros((8, 10), dtype=np.complex128)
    matrix[:rank, :rank] = (1 + 2j) * np.eye(rank)
    estimate = estimate_block_rank(
        DenseLinearOperator(matrix), np.arange(8), np.arange(10), 1e-4, 2,
        oversampling=0, exact_threshold=0, max_refinement_width=12,
    )
    assert estimate.rank == rank
    assert estimate.sketch_widths == widths
    assert not estimate.rank_censored


def test_invalid_refinement_cap_and_exact_path():
    op = DenseLinearOperator(np.eye(8))
    ix = np.arange(8)
    for cap in (0, 1, -1, True, 3.5):
        with pytest.raises(ValueError, match="max_refinement_width"):
            estimate_block_rank(op, ix, ix, 1e-4, 2, exact_threshold=0,
                                max_refinement_width=cap)
    exact = estimate_block_rank(op, ix, ix, 1e-4, 2, max_refinement_width=3)
    assert exact.rank == 8 and not exact.rank_censored and not exact.sketch_widths
