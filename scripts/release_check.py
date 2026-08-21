from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src"
sys.path.insert(0, str(SOURCE))

from onebag_solver import __version__  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify release files and installed behavior"
    )
    parser.add_argument(
        "--dist-dir",
        default="dist",
        help="artifact directory relative to the repository (default: dist)",
    )
    args = parser.parse_args()
    dist_dir = Path(args.dist_dir)
    if not dist_dir.is_absolute():
        dist_dir = ROOT / dist_dir

    wheel = dist_dir / f"onebag_solver-{__version__}-py3-none-any.whl"
    source_archive = dist_dir / f"onebag_solver-{__version__}.tar.gz"
    zip_application = dist_dir / f"onebag-solver-{__version__}.pyz"
    checksum_manifest = dist_dir / "SHA256SUMS"
    artifacts = (zip_application, wheel, source_archive)
    for path in (*artifacts, checksum_manifest):
        if not path.is_file():
            raise SystemExit(f"missing release artifact: {path}")

    expected_hashes = {}
    for line in checksum_manifest.read_text(encoding="utf-8").splitlines():
        digest, filename = line.split("  ", 1)
        expected_hashes[filename] = digest
    if set(expected_hashes) != {path.name for path in artifacts}:
        raise SystemExit("SHA256SUMS does not list exactly the three release artifacts")
    for path in artifacts:
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected_hashes[path.name]:
            raise SystemExit(f"checksum mismatch: {path.name}")

    source_root = f"onebag_solver-{__version__}"
    required_source_files = {
        f"{source_root}/README.md",
        f"{source_root}/README.zh-CN.md",
        f"{source_root}/docs/INPUT_FORMAT.md",
        f"{source_root}/examples/tokyo-spring-week.json",
        f"{source_root}/scripts/build_release.py",
        f"{source_root}/tests/support.py",
    }
    with tarfile.open(source_archive, "r:gz") as archive:
        missing_source_files = required_source_files - set(archive.getnames())
    if missing_source_files:
        missing = ", ".join(sorted(missing_source_files))
        raise SystemExit(f"source archive is missing required files: {missing}")

    _run([sys.executable, str(zip_application), "--version"])
    _run(
        [
            sys.executable,
            str(zip_application),
            "check",
            str(ROOT / "examples" / "tokyo-spring-week.json"),
        ]
    )
    solved = _run(
        [
            sys.executable,
            str(zip_application),
            "solve",
            str(ROOT / "examples" / "tokyo-spring-week.json"),
            "--format",
            "json",
        ]
    )
    plan = json.loads(solved.stdout)
    if plan["totals"]["packed_weight_g"] > plan["limits"]["max_packed_weight_g"]:
        raise SystemExit("zipapp produced a plan above the weight limit")
    if plan["totals"]["packed_volume_ml"] > plan["limits"]["max_packed_volume_ml"]:
        raise SystemExit("zipapp produced a plan above the volume limit")
    assignment_count = sum(len(day["assignments"]) for day in plan["days"])
    if assignment_count != 26:
        raise SystemExit(
            f"example plan has {assignment_count} assignments; expected 26"
        )

    no_solution = _run(
        [
            sys.executable,
            str(zip_application),
            "solve",
            str(ROOT / "examples" / "impossible-formal-dinner.json"),
        ],
        expected_exit=3,
    )
    if "no feasible plan:" not in no_solution.stderr:
        raise SystemExit("zipapp did not explain the infeasible example")

    with tempfile.TemporaryDirectory(prefix="onebag-solver-check-") as directory:
        temporary = Path(directory)
        invalid_input = temporary / "invalid.json"
        invalid_input.write_text("{", encoding="utf-8")
        invalid = _run(
            [sys.executable, str(zip_application), "check", str(invalid_input)],
            expected_exit=2,
        )
        if "invalid input:" not in invalid.stderr:
            raise SystemExit("zipapp did not explain invalid JSON")

        installed = temporary / "installed"
        _run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "--no-deps",
                "--no-index",
                "--target",
                str(installed),
                str(wheel),
            ]
        )
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(installed)
        _run(
            [sys.executable, "-m", "onebag_solver", "--version"],
            environment=environment,
        )
        _run(
            [
                sys.executable,
                "-m",
                "onebag_solver",
                "check",
                str(ROOT / "examples" / "tokyo-spring-week.json"),
            ],
            environment=environment,
        )

    print(
        "RELEASE_CHECK_OK: checksums, zipapp success/failure paths, and wheel "
        "installation passed"
    )
    return 0


def _run(
    command: list[str],
    *,
    expected_exit: int = 0,
    environment: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        command,
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != expected_exit:
        raise SystemExit(
            f"command exited {result.returncode}, expected {expected_exit}: "
            f"{' '.join(command)}\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result


if __name__ == "__main__":
    raise SystemExit(main())
