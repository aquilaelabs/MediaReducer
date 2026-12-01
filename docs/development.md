# Development

## Tests

`tests/run_tests.sh` runs the unit and scoring-parity suites (hermetic, no
network). `--integration` adds the full run pipeline over real HTTP against mock
servers; `--e2e` adds the browser tests. See [tests/README.md](../tests/README.md).

[architecture.md](architecture.md) maps how `app.py` and `engine.py` fit
together: run modes, the request-to-run flow, plan currency, the deletion-delay
model, and the state files.
