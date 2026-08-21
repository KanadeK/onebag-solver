# Implementation sources

Only primary project documentation is used for implementation choices:

- [Python `argparse`](https://docs.python.org/3/library/argparse.html) — standard
  CLI parsing and the conventional exit code 2 for usage errors.
- [Python `zipapp`](https://docs.python.org/3/library/zipapp.html) — executable
  `.pyz` packaging with a package `__main__.py` entry point.
- [Python `unittest`](https://docs.python.org/3/library/unittest.html) — standard
  library discovery and command-line test execution.
- [Python Packaging User Guide: `pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
  — build-system, project metadata, and console-script layout.

These pages were checked on 2026-08-21. Product-opportunity sources are listed
separately in `docs/RESEARCH.md`.
