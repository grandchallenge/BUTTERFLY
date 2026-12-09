# When can BUTTERFLY stop counting?

Large matrices can be expensive to apply repeatedly. BUTTERFLY looks for parts of a matrix that a few independent patterns can describe accurately. Reusing those patterns could reduce the work in later calculations. Looking for them also costs work, so this study asked when it is worth stopping the search.

[![Charts comparing the work and accuracy of the quick and detailed tests](BFC-010-rank-results.png)](BFC-010-rank-results.pdf)

**Conclusion.** Keep the quick test as the first step. In this experiment the limit was two patterns. As soon as the test found a third, it had enough evidence to rule the block out. Counting the remaining patterns changed none of the 256 decisions. Before a compiler relies on the screen to choose a simpler calculation, we need to measure how often it overlooks a faint third pattern that affects accuracy.

## What we tested

BUTTERFLY looks for parts of a matrix that can be described using a few independent patterns. We call each part a *block*. Its *rank* is the number of independent patterns needed at the accuracy we chose. If two patterns are enough, the block is a candidate for a simpler calculation.

We tested 128 blocks built from two patterns and 128 random blocks that needed many more. Half of each group were square and half were rectangular. We ran the quick and detailed tests on the same blocks and checked both against a reference calculation using the whole block.

## Results and interpretation

| Question | Measured result | What it means |
| --- | --- | --- |
| Could the quick test tell when two patterns were enough? | It accepted all 128 two-pattern blocks and rejected all 128 random blocks. | On these examples, finding a third pattern was enough to stop. Counting the rest would leave the decision unchanged. |
| Could the method count all the patterns? | The detailed test matched the reference count on all 256 blocks. The quick test observed three patterns in random blocks that actually needed 32 or 40. | A quick reading of “at least three” is useful. Treating three as the full count understated the complexity of every random block. |
| How much extra work did the count take? | On two-pattern blocks, both tests took six operations. On random blocks, the detailed test took 109 operations per rectangular block and 125 per square block. The quick test took six on either shape. | The extra cost fell entirely on the blocks the quick test had already rejected. We counted applications of the matrix or its reverse-direction counterpart; elapsed time would need a separate measurement. |

The distinction explains the earlier result. The quick test classified every example correctly, yet treating its observed counts as final gave a median percentage error of 45.3%. Asking for a detailed count reduced that error to zero on this set.

A separate check shows why the wording matters. We gave the method a matrix known to contain 513 independent patterns and allowed it to look for at most 12. It found 12 and reported **“at least 12.”** That is enough to rule out a two-pattern description. The full count of 513 still lies beyond what this measurement established.

## What remains open

Our test cases had either two clear patterns or dozens. The harder case is a block with two strong patterns and a faint third. If that third pattern is strong enough to matter but the quick test misses it, BUTTERFLY could choose too simple a calculation.

The next experiment should vary the strength of that third pattern just above and below the cutoff, sample blocks the way BUTTERFLY would use them, and repeat each measurement with different random samples. The result to report is **how often the quick test says two patterns are enough when the full calculation finds three or more**. That error rate will guide the decision about using the quick test in the compiler.

## How to check the result

Each of four groups contained 64 generated matrices. The square matrices were 40 × 40 with real entries; the rectangular matrices were 32 × 48 with complex entries. The reference counted directions stronger than one ten-thousandth of the strongest direction. The detailed test could examine up to 48 directions. The experiment ran on a Windows CPU using Python 3.12.10, NumPy 1.26.4 and one OpenBLAS thread. The local dependency versions were not locked.

[Study design](../decisions/ADR-0005_CENSORED_RANK.md) · [Replay instructions and code](../../scripts/run_bfc010_refinement.py) · [Individual measurements](../../artifacts/BFC-010-REFINEMENT-001.json) · [Review record](../../governance/BFC-010-REFINEMENT-001-review.json)
