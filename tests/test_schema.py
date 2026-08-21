from __future__ import annotations

import unittest

from onebag_solver.schema import InputError, parse_trip
from tests.support import fixed_item, item, need, trip_data


class ParseTripTests(unittest.TestCase):
    def test_parses_valid_trip(self) -> None:
        parsed = parse_trip(
            trip_data(
                [[need("top", "city", "warm")]],
                [item("merino", provides=("city", "warm"))],
                fixed_items=[fixed_item("passport")],
            )
        )

        self.assertEqual(parsed.name, "Test trip")
        self.assertEqual(parsed.days[0].needs[0].requires, frozenset({"city", "warm"}))
        self.assertEqual(parsed.wardrobe[0].id, "merino")
        self.assertEqual(parsed.fixed_items[0].id, "passport")

    def test_rejects_unknown_field_with_json_path(self) -> None:
        data = trip_data([[need()]], [item("tee")])
        data["surprise"] = True

        with self.assertRaisesRegex(InputError, r"\$\.surprise: unknown field"):
            parse_trip(data)

    def test_rejects_duplicate_ids_across_all_items(self) -> None:
        data = trip_data(
            [[need()]],
            [item("same")],
            fixed_items=[fixed_item("same")],
        )

        with self.assertRaisesRegex(InputError, r"duplicate item id 'same'"):
            parse_trip(data)

    def test_rejects_duplicate_roles_on_one_day(self) -> None:
        data = trip_data([[need("top"), need("top", "warm")]], [item("tee")])

        with self.assertRaisesRegex(InputError, r"roles must be unique"):
            parse_trip(data)

    def test_rejects_more_than_sixteen_candidates_for_a_role(self) -> None:
        data = trip_data(
            [[need()]],
            [item(f"tee-{index}") for index in range(17)],
        )

        with self.assertRaisesRegex(InputError, r"role 'top' has 17 candidates"):
            parse_trip(data)

    def test_rejects_boolean_where_integer_is_required(self) -> None:
        data = trip_data([[need()]], [item("tee")])
        data["trip"]["max_packed_weight_g"] = True

        with self.assertRaisesRegex(
            InputError, r"max_packed_weight_g: expected integer"
        ):
            parse_trip(data)

    def test_rejects_nonconsecutive_days(self) -> None:
        data = trip_data([[need()], [need()]], [item("tee", wears_per_wash=2)])
        data["trip"]["days"][1]["day"] = 3

        with self.assertRaisesRegex(InputError, r"day: expected consecutive day 2"):
            parse_trip(data)


if __name__ == "__main__":
    unittest.main()
