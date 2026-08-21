from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from tests.support import item, need, trip_data

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_check_confirms_valid_input(self) -> None:
        result = self.run_cli_with_data("check", trip_data([[need()]], [item("tee")]))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OK: Test trip (1 day, 1 wardrobe candidate", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_solve_writes_versioned_json(self) -> None:
        result = self.run_cli_with_data(
            "solve",
            trip_data([[need()]], [item("tee")]),
            "--format",
            "json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["schema_version"], 1)
        self.assertEqual(output["selected_wardrobe"][0]["id"], "tee")
        self.assertEqual(output["days"][0]["assignments"][0]["item_id"], "tee")

    def test_solve_writes_human_markdown(self) -> None:
        result = self.run_cli_with_data(
            "solve", trip_data([[need()]], [item("tee")])
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("# OneBag plan: Test trip", result.stdout)
        self.assertIn("## Daily schedule", result.stdout)
        self.assertIn("Tee", result.stdout)

    def test_valid_but_infeasible_input_returns_three(self) -> None:
        result = self.run_cli_with_data(
            "solve",
            trip_data([[need("top", "formal")]], [item("tee")]),
            "--format",
            "json",
        )

        self.assertEqual(result.returncode, 3)
        self.assertEqual(result.stdout, "")
        self.assertIn("no feasible plan:", result.stderr)

    def test_invalid_json_returns_two(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "broken.json"
            input_path.write_text("{", encoding="utf-8")

            result = self.run_cli("check", str(input_path))

        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("invalid input: $: invalid JSON", result.stderr)

    def test_output_option_writes_file_without_plan_on_stdout(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "trip.json"
            output_path = Path(directory) / "plan.json"
            input_path.write_text(
                json.dumps(trip_data([[need()]], [item("tee")])), encoding="utf-8"
            )

            result = self.run_cli(
                "solve",
                str(input_path),
                "--format",
                "json",
                "--output",
                str(output_path),
            )

            written = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(written["selected_wardrobe"][0]["id"], "tee")

    def test_version_is_available_without_a_command(self) -> None:
        result = self.run_cli("--version")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "onebag-solver 0.1.0\n")

    def run_cli_with_data(
        self, command: str, data: dict[str, Any], *arguments: str
    ) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "trip.json"
            input_path.write_text(json.dumps(data), encoding="utf-8")
            return self.run_cli(command, str(input_path), *arguments)

    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(ROOT / "src")
        return subprocess.run(
            [sys.executable, "-m", "onebag_solver", *arguments],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )


if __name__ == "__main__":
    unittest.main()

