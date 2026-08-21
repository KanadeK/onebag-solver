from __future__ import annotations

import json

from onebag_solver.model import Plan


def render_json(plan: Plan) -> str:
    return json.dumps(plan.to_dict(), ensure_ascii=False, indent=2) + "\n"


def render_markdown(plan: Plan) -> str:
    names = {item.id: item.name for item in plan.selected_items}
    lines = [
        f"# OneBag plan: {_inline(plan.trip_name)}",
        "",
        f"- Packed weight: **{plan.total_weight_g:,} g** / "
        f"{plan.max_packed_weight_g:,} g "
        f"({plan.max_packed_weight_g - plan.total_weight_g:,} g remaining)",
        f"- Packed volume: **{plan.total_volume_ml:,} ml** / "
        f"{plan.max_packed_volume_ml:,} ml "
        f"({plan.max_packed_volume_ml - plan.total_volume_ml:,} ml remaining)",
        f"- Selected clothing: **{len(plan.selected_items)} items**",
        "",
        "## Selected wardrobe",
        "",
        "| Role | Item | Weight | Volume | Wears / wash |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    lines.extend(
        f"| `{item.role}` | {_cell(item.name)} (`{item.id}`) | "
        f"{item.weight_g:,} g | {item.volume_ml:,} ml | {item.wears_per_wash} |"
        for item in plan.selected_items
    )

    lines.extend(["", "## Fixed items", ""])
    if plan.fixed_items:
        lines.extend(
            [
                "| Item | Weight | Volume |",
                "| --- | ---: | ---: |",
                *(
                    f"| {_cell(item.name)} (`{item.id}`) | {item.weight_g:,} g | "
                    f"{item.volume_ml:,} ml |"
                    for item in plan.fixed_items
                ),
            ]
        )
    else:
        lines.append("_None._")

    lines.extend(["", "## Laundry", ""])
    if plan.laundry_after_days:
        lines.extend(
            f"- Laundry after day {day}; washable-item counters reset before day {day + 1}."
            for day in plan.laundry_after_days
        )
    else:
        lines.append("_No laundry planned._")

    assignments_by_day = {day.number: [] for day in plan.days}
    for assignment in plan.assignments:
        assignments_by_day[assignment.day].append(assignment)

    lines.extend(["", "## Daily schedule", ""])
    for day in plan.days:
        lines.extend([f"### Day {day.number}: {_inline(day.label)}", ""])
        for assignment in assignments_by_day[day.number]:
            requirements = ", ".join(
                f"`{tag}`" for tag in sorted(assignment.requires)
            )
            if not requirements:
                requirements = "no tags"
            lines.append(
                f"- `{assignment.role}`: {_inline(names[assignment.item_id])} "
                f"(`{assignment.item_id}`) — requires {requirements}"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _cell(value: str) -> str:
    return value.replace("\\", "\\\\").replace("|", "\\|")


def _inline(value: str) -> str:
    return value.replace("\r", " ").replace("\n", " ")

