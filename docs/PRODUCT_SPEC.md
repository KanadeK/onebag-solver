# OneBag Solver v0.1 product specification

Status: accepted for implementation on 2026-08-21.

## Problem

Packing-list tools usually tell travellers *what categories to remember*.
One-bag travellers have a harder question: given the clothes they actually own,
their measured weight and volume, a day-by-day itinerary, and planned laundry,
what is the lightest capsule that can cover every day without exceeding the bag?

OneBag Solver answers that question with a deterministic exact solver. It is a
local command-line tool, not an AI suggestion service or a wardrobe UI.

## Intended user

A traveller who can make a small JSON inventory of candidate clothes and needs
an auditable answer before a trip. The first release targets people comfortable
running one command or editing the included example.

## v0.1 goals

- Read a versioned JSON trip file containing real wardrobe candidates, daily
  requirements, laundry points, fixed baggage, and weight/volume limits.
- Reject malformed or ambiguous input at the file boundary with a useful path
  to the invalid value.
- Find an exact feasible capsule if one exists.
- Minimize total packed weight, then volume, then selected clothing count, then
  item IDs for deterministic tie-breaking.
- Emit either machine-readable JSON or a human-readable Markdown plan with the
  selected items, totals, remaining capacity, laundry points, and every day's
  assignments.
- Run offline on Python 3.11+ with no runtime dependencies.
- Ship as a Python package and a single-file executable Python zip application.

## Explicit non-goals

- Photo recognition, outfit aesthetics, generative AI, or weather APIs.
- Accounts, cloud sync, affiliate links, social features, or a graphical UI.
- Multi-person packing, shared items, partial laundry, drying time, or garments
  that fill more than one role on the same day.
- Claiming that a high GitHub star count is guaranteed. Discoverability is a
  launch goal; usefulness and a reproducible demo are the acceptance criteria.

## Input contract

The top-level JSON object has exactly these fields:

| Field | Meaning |
| --- | --- |
| `schema_version` | Must be `1`. |
| `trip` | Trip limits, days, and laundry points. |
| `wardrobe` | Candidate clothing items. |
| `fixed_items` | Non-clothing items that always consume bag capacity. |

Each day contains distinct `role` requirements. An item can satisfy one role
and is eligible when its `provides` tags include every tag in that day's
`requires` list. `wears_per_wash` is the number of uses before washing. A
laundry point `3` means washable items reset after day 3 and are available clean
on day 4. Non-washable items never reset.

All selected clothes count toward packed weight and volume, including clothes
worn on the first day. Fixed items are always included. Users can model soap or
other laundry supplies as fixed items.

The detailed field table and a complete sample live in `docs/INPUT_FORMAT.md`.

## Output contract

`solve` writes one complete plan to standard output unless `--output` is given.
JSON output is versioned separately with `schema_version: 1`. Generated output
contains no timestamps or machine-specific paths.

The CLI exit contract is stable for v0.x:

| Exit | Meaning |
| ---: | --- |
| `0` | Input is valid (`check`) or a solution was produced (`solve`). |
| `2` | CLI usage, file, JSON, or schema validation error. |
| `3` | Valid input, but no capsule satisfies all requirements and limits. |

Human-readable diagnostics go to standard error. Normal results go to standard
output or the requested output file.

## Solver boundary

- 1 to 31 consecutive days, numbered from 1.
- At most 16 candidate wardrobe items for any one role.
- Positive integer weight and volume values, measured in grams and millilitres.
- At most 1 MiB of UTF-8 JSON input.

These bounds keep exhaustive subset selection exact and predictable without a
native solver dependency. Crossing a bound is an input error, not an
approximate result.

## Success criteria

The release is complete only when all of the following are true:

1. A test proves the solver chooses the lowest-weight feasible capsule.
2. A test proves a volume limit can force a heavier, smaller alternative.
3. A test proves a laundry point reduces the required clothing count.
4. A test proves missing tags produce exit code 3 rather than a fake plan.
5. Repeated solving of the same input is byte-for-byte deterministic.
6. Invalid fields, unknown fields, duplicate IDs, and ambiguous daily roles are
   rejected with exit code 2.
7. The real example passes `check`, produces Markdown and JSON plans, and fits
   both declared capacity limits.
8. Unit tests, lint, package build, zipapp smoke test, and release self-check run
   in CI from a clean checkout.
9. A public GitHub v0.1.0 release contains the wheel, source distribution,
   zipapp, and checksum manifest, and the documented acceptance commands pass.

