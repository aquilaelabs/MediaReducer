"""Regression tests for engine & explorer fixes:
B38 (Redline bypasses Library Size Cap safety floor),
B39 (reconcile_from_snapshot refuses empty-IMDb snapshot when IMDb is newly enabled),
B40 (log_blank OSError safety and post-unlink SystemExit queue/snapshot cleanup),
B42 (explorer.js oldest-season Season 0 handling),
B58 (delete_movies resolves symlink paths and full-scan Redline flushes _gone_keys),
B59 (over_limit requires HEADROOM_GB > 0 and strict deficit > 0),
B60 (_full_queue in _delete_and_report preserves resolution/bitrate/video_codec),
B61 (Simulate Redline pool-split condition),
B86 (explorer.js htmlEsc and base.js IMDb URL scheme check),
B87 (explorer.js preserves null votes for VOTE_CONF_UNKNOWN parity).
"""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tmpout  # noqa: E402
import _dbstate  # noqa: E402

OUT = Path(_tmpout.config())
import app as A  # noqa: E402
import db  # noqa: E402
import engine as E  # noqa: E402
_tmpout.redirect_engine(E, OUT)

ok = True


def check(name, cond, extra=""):
    global ok
    if not cond:
        ok = False
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"   {extra}"))


E.log = lambda *a, **k: None

# ── B39: reconcile_from_snapshot refuses to wipe queue when IMDb turns on after 0%-IMDb Simulate ──
E.MONITOR_DIRS = ["/lib"]
E.MOVIE_CLEANUP_ENABLED = True
E.SCORE_BALANCE = 50
E.HISTORY_WEIGHT, E.QUALITY_WEIGHT = E.score_balance_weights(50)
E.MAX_IMDB_RATING = None
E.HEADROOM_GB = 500
E.DELETE_DELAY_DAYS = 3
GB = 1_000_000_000
NOW = 1_700_000_000
unrated_movies = [{
    "path": "/lib/A.mkv", "title": "A", "year": 2020, "rating": None, "votes": 0,
    "plays": 0, "users": 0, "last_played": 0, "added_at": NOW - 86400 * 60,
    "size_gb": 2.0, "size_bytes": 2 * GB, "protected": False, "favorite": False,
    "excluded": False, "source_id": "1", "jf_source_id": None, "tmdb_id": None, "section_id": "1",
}]
_dbstate.seed(E.DB_FILE, {
    "code_checksum": E.code_checksum(),
    "library_snapshot": {"built_at": NOW, "monitor_dirs": ["/lib"], "movies": unrated_movies},
    "pending": {"schema": 1, "entries": {
        "/lib/A.mkv": {"title": "A", "score": 10.0, "size_bytes": 2 * GB, "marked_at": NOW - 86400},
    }},
})
E.reconcile_from_snapshot(trigger="enable-imdb")
q_after = db.read_pending_doc(E.DB_FILE).get("entries", {})
check("B39: enabling IMDb over an unrated snapshot does not wipe the existing queue",
      "/lib/A.mkv" in q_after and q_after["/lib/A.mkv"].get("marked_at") == NOW - 86400,
      q_after)

# ── B40: log_blank swallows OSError cleanly ──
orig_logfile = E.LOGFILE
try:
    E.LOGFILE = OUT / "missing_dir_as_file"
    E.LOGFILE.write_text("x")
    E.LOGFILE = E.LOGFILE / "cannot_open.log"
    threw = False
    try:
        E.log_blank()
    except OSError:
        threw = True
    check("B40: log_blank handles OSError without raising", not threw)
finally:
    E.LOGFILE = orig_logfile

# ── B58: delete_movies removes snapshot row even when called with symlink path ──
with tempfile.TemporaryDirectory() as td:
    real_dir = Path(td, "real")
    real_dir.mkdir()
    real_file = real_dir / "movie.mkv"
    real_file.write_bytes(b"x")
    link_dir = Path(td, "link")
    link_dir.symlink_to(real_dir, target_is_directory=True)
    link_file = link_dir / "movie.mkv"
    _dbstate.seed(E.DB_FILE, {
        "code_checksum": E.code_checksum(),
        "library_snapshot": {"built_at": NOW, "monitor_dirs": [str(link_dir)], "movies": [{
            "path": str(real_file.resolve()), "title": "Symlinked", "year": 2020,
            "rating": 6.0, "votes": 1000, "plays": 0, "users": 0, "last_played": 0,
            "added_at": NOW - 86400 * 60, "size_gb": 1.0, "size_bytes": GB,
            "protected": False, "favorite": False, "excluded": False,
        }]},
    })
    with db.transaction(E.DB_FILE) as conn:
        db.delete_movies(conn, [str(link_file)])
    with db.connect(E.DB_FILE) as conn:
        rem = (db.read_snapshot(conn) or {}).get("movies") or []
    check("B58: delete_movies matches resolved snapshot path when given symlink queue key",
          len(rem) == 0, rem)

# ── B59: _deletion_limits_exceeded does not trigger on HEADROOM_GB=0 or exact equality ──
check("B59: HEADROOM_GB=0 on full disk is NOT over_limit",
      A._deletion_limits_exceeded(
          {"HEADROOM_GB": 0, "REDLINE_GB": None, "MAX_LIBRARY_GB": None},
          {"used_gb": 1000.0, "total_gb": 1000.0, "free_gb": 0.0},
          library_gb=500.0) is False)
check("B59: exact equality used_gb == total_gb - HEADROOM_GB is NOT over_limit",
      A._deletion_limits_exceeded(
          {"HEADROOM_GB": 100, "REDLINE_GB": None, "MAX_LIBRARY_GB": None},
          {"used_gb": 900.0, "total_gb": 1000.0, "free_gb": 100.0},
          library_gb=500.0) is False)
check("B59: strict breach used_gb > total_gb - HEADROOM_GB IS over_limit",
      A._deletion_limits_exceeded(
          {"HEADROOM_GB": 100, "REDLINE_GB": None, "MAX_LIBRARY_GB": None},
          {"used_gb": 900.1, "total_gb": 1000.0, "free_gb": 99.9},
          library_gb=500.0) is True)

# ── B60: _delete_and_report preserves quality metadata in queue entries ──
with tempfile.TemporaryDirectory() as td:
    lib = Path(td, "lib")
    lib.mkdir()
    m1 = lib / "M1.mkv"
    m1.write_bytes(b"0" * 1000)
    E.LIBRARY_ROOT = lib
    E.CHECK_PATH = lib
    E.MONITOR_DIRS = [str(lib)]
    E.DELETE_DELAY_DAYS = 3
    E.RUN_MODE = "headroom"
    E.REDLINE_ONLY_MODE = False
    E.emit_progress = lambda **kw: None
    E.log_usage = lambda: None
    E.write_run_report = lambda **kw: None
    E.log_run_summary = lambda *a, **k: None
    E.record_identity_mismatches = lambda *a, **k: None
    E.log_issue_block = lambda *a, **k: None
    cands = [{
        "path": m1, "title": "M1", "retention_score": 12.5, "file_size": 1000,
        "tmdb_id": "42", "imdb_id": "tt0000042", "section_id": "1",
        "resolution": "720", "bitrate": 3500, "video_codec": "h264",
        "imdb_rating": 6.0, "imdb_votes": 1000, "release_year": 2020,
        "play_count": 0, "last_played": 0, "added_at": NOW - 86400 * 60,
    }]
    E._delete_and_report(
        candidates=cands, build_stats={"eligible": 1}, total_scanned=1,
        used_gb=900, max_gb=800, free_gb=100, effective_library_gb=500,
        to_free_gb=0.001, to_free_bytes=1000, trigger="HEADROOM",
        immediate_trigger=False, _manual_cleanup=False)
    q_m1 = db.read_pending_doc(E.DB_FILE).get("entries", {}).get(str(m1)) or {}
    check("B60: _delete_and_report keeps resolution, bitrate, video_codec, and imdb_id in queue",
          q_m1.get("resolution") == "720" and q_m1.get("bitrate") == 3500
          and q_m1.get("video_codec") == "h264" and q_m1.get("imdb_id") == "tt0000042",
          q_m1)

# ── B42, B86, B87: Static checks on explorer.js & base.js ──
exp_js = (ROOT / "static/js/explorer.js").read_text()
base_js = (ROOT / "static/js/base.js").read_text()
check("B42: explorer.js excludes Season 0 from oldestN when real seasons exist",
      "filter(n=>n>=1)" in exp_js)
check("B87: explorer.js preserves null votes instead of coercing to 0",
      "votes:(m.votes==null?null:m.votes)" in exp_js and "voteConfidence(m.votes)" in exp_js)
check("B86: explorer.js escapes year/typeLabel/plays/users in renderT",
      "${htmlEsc(m.year)}" in exp_js and "${htmlEsc(typeLabel(m))}" in exp_js)
check("B86: base.js validates http/https protocol before assigning imdb-help-url href",
      "parsed.protocol === 'http:' || parsed.protocol === 'https:'" in base_js)

print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
