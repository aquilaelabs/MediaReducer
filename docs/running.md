# Running cleanups

## Dashboard

- **Storage** — free, used, and monitored library size, with ↻ to refresh.
- **Cleanup Targets** — configured headroom and cap; a breached target shows the
  ~GB a run would free.
- **Last Run** — outcome, trigger, current mode.
- **Run Controls** — Simulate, one-time Cleanup (confirms first, naming the ~GB),
  and Stop.
- **Detailed log** — streams the active or most recent run. Every log opens with
  a **RUN CONTEXT** block (mode, targets, disk and library size, which target is
  breached) — read that first when a run surprises you.
- **Marked & Eligible Deletions** — the standing plan: how many are marked, and
  how many are eligible behind them. Movies and seasons in one list.
- **Deleted history** — every real deletion and why it was picked. Erasable.

Buttons disable while setup is incomplete, a selected API is unhealthy, or a run
is active. Cleanup also ghosts while every space limit is satisfied. The tooltip
always says which.

The stepper and the log share five steps: **Checking**, **Reading library**,
**Scoring**, **Simulating**/**Deleting**, **Done**. Each prints how long it took,
and a step a run doesn't perform is greyed rather than ticked. A red × means the
dashboard says what failed and what to do; the log carries the same words on
`ABORT:`, the technical detail on `ABORT detail:`, and the stage on
`ABORT stage:`. Quote that stage name when reporting a problem.

## Run modes

**Simulate** scans, scores and logs exactly what would be deleted, deleting
nothing. It also writes the plan Cleanups work from: the whole eligible list in
deletion order, with only the entries needed to meet your targets **marked**.

**Cleanup** (the manual button) deletes to every breached target immediately, no
delay and no waiting for the schedule. Ghosted until a Simulate has shown you the
plan for your current settings.

**Automatic Cleanup** runs on its own; arming it always requires a Simulate
first. The scheduler then checks every 15 minutes:

- Headroom and Library Size Cap cleanups run at most once a day at your **Daily
  run time**. On a day nothing needs deleting, that slot runs a maintenance
  Simulate instead, so the plan stays fresh.
- **Redline** fires on any check that finds free space below the floor.
- **Deletion delay** holds daily deletions; a run marks candidates and a later
  run deletes each as it comes due.
- **The marked list keeps itself current** — every 15 minutes it drops entries
  whose files are gone, that you protected, or that a recent watch pulled out of
  the running, and marks more or fewer as the library changes.
- **The plan stays matched to your config.** Scoring, filter and threshold
  changes rebuild it in place from the last scan. Changing *monitored paths*
  still needs a Simulate.
- **Time zone** is the clock all of this runs on. Auto follows the container
  clock, often UTC.

Stopping or restarting mid-run is safe: the engine finishes the file it is on,
records it, and shuts down cleanly. If your thresholds stop being safe while
armed — say a bulk copy pushes the cap past the safety percentage — the
scheduler returns to Monitor Only and tells you why.

## TV cleanup

TV works in **whole seasons**, never individual episodes. Movies and TV share
one pool: the same monitored paths, the same space triggers, and one deletion
order on the same 0–100 scale.

The inventory — every show, its seasons, episode counts and on-disk sizes —
comes from your media servers (Jellyfin and/or Plex, title-merged when both
watch the same library); watch history comes from Jellyfin and Tautulli.
**Sonarr is optional and cleanup-only**: it never supplies inventory, and is only
asked to unmonitor a season before deletion.

With a media server connected, TV cleanup on, and a Headroom target or Library
Size Cap armed, every run handles seasons right before movies. It refreshes from
the live servers (if any configured source fails to answer, the season side
aborts without touching a file) and rebuilds the season plan; the run's scan
then merges that plan with the freshly scored movies into one worst-first
order, and the covering prefix of the pool's deficit decides the split.
Seasons in that stretch are **marked**; the movies in it stay the movie
cleanup's job — the two sides split one deficit, never double-covering it.

Under Automatic Cleanup, due marks the current split still takes are deleted
and recorded in `deleted.log`. With **Optional Sonarr cleanup** on the season
is unmonitored first — a refusal from Sonarr leaves it intact and still marked
— and Sonarr is asked to rescan afterwards.

A season leaves the marked list the moment the plan stops taking it: the cap was
raised, the show got protected or favorited, someone started watching, or enough
space came back.

## Debug mode

**Debug mode** (Advanced) adds buttons that dump raw connection and run state
into copyable popups, a **Debug Cleanup** that runs a real cleanup tick against
the marked queue without deleting anything, and a notification preview showing
what your alerts would say. It can only be turned on while Scheduler Mode is
Paused or Monitor Only. **Download report** builds a diagnostic snapshot safe to
attach to a bug report — titles, hosts, keys, paths and IPs are scrubbed or
replaced with anonymous tokens.
