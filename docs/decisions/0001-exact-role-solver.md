# ADR 0001: exact role-partitioned solver

- Status: accepted
- Date: 2026-08-21

## Context

The tool must prove that every daily need can be covered while minimizing
packed weight under both weight and volume limits. An opaque heuristic could
return a plausible list without proving either feasibility or optimality.
Adding an integer-programming runtime would make installation heavier and the
single-file artifact harder to trust.

Each v0.1 wardrobe item belongs to exactly one daily role. A day has at most one
need for a role, so feasibility schedules for different roles are independent;
only their packed weight and volume share global limits.

## Decision

For each required role:

1. Enumerate every non-empty subset of that role's candidate items.
2. Expand wear capacity into slots. Washable items receive independent slots in
   each laundry segment; non-washable items receive trip-wide slots.
3. Connect each daily need to the eligible slots and use deterministic
   augmenting paths to find a complete bipartite matching. A complete matching
   is exactly a feasible day-by-day assignment.
4. Keep only candidates that are not dominated on weight, volume, and item
   count. Equal-metric candidates use sorted item IDs as the tie-breaker.

Combine the per-role Pareto fronts incrementally, discarding combinations that
exceed the capacity remaining after fixed items and pruning dominated partial
combinations. Choose the remaining plan by this total order:

1. packed weight;
2. packed volume;
3. selected clothing count;
4. sorted selected item IDs.

All iteration orders are explicit, and output has no time-dependent fields.

## Public boundaries

- The v1 JSON input and output schemas and CLI exit codes are public contracts.
- `onebag-solver` and `python -m onebag_solver` are equivalent entry points.
- Python module internals are provisional in v0.x; callers should use the CLI
  and JSON output when they need compatibility.
- Schema errors are reported as input-path diagnostics. A valid but infeasible
  trip is represented separately and maps to exit code 3.

## Consequences

The result is exact within documented bounds and needs no runtime dependency.
Capacity matching avoids the pathological state explosion of wear-counter
backtracking, but subset selection remains exponential. The hard limit is 16
candidates per role and 31 trip days, with the combined boundary covered by a
regression test. v0.1 rejects larger problems instead of silently switching to
an approximation. Multi-role garments and partial laundry remain future design
questions, not speculative code in this release.
