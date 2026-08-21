from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
import tempfile
import zipapp
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src"
sys.path.insert(0, str(SOURCE))

from onebag_solver import __version__  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build all OneBag Solver release files"
    )
    parser.add_argument(
        "--output-dir",
        default="dist",
        help="artifact directory relative to the repository (default: dist)",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = ROOT / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    wheel = output_dir / f"onebag_solver-{__version__}-py3-none-any.whl"
    source_archive = output_dir / f"onebag_solver-{__version__}.tar.gz"
    zip_application = output_dir / f"onebag-solver-{__version__}.pyz"
    checksum_manifest = output_dir / "SHA256SUMS"
    existing = [
        path
        for path in (wheel, source_archive, zip_application, checksum_manifest)
        if path.exists()
    ]
    if existing:
        names = ", ".join(path.name for path in existing)
        raise SystemExit(f"release output already exists: {names}")

    subprocess.run(
        [sys.executable, "-m", "build", "--outdir", str(output_dir)],
        cwd=ROOT,
        check=True,
    )
    if not wheel.is_file() or not source_archive.is_file():
        raise SystemExit(
            "package build did not create the expected wheel and source archive"
        )

    with tempfile.TemporaryDirectory(prefix="onebag-solver-zipapp-") as directory:
        stage = Path(directory)
        shutil.copytree(
            SOURCE / "onebag_solver",
            stage / "onebag_solver",
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        shutil.copyfile(ROOT / "scripts" / "zipapp_main.py", stage / "__main__.py")
        zipapp.create_archive(
            stage,
            target=zip_application,
            interpreter="/usr/bin/env python3",
            compressed=True,
        )

    artifacts = (zip_application, wheel, source_archive)
    checksum_manifest.write_text(
        "".join(
            f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n"
            for path in artifacts
        ),
        encoding="utf-8",
        newline="\n",
    )
    print("Built release artifacts:")
    for path in (*artifacts, checksum_manifest):
        print(f"- {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
