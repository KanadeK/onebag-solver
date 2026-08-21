from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class Need:
    role: str
    requires: frozenset[str]


@dataclass(frozen=True, slots=True)
class Day:
    number: int
    label: str
    needs: tuple[Need, ...]


@dataclass(frozen=True, slots=True)
class WardrobeItem:
    id: str
    name: str
    role: str
    weight_g: int
    volume_ml: int
    wears_per_wash: int
    washable: bool
    provides: frozenset[str]


@dataclass(frozen=True, slots=True)
class FixedItem:
    id: str
    name: str
    weight_g: int
    volume_ml: int


@dataclass(frozen=True, slots=True)
class TripInput:
    name: str
    max_packed_weight_g: int
    max_packed_volume_ml: int
    laundry_after_days: tuple[int, ...]
    days: tuple[Day, ...]
    wardrobe: tuple[WardrobeItem, ...]
    fixed_items: tuple[FixedItem, ...]


@dataclass(frozen=True, slots=True)
class Assignment:
    day: int
    day_label: str
    role: str
    requires: frozenset[str]
    item_id: str


@dataclass(frozen=True, slots=True)
class Plan:
    trip_name: str
    max_packed_weight_g: int
    max_packed_volume_ml: int
    laundry_after_days: tuple[int, ...]
    days: tuple[Day, ...]
    selected_items: tuple[WardrobeItem, ...]
    fixed_items: tuple[FixedItem, ...]
    assignments: tuple[Assignment, ...]

    @property
    def selected_item_ids(self) -> tuple[str, ...]:
        return tuple(item.id for item in self.selected_items)

    @property
    def fixed_item_ids(self) -> tuple[str, ...]:
        return tuple(item.id for item in self.fixed_items)

    @property
    def total_weight_g(self) -> int:
        return sum(item.weight_g for item in self.selected_items) + sum(
            item.weight_g for item in self.fixed_items
        )

    @property
    def total_volume_ml(self) -> int:
        return sum(item.volume_ml for item in self.selected_items) + sum(
            item.volume_ml for item in self.fixed_items
        )

    def to_dict(self) -> dict[str, Any]:
        item_names = {item.id: item.name for item in self.selected_items}
        assignments_by_day: dict[int, list[Assignment]] = {
            day.number: [] for day in self.days
        }
        for assignment in self.assignments:
            assignments_by_day[assignment.day].append(assignment)

        return {
            "schema_version": 1,
            "trip_name": self.trip_name,
            "selected_wardrobe": [
                {
                    "id": item.id,
                    "name": item.name,
                    "role": item.role,
                    "weight_g": item.weight_g,
                    "volume_ml": item.volume_ml,
                    "wears_per_wash": item.wears_per_wash,
                    "washable": item.washable,
                    "provides": sorted(item.provides),
                }
                for item in self.selected_items
            ],
            "fixed_items": [
                {
                    "id": item.id,
                    "name": item.name,
                    "weight_g": item.weight_g,
                    "volume_ml": item.volume_ml,
                }
                for item in self.fixed_items
            ],
            "totals": {
                "packed_weight_g": self.total_weight_g,
                "packed_volume_ml": self.total_volume_ml,
                "remaining_weight_g": (
                    self.max_packed_weight_g - self.total_weight_g
                ),
                "remaining_volume_ml": (
                    self.max_packed_volume_ml - self.total_volume_ml
                ),
            },
            "limits": {
                "max_packed_weight_g": self.max_packed_weight_g,
                "max_packed_volume_ml": self.max_packed_volume_ml,
            },
            "laundry_after_days": list(self.laundry_after_days),
            "days": [
                {
                    "day": day.number,
                    "label": day.label,
                    "assignments": [
                        {
                            "role": assignment.role,
                            "requires": sorted(assignment.requires),
                            "item_id": assignment.item_id,
                            "item_name": item_names[assignment.item_id],
                        }
                        for assignment in assignments_by_day[day.number]
                    ],
                }
                for day in self.days
            ],
        }

