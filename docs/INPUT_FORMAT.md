# Input format v1

Input is a UTF-8 JSON object no larger than 1 MiB. Unknown or missing fields are
errors so a typo cannot silently change the optimization problem.

## Top level

| Field | Type | Constraint |
| --- | --- | --- |
| `schema_version` | integer | Exactly `1` |
| `trip` | object | See below |
| `wardrobe` | array | At least one candidate; at most 16 items for any one role |
| `fixed_items` | array | May be empty |

## `trip`

| Field | Type | Constraint |
| --- | --- | --- |
| `name` | string | Non-empty, at most 120 characters |
| `max_packed_weight_g` | integer | Greater than zero |
| `max_packed_volume_ml` | integer | Greater than zero |
| `laundry_after_days` | integer array | Unique, ascending, and before the final day |
| `days` | array | 1–31 consecutive days numbered from 1 |

A laundry value `3` means laundry occurs after day 3. Before day 4, usage counts
for every selected item with `washable: true` reset to zero. Counts for
non-washable items continue across the whole trip.

## Day and need

A day has `day`, `label`, and a non-empty `needs` array. Each need has:

| Field | Type | Constraint |
| --- | --- | --- |
| `role` | string | Lowercase token such as `top`, `bottom`, or `shoes` |
| `requires` | string array | Unique lowercase tags; may be empty |

A role may appear only once on a given day. Use distinct roles such as `base`,
`mid`, and `outer` when layers must be worn together.

## Wardrobe item

| Field | Type | Constraint |
| --- | --- | --- |
| `id` | string | Unique; lowercase letters/digits plus `.`, `_`, or `-`; max 64 |
| `name` | string | Non-empty, at most 120 characters |
| `role` | string | Must match the role it can fill |
| `weight_g` | integer | Greater than zero |
| `volume_ml` | integer | Greater than zero |
| `wears_per_wash` | integer | Greater than zero |
| `washable` | boolean | Whether laundry resets its usage count |
| `provides` | string array | Unique lowercase tags; may be empty |

An item is eligible for a need exactly when the roles match and
`need.requires ⊆ item.provides`.

## Fixed item

A fixed item has `id`, `name`, `weight_g`, and `volume_ml` under the same rules.
It is always included and consumes capacity before clothes are selected. Model a
laptop, passport, backpack, toiletries, or laundry supplies here.

## Minimal complete input

```json
{
  "schema_version": 1,
  "trip": {
    "name": "Two-day test",
    "max_packed_weight_g": 2000,
    "max_packed_volume_ml": 5000,
    "laundry_after_days": [],
    "days": [
      {
        "day": 1,
        "label": "Arrival",
        "needs": [{"role": "top", "requires": ["city"]}]
      },
      {
        "day": 2,
        "label": "Meeting",
        "needs": [{"role": "top", "requires": ["city", "smart"]}]
      }
    ]
  },
  "wardrobe": [
    {
      "id": "oxford",
      "name": "Oxford shirt",
      "role": "top",
      "weight_g": 240,
      "volume_ml": 750,
      "wears_per_wash": 2,
      "washable": true,
      "provides": ["city", "smart"]
    }
  ],
  "fixed_items": [
    {"id": "passport", "name": "Passport", "weight_g": 40, "volume_ml": 50}
  ]
}
```

Validate first, then solve:

```console
onebag-solver check trip.json
onebag-solver solve trip.json --format json --output plan.json
```

The result schema is versioned with `schema_version: 1` and contains selected
wardrobe details, fixed items, totals and remaining capacity, laundry points,
and every daily assignment. See
[`examples/tokyo-spring-week.plan.json`](../examples/tokyo-spring-week.plan.json)
for a complete result.
