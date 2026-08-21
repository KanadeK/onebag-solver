# OneBag Solver v0.1.0

The first public release turns a measured wardrobe, itinerary, laundry plan,
fixed baggage, and bag limits into the lightest feasible clothing capsule plus a
complete day-by-day schedule.

Highlights:

- exact deterministic optimization, not AI suggestions;
- simultaneous weight and volume limits;
- tags, wear counts, washable/non-washable items, and laundry resets;
- strict JSON validation with distinct exit codes for bad input and no solution;
- human Markdown and machine JSON output;
- no account, network, API key, telemetry, or runtime dependency;
- wheel, source archive, and single-file `.pyz` with `SHA256SUMS`.

Try it:

```console
python onebag-solver-0.1.0.pyz check examples/tokyo-spring-week.json
python onebag-solver-0.1.0.pyz solve examples/tokyo-spring-week.json
```

See `README.md` for the complete example and acceptance commands.
