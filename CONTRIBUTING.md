# Contributing

Thank you for improving OneBag Solver. Keep changes narrow and preserve the
distinction between invalid input (exit 2) and a valid infeasible trip (exit 3).

## Setup

```console
python -m venv .venv
# Activate the environment for your shell.
python -m pip install -r requirements-dev.txt
python -m pip install --no-deps -e .
```

## Before a pull request

```console
ruff check .
ruff format --check .
python -m unittest discover -s tests -v
onebag-solver check examples/tokyo-spring-week.json
```

Behavior changes need a failing test first. Changes to the v1 schema, CLI exit
codes, optimization order, or exactness boundary also need a product-spec update
and an architecture decision record. Do not add network calls, telemetry, or a
runtime dependency without an explicit proposal and demonstrated need.

Include one clear problem and solution per pull request. Never commit generated
`dist/` files, virtual environments, secrets, trip files containing personal
information, or unrelated formatting.
