from __future__ import annotations

import unittest

from onebag_solver.render import render_json, render_markdown
from onebag_solver.schema import parse_trip
from onebag_solver.solver import solve_trip
from tests.support import fixed_item, item, need, trip_data


class RenderTests(unittest.TestCase):
    def test_json_is_deterministic_and_ends_with_newline(self) -> None:
        plan = solve_trip(parse_trip(trip_data([[need()]], [item("tee")])))

        first = render_json(plan)
        second = render_json(plan)

        self.assertEqual(first, second)
        self.assertTrue(first.endswith("\n"))

    def test_markdown_contains_capacity_laundry_and_schedule(self) -> None:
        plan = solve_trip(
            parse_trip(
                trip_data(
                    [[need()], [need()]],
                    [item("tee", wears_per_wash=1)],
                    laundry_after_days=(1,),
                    fixed_items=[fixed_item("passport")],
                )
            )
        )

        output = render_markdown(plan)

        self.assertIn("Packed weight", output)
        self.assertIn("Passport", output)
        self.assertIn("Laundry after day 1", output)
        self.assertIn("### Day 2: Day 2", output)


if __name__ == "__main__":
    unittest.main()
