from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from onebag_solver.model import Day, FixedItem, Need, TripInput, WardrobeItem

MAX_INPUT_BYTES = 1024 * 1024
MAX_DAYS = 31
MAX_ITEMS_PER_ROLE = 16

_TOKEN_PATTERN = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")
_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")


class InputError(ValueError):
    """The input file or its schema is invalid."""


def load_trip(path: str | Path) -> TripInput:
    input_path = Path(path)
    try:
        if input_path.stat().st_size > MAX_INPUT_BYTES:
            raise InputError(f"$: input exceeds {MAX_INPUT_BYTES} bytes")
        text = input_path.read_text(encoding="utf-8")
    except OSError as error:
        raise InputError(f"$: cannot read {input_path}: {error}") from error
    except UnicodeDecodeError as error:
        raise InputError(f"$: input is not valid UTF-8: {error}") from error

    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise InputError(
            f"$: invalid JSON at line {error.lineno}, column {error.colno}: {error.msg}"
        ) from error
    return parse_trip(data)


def parse_trip(data: Any) -> TripInput:
    root = _object(data, "$", {"schema_version", "trip", "wardrobe", "fixed_items"})

    schema_version = _integer(root["schema_version"], "$.schema_version", minimum=1)
    if schema_version != 1:
        raise InputError("$.schema_version: only version 1 is supported")

    trip_data = _object(
        root["trip"],
        "$.trip",
        {
            "name",
            "max_packed_weight_g",
            "max_packed_volume_ml",
            "laundry_after_days",
            "days",
        },
    )
    name = _text(trip_data["name"], "$.trip.name")
    max_weight = _integer(
        trip_data["max_packed_weight_g"],
        "$.trip.max_packed_weight_g",
        minimum=1,
    )
    max_volume = _integer(
        trip_data["max_packed_volume_ml"],
        "$.trip.max_packed_volume_ml",
        minimum=1,
    )
    days = _parse_days(trip_data["days"])
    laundry = _parse_laundry(trip_data["laundry_after_days"], len(days))
    wardrobe = _parse_wardrobe(root["wardrobe"])
    fixed_items = _parse_fixed_items(root["fixed_items"])

    all_ids = [item.id for item in wardrobe] + [item.id for item in fixed_items]
    duplicate_ids = sorted(item_id for item_id in set(all_ids) if all_ids.count(item_id) > 1)
    if duplicate_ids:
        raise InputError(f"$: duplicate item id '{duplicate_ids[0]}'")

    role_counts: dict[str, int] = {}
    for wardrobe_item in wardrobe:
        role_counts[wardrobe_item.role] = role_counts.get(wardrobe_item.role, 0) + 1
    for role, count in sorted(role_counts.items()):
        if count > MAX_ITEMS_PER_ROLE:
            raise InputError(
                f"$.wardrobe: role '{role}' has {count} candidates; "
                f"maximum is {MAX_ITEMS_PER_ROLE}"
            )

    return TripInput(
        name=name,
        max_packed_weight_g=max_weight,
        max_packed_volume_ml=max_volume,
        laundry_after_days=laundry,
        days=days,
        wardrobe=tuple(sorted(wardrobe, key=lambda item: item.id)),
        fixed_items=tuple(sorted(fixed_items, key=lambda item: item.id)),
    )


def _parse_days(value: Any) -> tuple[Day, ...]:
    values = _list(value, "$.trip.days")
    if not 1 <= len(values) <= MAX_DAYS:
        raise InputError(f"$.trip.days: expected 1 to {MAX_DAYS} days")

    days: list[Day] = []
    for index, raw_day in enumerate(values):
        path = f"$.trip.days[{index}]"
        day_data = _object(raw_day, path, {"day", "label", "needs"})
        expected_day = index + 1
        day_number = _integer(day_data["day"], f"{path}.day", minimum=1)
        if day_number != expected_day:
            raise InputError(f"{path}.day: expected consecutive day {expected_day}")
        label = _text(day_data["label"], f"{path}.label")
        raw_needs = _list(day_data["needs"], f"{path}.needs")
        if not raw_needs:
            raise InputError(f"{path}.needs: expected at least one daily need")

        needs: list[Need] = []
        for need_index, raw_need in enumerate(raw_needs):
            need_path = f"{path}.needs[{need_index}]"
            need_data = _object(raw_need, need_path, {"role", "requires"})
            needs.append(
                Need(
                    role=_token(need_data["role"], f"{need_path}.role"),
                    requires=_tags(need_data["requires"], f"{need_path}.requires"),
                )
            )
        roles = [need.role for need in needs]
        if len(roles) != len(set(roles)):
            raise InputError(f"{path}.needs: roles must be unique within a day")
        days.append(Day(number=day_number, label=label, needs=tuple(needs)))
    return tuple(days)


def _parse_laundry(value: Any, day_count: int) -> tuple[int, ...]:
    values = _list(value, "$.trip.laundry_after_days")
    laundry = tuple(
        _integer(raw_day, f"$.trip.laundry_after_days[{index}]", minimum=1)
        for index, raw_day in enumerate(values)
    )
    if tuple(sorted(set(laundry))) != laundry:
        raise InputError("$.trip.laundry_after_days: expected unique ascending days")
    if laundry and laundry[-1] >= day_count:
        raise InputError(
            "$.trip.laundry_after_days: each laundry point must be before the final day"
        )
    return laundry


def _parse_wardrobe(value: Any) -> tuple[WardrobeItem, ...]:
    values = _list(value, "$.wardrobe")
    if not values:
        raise InputError("$.wardrobe: expected at least one candidate item")

    items: list[WardrobeItem] = []
    fields = {
        "id",
        "name",
        "role",
        "weight_g",
        "volume_ml",
        "wears_per_wash",
        "washable",
        "provides",
    }
    for index, raw_item in enumerate(values):
        path = f"$.wardrobe[{index}]"
        item_data = _object(raw_item, path, fields)
        items.append(
            WardrobeItem(
                id=_item_id(item_data["id"], f"{path}.id"),
                name=_text(item_data["name"], f"{path}.name"),
                role=_token(item_data["role"], f"{path}.role"),
                weight_g=_integer(
                    item_data["weight_g"], f"{path}.weight_g", minimum=1
                ),
                volume_ml=_integer(
                    item_data["volume_ml"], f"{path}.volume_ml", minimum=1
                ),
                wears_per_wash=_integer(
                    item_data["wears_per_wash"],
                    f"{path}.wears_per_wash",
                    minimum=1,
                ),
                washable=_boolean(item_data["washable"], f"{path}.washable"),
                provides=_tags(item_data["provides"], f"{path}.provides"),
            )
        )
    return tuple(items)


def _parse_fixed_items(value: Any) -> tuple[FixedItem, ...]:
    values = _list(value, "$.fixed_items")
    items: list[FixedItem] = []
    fields = {"id", "name", "weight_g", "volume_ml"}
    for index, raw_item in enumerate(values):
        path = f"$.fixed_items[{index}]"
        item_data = _object(raw_item, path, fields)
        items.append(
            FixedItem(
                id=_item_id(item_data["id"], f"{path}.id"),
                name=_text(item_data["name"], f"{path}.name"),
                weight_g=_integer(
                    item_data["weight_g"], f"{path}.weight_g", minimum=1
                ),
                volume_ml=_integer(
                    item_data["volume_ml"], f"{path}.volume_ml", minimum=1
                ),
            )
        )
    return tuple(items)


def _object(value: Any, path: str, fields: set[str]) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise InputError(f"{path}: expected object")
    missing = sorted(fields - value.keys())
    if missing:
        raise InputError(f"{path}.{missing[0]}: missing required field")
    unknown = sorted(value.keys() - fields)
    if unknown:
        raise InputError(f"{path}.{unknown[0]}: unknown field")
    return value


def _list(value: Any, path: str) -> list[Any]:
    if not isinstance(value, list):
        raise InputError(f"{path}: expected array")
    return value


def _text(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{path}: expected non-empty string")
    if len(value) > 120:
        raise InputError(f"{path}: expected at most 120 characters")
    return value


def _token(value: Any, path: str) -> str:
    if not isinstance(value, str) or not _TOKEN_PATTERN.fullmatch(value):
        raise InputError(
            f"{path}: expected lowercase token matching {_TOKEN_PATTERN.pattern}"
        )
    return value


def _item_id(value: Any, path: str) -> str:
    if not isinstance(value, str) or not _ID_PATTERN.fullmatch(value):
        raise InputError(f"{path}: expected item id matching {_ID_PATTERN.pattern}")
    return value


def _tags(value: Any, path: str) -> frozenset[str]:
    values = _list(value, path)
    tags = tuple(_token(tag, f"{path}[{index}]") for index, tag in enumerate(values))
    if len(tags) != len(set(tags)):
        raise InputError(f"{path}: tags must be unique")
    return frozenset(tags)


def _integer(value: Any, path: str, *, minimum: int) -> int:
    if type(value) is not int:
        raise InputError(f"{path}: expected integer")
    if value < minimum:
        raise InputError(f"{path}: expected integer >= {minimum}")
    return value


def _boolean(value: Any, path: str) -> bool:
    if type(value) is not bool:
        raise InputError(f"{path}: expected boolean")
    return value

