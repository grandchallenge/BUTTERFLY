# ADR-0004. Minimum evidence for sampled decisions

BFC-010 and BFC-050 retain their existing report fields. A certificate requires
at least one probe. Inspection requires a positive block sampling count or
exhaustive sampling (`None`), and at least one measured block. Invalid requests
raise `ValueError` before a report can be emitted.

For a randomized block, reserve at least one sketch column beyond the rank
budget whenever dimensions permit. Zero requested oversampling uses this minimum.
Negative oversampling is invalid. This costs one extra operator and adjoint
application in the zero-oversampling case. The reported rank and tail describe
the projected spectrum. A saturated sketch can reject a budget while substantially
underestimating the full numerical rank. This decision can be revisited if an
adaptive sketch or independent residual bound replaces the minimum-width rule.

## BFC-010 bounded experiment

Use 64 fixed matrix seeds per family, a separate deterministic sketch seed,
relative tolerance 1e-4, budget 2, and requested oversampling 0. Use callable
forward and conjugate-adjoint access with randomized estimation forced for
small fixtures. Compare against explicit SVD at the same tolerance.
Balance real square and complex rectangular fixtures equally within each of
two classes (rank two and Gaussian dense). Pool one relative rank error per
trial. Include inconclusive outcomes in decision coverage. Test the 513-square
identity separately with the production threshold.

Advance this experiment only if the identity is rejected or inconclusive,
the pooled median absolute relative rank error is at most 20%, and the
observed dense false-acceptance rate is below 5%. Report each class separately,
including low-rank acceptance and inconclusive counts. This experiment measures
whole-block decisions on synthetic inputs. WP1 also requires complementary-tree
studies, uncertainty estimates, and broader spectrum and scale coverage.
