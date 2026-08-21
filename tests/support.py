from __future__ import annotations

from typing import Any


def item(
    item_id: str,
    *,
    role: str = "top",
    weight_g: int = 100,
    volume_ml: int = 300,
    wears_per_wash: int = 1,
    provides: tuple[str, ...] = ("city",),
    washable: bool = True,
) -> dict[str, Any]:
    return {
        "id": item_id,
        "name": item_id.replace("-", " ").title(),
        "role": role,
        "weight_g": weight_g,
        "volume_ml": volume_ml,
        "wears_per_wash": wears_per_wash,
        "washable": washable,
        "provides": list(provides),
    }


def trip_data(
    day_needs: list[list[dict[str, Any]]],
    wardrobe: list[dict[str, Any]],
    *,
    laundry_after_days: tuple[int, ...] = (),
    max_weight_g: int = 10_000,
    max_volume_ml: int = 20_000,
    fixed_items: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "trip": {
            "name": "Test trip",
            "max_packed_weight_g": max_weight_g,
            "max_packed_volume_ml": max_volume_ml,
            "laundry_after_days": list(laundry_after_days),
            "days": [
                {"day": index, "label": f"Day {index}", "needs": needs}
                for index, needs in enumerate(day_needs, start=1)
            ],
        },
        "wardrobe": wardrobe,
        "fixed_items": fixed_items or [],
    }


def need(role: str = "top", *requires: str) -> dict[str, Any]:
    return {"role": role, "requires": list(requires or ("city",))}


def fixed_item(
    item_id: str, *, weight_g: int = 100, volume_ml: int = 100
) -> dict[str, Any]:
    return {
        "id": item_id,
        "name": item_id.replace("-", " ").title(),
        "weight_g": weight_g,
        "volume_ml": volume_ml,
    }

