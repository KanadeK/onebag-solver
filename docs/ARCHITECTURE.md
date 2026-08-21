# Architecture

OneBag Solver is a library-shaped command-line application. The CLI and v1 JSON
schemas are public; Python internals remain provisional during v0.x.

```text
trip.json
   │
   ▼
schema.py ── strict boundary validation ──► immutable model.py objects
                                                   │
                                                   ▼
solver.py ── role subset search + capacity matching + Pareto combination
                                                   │
                                                   ▼
                                             model.Plan
                                              │       │
                                              ▼       ▼
                                      Markdown      JSON
                                         render.py / cli.py
```

## Module responsibilities

| Module | Owns | Does not own |
| --- | --- | --- |
| `schema.py` | File size/UTF-8/JSON handling and the complete v1 input contract | Solver feasibility or output formatting |
| `model.py` | Immutable input/result types and the versioned result dictionary | Parsing policy or search |
| `solver.py` | Exact feasibility, optimization, laundry semantics, deterministic assignments | File I/O or user-facing rendering |
| `render.py` | Stable JSON and readable Markdown | Validation or optimization |
| `cli.py` | Commands, standard streams, output files, and exit-code mapping | Business rules |

This separation keeps validation at the external boundary. Internal functions
receive already-valid immutable objects and fail normally if their own
invariants are violated.

## Search pipeline

1. Group candidate clothes by required role.
2. Enumerate all non-empty item subsets for each role.
3. For a subset, expand each item's available wears into capacity slots. A
   washable item gets separate slots for every laundry segment; a non-washable
   item gets one trip-wide pool.
4. Build a bipartite graph from daily needs to eligible capacity slots and find
   a complete deterministic matching with augmenting paths.
5. Retain feasible role candidates that are not dominated on weight, volume,
   and item count.
6. Combine role fronts under the capacity remaining after fixed items, pruning
   dominated partial combinations after each role.
7. Select by `(weight, volume, count, sorted IDs)` and merge role assignments in
   `(day, role, item ID)` order.

Roles can be solved independently because v0.1 items belong to exactly one role
and a day cannot require the same role twice. Weight and volume are the only
global constraints and are applied during combination.

## Complexity boundary

Subset enumeration is exponential in the number of candidates for one role.
Cheap capacity and Pareto checks avoid unnecessary match attempts, while each
remaining feasibility check is polynomial in at most 31 needs and 496 capacity
slots. The schema accepts at most 16 candidates per role and 31 days; that exact
boundary is covered by a regression test. A future approximate solver would
require a new explicit mode and decision record; v0.1 never changes algorithms
silently.

## Determinism

- Parsed wardrobe and fixed items are sorted by ID.
- Subsets, schedule choices, role combination, and ties use explicit orders.
- Output includes no timestamps, random values, absolute paths, or environment
  data.
- A repeated solve of identical bytes is covered by a test.

## Security boundary

The program makes no network or subprocess calls during normal `check` or
`solve` execution. Input is limited to 1 MiB and validated before search. Names
are emitted as plain JSON strings or escaped Markdown table text. Build scripts
invoke only the current Python interpreter, the local wheel, and the documented
packaging tool.
