# Command line

`cli.py` is a thin client for the running service — it calls the same API the
GUI does, so every command goes through identical validation, safety gates and
run state. The CLI and the browser are interchangeable.

```bash
python3 cli.py status                       # dashboard summary
python3 cli.py connections autodetect       # detect + save API keys
python3 cli.py dirs                         # browse library folders
python3 cli.py simulate                     # preview deletions (streams live)
python3 cli.py cleanup --yes                # delete to your thresholds now
python3 cli.py config get                   # print the config (or one KEY)
python3 cli.py config set HEADROOM_GB=500 RUN_MODE=paused
python3 cli.py scoring set SCORE_BALANCE=80 MOVIE_CLEANUP_ENABLED=true
python3 cli.py queue                        # the marked & eligible plan
python3 cli.py history                      # deletion history
python3 cli.py notify test                  # test the configured notifications
python3 cli.py logs --section summary       # print a run-log section
```

Inside the container it is on the PATH as `mediareducer`, with `mr` as a short
alias:

```bash
docker exec -it mediareducer mr status
docker exec -it mediareducer mr config set HEADROOM_GB=500
```

The service URL defaults to `http://127.0.0.1:7474`; override with `--url` or
`MEDIAREDUCER_URL`. Add `--json` for machine-readable output. `simulate`,
`cleanup` and `debug-cleanup` stream progress until the run finishes (Ctrl-C
detaches; the run continues). `cleanup` confirms unless you pass `--yes`.
`--help` works on every command.
