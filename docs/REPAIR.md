# Failure diagnosis and repair

Do not skip a failing gate. Fix its stated cause, rerun that command, then
continue with the remaining acceptance commands.

## CLI exits 2: invalid input or usage

Run validation alone:

```console
onebag-solver check your-trip.json
```

Diagnostics start with a JSON path, for example:

```text
invalid input: $.wardrobe[2].weight_g: expected integer
```

Edit that field and rerun `check`. Common causes are an unknown/misspelled key,
duplicate item ID, duplicate role on one day, non-consecutive day number,
laundry on/after the final day, more than 16 candidates for one role, or a file
saved in a non-UTF-8 encoding.

If the output path cannot be written, choose an existing writable directory.
The command does not create missing parent directories.

## CLI exits 3: valid but infeasible

Exit 3 is not a parser failure. The diagnostic distinguishes a role that cannot
cover every required day from a global capacity conflict.

1. Run `check` to confirm the schema is valid.
2. For the named role, compare every day's `requires` tags with candidate
   `provides` tags.
3. Check whether `wears_per_wash` covers each segment between laundry points.
4. Check fixed-item totals, then the weight and volume left for clothing.
5. Correct the inventory/itinerary or change an actual trip limit; do not remove
   a real requirement merely to force exit 0.

`examples/impossible-formal-dinner.json` is an intentional exit-3 fixture.

## Imports or command not found

From the repository root:

```console
python -m pip install --no-deps -e .
python -m onebag_solver --version
```

If `onebag-solver` is still unavailable, use `python -m onebag_solver`; this
also avoids shell PATH caching after installation.

## Tests fail

Run the single reported module first, for example:

```console
python -m unittest tests.test_solver -v
```

Fix the first causal failure, then run the full suite:

```console
python -m unittest discover -s tests -v
```

Do not update an expected optimal result unless the product specification or
optimization order was intentionally changed and documented.

## Ruff fails

Inspect and apply Ruff's focused fixes:

```console
ruff check . --fix
ruff format .
git diff
python -m unittest discover -s tests -v
```

Commit only reviewed formatting or lint changes.

## Build tool missing or build fails

Install the pinned development tools and retry:

```console
python -m pip install -r requirements-dev.txt
python scripts/build_release.py
```

`build_release.py` refuses to overwrite an existing release artifact. Preserve
the old output by moving the entire local build directory, then retry:

```powershell
Move-Item -LiteralPath .\dist -Destination .\dist.previous
python scripts/build_release.py
```

Only do this when `dist.previous` does not already exist and `dist` contains a
prior OneBag Solver build.

## Release self-check fails

Run:

```console
python scripts/release_check.py
```

- `missing release artifact`: run the build first.
- `checksum mismatch`: rebuild all artifacts together; do not edit the manifest
  to match a damaged file.
- unexpected zipapp exit: reproduce with `python dist/onebag-solver-0.1.0.pyz`
  and the exact arguments printed by the check.
- wheel installation failure: run the printed local `pip install --no-index`
  command; it must not need a network dependency.

After a public tag workflow fails, fix on `main` and publish a new patch version.
Do not force-move a public release tag.

## CI fails but local checks pass

Open the failing GitHub Actions step and run its exact command locally with a
supported Python version. CI tests Python 3.11 and 3.14; syntax that works only
on the developer's Python is therefore rejected. A release tag is not complete
until the Release workflow creates the GitHub release and all four assets are
visible.
