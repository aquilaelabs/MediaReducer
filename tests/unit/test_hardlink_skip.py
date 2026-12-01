"""A hardlinked movie is never eligible, because deleting it frees no space.

Radarr and Sonarr hardlink an import from the download client's folder, which
keeps seeding the same bytes. Unlinking the library's name for the file frees
nothing, and a run that counted its size as freed watched free space stay put
while every Redline tick deleted the next title.

What this pins (the full-scan walk's own skip is in test_delete_pass):
  • the link count is read from a real stat: one name is deletable, two are not;
  • the shared filter ladder excludes it, after a protected collection;
  • the library snapshot keeps the fact, so a re-plan from it agrees with a scan;
  • the Redline fast path passes over a hardlinked mark, unmarks it, keeps the
    file and its snapshot row, and covers the target from the rest of the queue;
  • the Debug Cleanup preview says the same thing the fast path does."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tmpout  # noqa: E402
_OUT = _tmpout.config(_tmpout.make("mr-hardlink."))
import _dbstate  # noqa: E402
import db  # noqa: E402
import engine as E  # noqa: E402
_tmpout.redirect_engine(E, Path(_OUT))

ok = True


def check(name, cond, extra=None):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"   {extra!r}"))
    ok = ok and cond


MB = 1_000_000

# ── the link count ───────────────────────────────────────────────────────────
with tempfile.TemporaryDirectory() as td:
    a = Path(td, "a.mkv")
    a.write_bytes(b"\0" * 10)
    check("a file with one name is not hardlinked", not E._has_other_links(a.stat()))
    Path(td, "seeding.mkv").hardlink_to(a)
    check("a second name on the same data makes it hardlinked", E._has_other_links(a.stat()))

# ── the shared ladder ────────────────────────────────────────────────────────
E.MOVIE_CLEANUP_ENABLED = True
E.SKIP_UNPLAYED_MOVIES = False
E.GRACE_PERIOD_DAYS = 0
E.MAX_IMDB_RATING = 10
facts = dict(favorite=False, imdb_rating=6.0, imdb_votes=5000,
             added_at=1, play_count=1, last_played=1)
check("the ladder keeps an ordinary movie",
      E._hard_filter_reason(protected=False, hardlinked=False, **facts) is None)
check("...and excludes a hardlinked one",
      E._hard_filter_reason(protected=False, hardlinked=True, **facts) == "hardlinked")
check("...with a protected collection named first when both hold",
      E._hard_filter_reason(protected=True, hardlinked=True, **facts) == "protected")
check("callers that predate the fact read as not hardlinked",
      E._hard_filter_reason(protected=False, **facts) is None)

# ── the snapshot keeps it ────────────────────────────────────────────────────
row = E._snapshot_entry("Seeding", 2001, 6.0, 5000, 1, 1, 1, 1, 5 * MB,
                        path="/library/Seeding.mkv", hardlinked=True)
_dbstate.reset(E.DB_FILE)
with db.transaction(E.DB_FILE) as conn:
    db.replace_movies(conn, [row, E._snapshot_entry("Plain", 2001, 6.0, 5000, 1, 1, 1, 1,
                                                    5 * MB, path="/library/Plain.mkv")])
    db.set_meta(conn, "snapshot_built_at", 1)
movies = {m["title"]: m for m in _dbstate.read(E.DB_FILE)["library_snapshot"]["movies"]}
check("the library snapshot keeps the hardlinked fact",
      movies["Seeding"]["hardlinked"] is True and movies["Plain"]["hardlinked"] is False,
      movies)

# ── the Redline fast path ────────────────────────────────────────────────────
E.fetch_protected_paths = lambda: ([], None, None, None)
E._jellyfin_protected_items = lambda: (set(), set(), set(), set())
E.RUN_MODE = "headroom"
E.REDLINE_ONLY_MODE = True
E._snapshot_by_store_key = lambda store: {
    k: {"source_id": Path(k).stem, "jf_source_id": None, "plays": 0, "last_played": 0}
    for k in store}
E._fresh_watch_data = lambda ids: {
    str(i): {"play_count": 0, "last_played": 0, "favorite": False} for i in ids}


def library(td):
    lib = Path(td, "library")
    movies = lib / "movies"
    paths = []
    for name in ("A", "B", "C"):
        d = movies / f"Movie {name}"
        d.mkdir(parents=True)
        f = d / f"Movie {name}.mkv"
        f.write_bytes(b"\0" * (2 * MB))
        paths.append(f)
    out = Path(td, "out")
    out.mkdir()
    E.LIBRARY_ROOT = lib
    E.CHECK_PATH = lib
    E.MONITOR_DIRS = [str(movies)]
    E._RESOLVED_MONITORED_ROOTS = None
    _tmpout.redirect_engine(E, out)
    E._PLAN_CONFIG_RAW = {k: None for k in E._PLAN_CONFIG_KEYS}
    E._PLAN_CONFIG_RAW.update({"HEADROOM_GB": 0, "REDLINE_GB": 200, "REDLINE_ONLY_MODE": True})
    E.save_pending({str(p): {"title": p.stem, "score": i + 1.0, "size_bytes": 2 * MB,
                             "marked_at": 1000000000 + i} for i, p in enumerate(paths)},
                   stamp_thresholds=True)
    seed = Path(td, "downloads", "Movie A.mkv")
    seed.parent.mkdir()
    seed.hardlink_to(paths[0])
    return paths, seed


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
    paths, seed = library(td)
    handled = E._redline_fast_path(3 * MB)
    check("the fast path covers the target from the queue", handled is True)
    check("...passing over the hardlinked file, which stays on disk",
          paths[0].exists() and seed.exists())
    check("...and deleting the next two, which do free space",
          not paths[1].exists() and not paths[2].exists())
    entries = E.load_cache().get("pending", {}).get("entries", {})
    check("...and the hardlinked file is no longer marked", str(paths[0]) not in entries,
          list(entries))

logged = []
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
    paths, seed = library(td)
    _real_log = E.log
    E.log = lambda msg="", *a, **k: logged.append(str(msg))
    try:
        E._debug_cleanup_delete_preview(3 * MB)
    finally:
        E.log = _real_log
    check("the Debug Cleanup preview says it would skip the hardlinked file",
          any(x.startswith("Would skip (hardlinked") and "Movie A" in x for x in logged),
          [x for x in logged if "Movie A" in x])
    check("...and deletes nothing", all(p.exists() for p in paths))

print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
