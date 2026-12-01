"""A scan whose watch history has collapsed stops before it can delete on it.

A Tautulli reinstall, a reset of its database, or a media server pointed at a
fresh one hands back the whole catalogue with every play count at 0. A scan
that believed it scored every loved movie as never watched and put it first in
line, with only the deletion delay between that and the disk.

What this pins:
  • the comparison counts only movies both scans know, so a library that shrank
    (or a monitored path that was removed) is not mistaken for lost history;
  • too little history to judge (under the floor) never stops a run;
  • a collapse stops a Cleanup with a message saying nothing was deleted and
    what to do, and leaves the last snapshot as it was;
  • a Simulate accepts the drop: it logs it and lets the scan write the new
    snapshot, which later runs compare with."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tmpout  # noqa: E402
_OUT = _tmpout.config(_tmpout.make("mr-history."))
import _dbstate  # noqa: E402
import db  # noqa: E402
import engine as E  # noqa: E402
_tmpout.redirect_engine(E, Path(_OUT))

ok = True


def check(name, cond, extra=None):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"   {extra!r}"))
    ok = ok and cond


logged = []
E.log = lambda msg="", *a, **k: logged.append(str(msg))
E.emit_progress = lambda **k: None


def row(n, plays, last=0):
    return E._snapshot_entry(f"Movie {n}", 2001, 7.0, 1000, plays, 1 if plays else 0,
                             last, 1, 1000, path=f"/library/movies/Movie {n}.mkv")


def by_path(rows):
    return {r["path"]: r for r in rows}


old = [row(n, 3, 1_700_000_000) for n in range(20)] + [row(n, 0) for n in range(20, 30)]

# ── the comparison ───────────────────────────────────────────────────────────
check("history that grew or held is intact",
      E._watch_history_collapse(old, by_path(old)) is None)
reset = [row(n, 0) for n in range(30)]
check("every play count back at 0 is a collapse, counted over the movies both scans know",
      E._watch_history_collapse(old, by_path(reset)) == (20, 0),
      E._watch_history_collapse(old, by_path(reset)))
check("exactly half still watched is not a collapse",
      E._watch_history_collapse(old, by_path([row(n, 3 if n < 10 else 0) for n in range(30)])) is None)
check("movies gone from the new scan are not counted as unwatched",
      E._watch_history_collapse(old, by_path(old[:5])) is None)
small = [row(n, 3) for n in range(E.HISTORY_COLLAPSE_FLOOR - 1)]
check("too little history to judge never stops a run",
      E._watch_history_collapse(small, by_path([row(n, 0) for n in range(len(small))])) is None)
check("a last-played date alone counts as watched",
      E._watch_history_collapse(old, by_path([row(n, 0, 1_700_000_000) for n in range(30)])) is None)
tv = dict(old[0], media_type="tv")
check("TV rows are left to the season side",
      E._watch_history_collapse([tv] * 30, by_path([row(0, 0)])) is None)


# ── the guard, against the stored snapshot ───────────────────────────────────
def store(rows):
    _dbstate.reset(E.DB_FILE)
    with db.transaction(E.DB_FILE) as conn:
        db.replace_movies(conn, rows)
        db.set_meta(conn, "snapshot_built_at", 1)


def stored_watched():
    snap = _dbstate.read(E.DB_FILE)["library_snapshot"]["movies"]
    return sum(1 for m in snap if m["plays"])


store(old)
E.RUN_MODE = "headroom"
logged.clear()
stopped = False
try:
    E._guard_watch_history(by_path(reset))
except SystemExit:
    stopped = True
check("a Cleanup stops on a collapse", stopped)
abort = next((x for x in logged if x.startswith("ABORT: ")), "")
check("...saying how much history went, that nothing was deleted, and what to do",
      "20 movies had been watched" in abort and "only 0 now" in abort
      and "Nothing was deleted" in abort and "run Simulate once to accept it" in abort, abort)
check("...and the last snapshot is left as it was", stored_watched() == 20, stored_watched())

E.RUN_MODE = "debug_sim"
logged.clear()
try:
    E._guard_watch_history(by_path(reset))
    stopped = False
except SystemExit:
    stopped = True
check("a Simulate accepts the drop and goes on", not stopped)
check("...and says so in the log",
      any("This Simulate accepts it" in x for x in logged), logged)

E.RUN_MODE = "headroom"
_dbstate.reset(E.DB_FILE)
try:
    E._guard_watch_history(by_path(reset))
    stopped = False
except SystemExit:
    stopped = True
check("a first scan, with no snapshot to compare, goes on", not stopped)

src = Path(E.__file__).read_text()
check("the scan checks history before it overwrites the snapshot",
      src.index("    _guard_watch_history(_snapshot_by_path)\n")
      < src.index("    _write_library_snapshot(list(_snapshot_by_path.values()))\n"))

print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
