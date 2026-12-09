import numpy as np
import pytest

from bclosure.certification import certify_operator
from bclosure.inspection import inspect_closure
from bclosure.operators.callable import CallableLinearOperator
from bclosure.operators.dense import DenseLinearOperator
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
