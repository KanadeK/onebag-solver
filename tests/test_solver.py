from __future__ import annotations

import unittest

from onebag_solver.schema import parse_trip
from onebag_solver.solver import NoSolutionError, solve_trip
from tests.support import fixed_item, item, need, trip_data


class SolveTripTests(unittest.TestCase):
    def test_minimizes_weight_before_clothing_count(self) -> None:
        trip = parse_trip(
            trip_data(
                [[need()], [need()], [need()]],
                [
                    item("merino", weight_g=180, wears_per_wash=3),
                    item("tee-a", weight_g=80, wears_per_wash=2),
                    item("tee-b", weight_g=80, wears_per_wash=1),
                ],
            )
        )

        plan = solve_trip(trip)

        self.assertEqual(plan.selected_item_ids, ("tee-a", "tee-b"))
        self.assertEqual(plan.total_weight_g, 160)
        self.assertEqual(len(plan.assignments), 3)

    def test_volume_limit_can_force_heavier_smaller_item(self) -> None:
        trip = parse_trip(
            trip_data(
                [[need()]],
                [
                    item("airy", weight_g=100, volume_ml=600),
                    item("compact", weight_g=140, volume_ml=300),
                ],
                max_volume_ml=400,
            )
        )

        plan = solve_trip(trip)

        self.assertEqual(plan.selected_item_ids, ("compact",))

    def test_laundry_reset_reduces_selected_clothing(self) -> None:
        wardrobe = [
            item("tee-a", wears_per_wash=2),
            item("tee-b", wears_per_wash=2),
        ]
        needs = [[need()], [need()], [need()], [need()]]

        without_laundry = solve_trip(parse_trip(trip_data(needs, wardrobe)))
        with_laundry = solve_trip(
            parse_trip(trip_data(needs, wardrobe, laundry_after_days=(2,)))
        )

        self.assertEqual(without_laundry.selected_item_ids, ("tee-a", "tee-b"))
        self.assertEqual(with_laundry.selected_item_ids, ("tee-a",))

    def test_nonwashable_item_does_not_reset_at_laundry(self) -> None:
        trip = parse_trip(
            trip_data(
                [[need()], [need()]],
                [item("jacket", wears_per_wash=1, washable=False)],
                laundry_after_days=(1,),
            )
        )

        with self.assertRaises(NoSolutionError):
            solve_trip(trip)

    def test_missing_required_tag_has_no_solution(self) -> None:
        trip = parse_trip(
            trip_data([[need("top", "formal")]], [item("casual", provides=("city",))])
        )

        with self.assertRaises(NoSolutionError):
            solve_trip(trip)

    def test_equal_items_use_id_as_deterministic_tie_breaker(self) -> None:
        trip = parse_trip(
            trip_data(
                [[need()]],
                [item("zulu"), item("alpha")],
            )
        )

        first = solve_trip(trip)
        second = solve_trip(trip)

        self.assertEqual(first.selected_item_ids, ("alpha",))
        self.assertEqual(first.to_dict(), second.to_dict())

    def test_fixed_items_consume_capacity_and_appear_in_total(self) -> None:
        trip = parse_trip(
            trip_data(
                [[need()]],
                [item("tee", weight_g=50, volume_ml=100)],
                max_weight_g=120,
                fixed_items=[fixed_item("passport-kit", weight_g=60, volume_ml=20)],
            )
        )

        plan = solve_trip(trip)

        self.assertEqual(plan.total_weight_g, 110)
        self.assertEqual(plan.fixed_item_ids, ("passport-kit",))

    def test_capacity_can_make_valid_trip_infeasible(self) -> None:
        trip = parse_trip(
            trip_data(
                [[need()]],
                [item("tee", weight_g=70)],
                max_weight_g=120,
                fixed_items=[fixed_item("electronics", weight_g=60)],
            )
        )

        with self.assertRaises(NoSolutionError):
            solve_trip(trip)

    def test_documented_sixteen_item_thirty_one_day_boundary(self) -> None:
        trip = parse_trip(
            trip_data(
                [[need()] for _ in range(31)],
                [item(f"tee-{index:02}", wears_per_wash=2) for index in range(16)],
            )
        )

        plan = solve_trip(trip)

        self.assertEqual(len(plan.selected_items), 16)
        self.assertEqual(len(plan.assignments), 31)

    def test_role_capacity_error_is_distinct_from_tag_coverage_error(self) -> None:
        trip = parse_trip(
            trip_data(
                [[need()]],
                [item("heavy-tee", weight_g=200)],
                max_weight_g=100,
            )
        )

        with self.assertRaisesRegex(NoSolutionError, r"has coverage but exceeds"):
            solve_trip(trip)


if __name__ == "__main__":
    unittest.main()
