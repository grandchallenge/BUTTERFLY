# When is a second rank measurement worth its cost?

**BFC-010 research result.** Use one sketch to screen a block against the rank budget. Widen it when a downstream decision needs the rank itself. Across 256 synthetic blocks, refinement recovered the reference rank in every case and changed zero screening decisions. Its value depended on what the caller needed to know.

## What the first experiment missed

Suppose a compiler can afford two independent directions. A sketch that finds three already has enough evidence to reject the block on these fixtures. But three is also the most a three-column sketch can see. Calling that measurement “rank 3” made a rank-513 identity matrix look much simpler than it was. The first experiment consequently passed the screening test but missed the rank-accuracy target. Its median relative error was 45.3%, against a limit of 20%.

The revised report marks a sketch as saturated when every sampled direction clears the projected threshold and the block has room for more. A caller can read “at least three directions observed” and stop there, or request a wider measurement. On the same identity matrix, a caller-imposed width limit of 12 produced “at least 12 directions observed” after widths 3, 6 and 12. That count describes the sampled spectrum at its measured threshold.

## What refinement bought

Both modes saw the same matrices and initial sketch seeds. Each row below represents 64 trials. The reference was an explicit singular value decomposition at a relative tolerance of 0.0001. The rank budget was two. Each default measurement used three forward and three adjoint applications. An adjoint application multiplies a vector by the conjugate transpose of the operator.

| Block family | Reference rank | First sketch | Refined rank | Refined forward / adjoint calls per block |
| --- | ---: | --- | ---: | ---: |
| Real, 40 × 40, constructed low rank | 2 | 2 | 2 | 3 / 3 |
| Complex, 32 × 48, constructed low rank | 2 | 2 | 2 | 3 / 3 |
| Real, 40 × 40, Gaussian dense | 40 | At least 3 observed | 40 | 40 / 85 |
| Complex, 32 × 48, Gaussian dense | 32 | At least 3 observed | 32 | 32 / 77 |

The 128 low-rank blocks paid nothing extra. Every dense control widened to its full smaller dimension. Forward samples could be reused as the sketch grew. The adjoint projection had to be computed again at each width, which explains why a 40-dimensional result took 85 adjoint applications (3 + 6 + 12 + 24 + 40).

Across the suite, median rank error fell from 45.3% to zero, with zero dense false acceptances. Forward calls rose from 768 to 4,992 and adjoint calls from 768 to 10,752. These counts measure operator work. Wall-clock savings would require timing the intended operator and hardware.

## Decision and next test

**Go for caller-selected refinement on this bounded suite.** A budget-only caller already has its answer at the first observed excess direction. A caller that needs a rank magnitude can set a width cap and see explicitly when the cap limits the answer.

BFC-010 remains open. These fixtures put a clean rank-two signal or a full-rank Gaussian block in front of the estimator. The next test should place singular values just above and below the cutoff in sampled complementary blocks and repeat the sketches across seeds. The outcome that matters is a premature stop that accepts a block whose reference rank exceeds the budget. Its frequency will tell us how much confidence a compiler can place in the cheap screen.

## Protocol and supporting data

The paired run used 64 matrix seeds per family, a separate sketch seed for each matrix seed, and a maximum refinement width of 48. It ran on Windows CPU with Python 3.12.10, NumPy 1.26.4, and one OpenBLAS thread. The local dependency environment was unpinned.

[Experiment protocol](../decisions/ADR-0005_CENSORED_RANK.md) · [Replay script](../../scripts/run_bfc010_refinement.py) · [Paired measurements](../../artifacts/BFC-010-REFINEMENT-001.json) · [Review record](../../governance/BFC-010-REFINEMENT-001-review.json)
