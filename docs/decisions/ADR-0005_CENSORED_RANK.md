# ADR-0005. Report sketch saturation and refine on demand

Keep the integer rank and budget decision on existing reports. A block gains
`rank_censored` and `sketch_widths`. When every sketch direction passes the
projected relative tolerance and the block permits more directions, read the
count as “at least k directions observed.” This describes the measurement.
The leading projected singular value can underestimate the full leading
singular value, so the measurement alone cannot certify relative numerical rank.
Unsaturated partial sketches are estimates; they can miss weak directions.

Budget callers retain the single-sketch default. A rank-magnitude caller can
set `max_refinement_width` to a positive integer at least as large as the
initial effective width. Only a censored sketch widens. Double its width up
to the requested cap or block dimension. Reuse the forward samples, then
recompute the projection with the adjoint. Return a censored result when the
cap binds. A full-dimensional sketch can cost as much as dense work.

Replay ADR-0004's 256 fixed trials against explicit SVD in paired default and
refinement modes (cap 48). Count actual forward and adjoint vector calls,
retain individual measurements, and score the existing 20% median relative
error and under-5% dense false-acceptance gates. Require identical budget
decisions on these fixtures and zero extra calls for low-rank cases. Exercise
the 513-square identity separately at cap 12 to verify bounded cost and honest
reporting at an insufficient cap. Revisit refinement if it adds operator work
to unsaturated blocks or the evidence fails these gates.
