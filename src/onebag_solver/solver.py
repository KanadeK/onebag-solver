from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from onebag_solver.model import Assignment, Plan, TripInput, WardrobeItem


class NoSolutionError(RuntimeError):
    """A valid trip has no feasible wardrobe plan."""


@dataclass(frozen=True, slots=True)
class _Candidate:
    items: tuple[WardrobeItem, ...]
    assignments: tuple[Assignment, ...]
    weight_g: int
    volume_ml: int

    @property
    def ids(self) -> tuple[str, ...]:
        return tuple(sorted(item.id for item in self.items))

    @property
    def count(self) -> int:
        return len(self.items)


def solve_trip(trip: TripInput) -> Plan:
    fixed_weight = sum(item.weight_g for item in trip.fixed_items)
    fixed_volume = sum(item.volume_ml for item in trip.fixed_items)
    weight_budget = trip.max_packed_weight_g - fixed_weight
    volume_budget = trip.max_packed_volume_ml - fixed_volume
    if weight_budget < 0 or volume_budget < 0:
        raise NoSolutionError("fixed items exceed the trip's capacity limits")

    required_roles = sorted({need.role for day in trip.days for need in day.needs})
    fronts: list[list[_Candidate]] = []
    for role in required_roles:
        role_items = tuple(item for item in trip.wardrobe if item.role == role)
        if _schedule_role(trip, role, role_items) is None:
            raise NoSolutionError(f"role '{role}' cannot cover every required day")
        front = _role_front(trip, role, role_items, weight_budget, volume_budget)
        if not front:
            raise NoSolutionError(
                f"role '{role}' has coverage but exceeds the remaining capacity"
            )
        fronts.append(front)

    combined = [_Candidate((), (), 0, 0)]
    for front in fronts:
        next_candidates: list[_Candidate] = []
        for partial in combined:
            for role_candidate in front:
                weight = partial.weight_g + role_candidate.weight_g
                volume = partial.volume_ml + role_candidate.volume_ml
                if weight > weight_budget or volume > volume_budget:
                    continue
                candidate = _Candidate(
                    items=tuple(
                        sorted(partial.items + role_candidate.items, key=lambda x: x.id)
                    ),
                    assignments=tuple(
                        sorted(
                            partial.assignments + role_candidate.assignments,
                            key=lambda assignment: (
                                assignment.day,
                                assignment.role,
                                assignment.item_id,
                            ),
                        )
                    ),
                    weight_g=weight,
                    volume_ml=volume,
                )
                _insert_nondominated(next_candidates, candidate)
        combined = next_candidates
        if not combined:
            raise NoSolutionError("no capsule fits both capacity limits")

    best = min(combined, key=_objective)
    return Plan(
        trip_name=trip.name,
        max_packed_weight_g=trip.max_packed_weight_g,
        max_packed_volume_ml=trip.max_packed_volume_ml,
        laundry_after_days=trip.laundry_after_days,
        days=trip.days,
        selected_items=best.items,
        fixed_items=trip.fixed_items,
        assignments=best.assignments,
    )


def _role_front(
    trip: TripInput,
    role: str,
    role_items: tuple[WardrobeItem, ...],
    weight_budget: int,
    volume_budget: int,
) -> list[_Candidate]:
    front: list[_Candidate] = []
    for subset_size in range(1, len(role_items) + 1):
        for subset in combinations(role_items, subset_size):
            weight = sum(item.weight_g for item in subset)
            volume = sum(item.volume_ml for item in subset)
            if weight > weight_budget or volume > volume_budget:
                continue
            potential = _Candidate(
                items=subset,
                assignments=(),
                weight_g=weight,
                volume_ml=volume,
            )
            if any(_dominates(existing, potential) for existing in front):
                continue
            assignments = _schedule_role(trip, role, subset)
            if assignments is None:
                continue
            _insert_nondominated(
                front,
                _Candidate(
                    items=subset,
                    assignments=assignments,
                    weight_g=weight,
                    volume_ml=volume,
                ),
            )
    return sorted(front, key=_objective)


def _schedule_role(
    trip: TripInput,
    role: str,
    items: tuple[WardrobeItem, ...],
) -> tuple[Assignment, ...] | None:
    item_order = tuple(sorted(items, key=lambda item: item.id))
    role_needs = tuple(
        (day, need) for day in trip.days for need in day.needs if need.role == role
    )
    if not role_needs:
        return ()

    laundry_days = frozenset(trip.laundry_after_days)
    segment_by_day: dict[int, int] = {}
    segment = 0
    for day in trip.days:
        segment_by_day[day.number] = segment
        if day.number in laundry_days:
            segment += 1

    needs_per_segment: dict[int, int] = {}
    for day, _ in role_needs:
        day_segment = segment_by_day[day.number]
        needs_per_segment[day_segment] = needs_per_segment.get(day_segment, 0) + 1

    slots: list[tuple[int, int]] = []
    for item_index, item in enumerate(item_order):
        if item.washable:
            for item_segment, need_count in sorted(needs_per_segment.items()):
                slots.extend(
                    (item_index, item_segment)
                    for _ in range(min(item.wears_per_wash, need_count))
                )
        else:
            slots.extend(
                (item_index, -1)
                for _ in range(min(item.wears_per_wash, len(role_needs)))
            )
    if len(slots) < len(role_needs):
        return None

    eligible_slots: list[tuple[int, ...]] = []
    for day, need in role_needs:
        day_segment = segment_by_day[day.number]
        eligible = tuple(
            slot_index
            for slot_index, (item_index, item_segment) in enumerate(slots)
            if (item_segment == -1 or item_segment == day_segment)
            and need.requires.issubset(item_order[item_index].provides)
        )
        if not eligible:
            return None
        eligible_slots.append(eligible)

    matched_need_by_slot: list[int | None] = [None] * len(slots)

    def augment(need_index: int, visited_slots: set[int]) -> bool:
        for slot_index in eligible_slots[need_index]:
            if slot_index in visited_slots:
                continue
            visited_slots.add(slot_index)
            previous_need = matched_need_by_slot[slot_index]
            if previous_need is None or augment(previous_need, visited_slots):
                matched_need_by_slot[slot_index] = need_index
                return True
        return False

    need_order = sorted(
        range(len(role_needs)),
        key=lambda index: (len(eligible_slots[index]), role_needs[index][0].number),
    )
    for need_index in need_order:
        if not augment(need_index, set()):
            return None

    item_by_need: list[int | None] = [None] * len(role_needs)
    for slot_index, need_index in enumerate(matched_need_by_slot):
        if need_index is not None:
            item_by_need[need_index] = slots[slot_index][0]

    return tuple(
        Assignment(
            day=day.number,
            day_label=day.label,
            role=role,
            requires=need.requires,
            item_id=item_order[item_by_need[index]].id,
        )
        for index, (day, need) in enumerate(role_needs)
    )


def _insert_nondominated(front: list[_Candidate], candidate: _Candidate) -> None:
    if any(_dominates(existing, candidate) for existing in front):
        return
    front[:] = [existing for existing in front if not _dominates(candidate, existing)]
    front.append(candidate)


def _dominates(left: _Candidate, right: _Candidate) -> bool:
    metrics_no_worse = (
        left.weight_g <= right.weight_g
        and left.volume_ml <= right.volume_ml
        and left.count <= right.count
    )
    if not metrics_no_worse:
        return False
    metrics_better = (
        left.weight_g < right.weight_g
        or left.volume_ml < right.volume_ml
        or left.count < right.count
    )
    return metrics_better or (
        left.weight_g == right.weight_g
        and left.volume_ml == right.volume_ml
        and left.count == right.count
        and left.ids <= right.ids
    )


def _objective(candidate: _Candidate) -> tuple[int, int, int, tuple[str, ...]]:
    return candidate.weight_g, candidate.volume_ml, candidate.count, candidate.ids
