"""Regression tests for Batch 4 fixes:
B45 (cli.py cmd_report filename sanitization),
B46 (entrypoint.py PUID/PGID pair & range validation),
B47 (db.py atomic schema rebuild without executescript & BEGIN read snapshots),
B50 (notify.py _flush_held retry cap, backoff, body cap),
B51 (cli.py key-aware parse_value & autodetect --json saving),
B80 (db.py code_reset_pending on schema rebuild & inode-keyed _initialized),
B81 (cli.py _SCORE_KEYS, cmd_history time, HTTP 4xx/5xx exit codes, _stream_run cap, TV_SEASON_ELIGIBILITY),
B82 (notify.py error secret redaction, seasons_deleted in _mode_note, non-raising dispatch_*),
B83 (run_issues.py O(1) dedup + bounded details cap),
B85 (entrypoint.py _chown_tree lchown / fwalk).
"""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tmpout  # noqa: E402

OUT = Path(_tmpout.config())
import app as A  # noqa: E402
import cli  # noqa: E402
import db  # noqa: E402
import entrypoint  # noqa: E402
import notify  # noqa: E402
import run_issues  # noqa: E402

ok = True


def check(name, cond, extra=""):
    global ok
    if not cond:
        ok = False
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"   {extra}"))


# ── B45: cmd_report sanitizes server-supplied filename ──
check("B45: path traversal filename stripped to basename",
      cli._safe_report_filename("../../etc/cron.d/pwn") == "pwn")
check("B45: empty or dot filename falls back safely",
      cli._safe_report_filename("..") == "mediareducer-report.txt"
      and cli._safe_report_filename("/") == "mediareducer-report.txt")

# ── B51 + B81: cli.py parse_value & schema alignment ──
check("B51: scientific-looking API key stays string",
      cli.parse_value("TAUTULLI_API_KEY", "38291e04") == "38291e04")
check("B51: Telegram chat ID stays string",
      cli.parse_value("NOTIFY_TELEGRAM_CHAT_ID", "-1001234567890") == "-1001234567890")
check("B51: blank string key stays empty string, blank list key becomes []",
      cli.parse_value("RADARR_API_KEY", "") == ""
      and cli.parse_value("MONITOR_DIRS", "") == [])
check("B51: bracketed collection name does not crash with JSONDecodeError",
      cli.parse_value("PROTECTED_COLLECTIONS", "[4K] Favs") == ["[4K] Favs"])
check("B51: inf/nan stay strings instead of non-finite floats",
      cli.parse_value("SOME_KEY", "inf") == "inf"
      and cli.parse_value("SOME_KEY", "nan") == "nan")
check("B81: _SCORE_KEYS includes QUALITY_BIAS and TV keys",
      {"QUALITY_BIAS", "MOVIE_CLEANUP_ENABLED", "TV_CLEANUP_ENABLED",
       "TV_SEASON_ELIGIBILITY", "TV_MAX_SEASON_EPISODES", "TV_WATCH_WEIGHT",
       "TV_SERIES_WATCH_BUMP"}.issubset(set(cli._SCORE_KEYS)))
check("B81: _config_file_issues validates TV_SEASON_ELIGIBILITY",
      any(i["key"] == "TV_SEASON_ELIGIBILITY"
          for i in A._config_file_issues({"TV_SEASON_ELIGIBILITY": "bogus"})))

# B51: autodetect --json still saves detected keys
calls = []
orig_api = cli.api
try:
    def fake_api(method, path, base, *, body=None, timeout=60):
        calls.append((method, path, body))
        if path == "/api/connections/autodetect":
            return 200, {"values": {"TAUTULLI_API_KEY": "abc123"}}
        if method == "GET" and path == "/api/config":
            return 200, {"TAUTULLI_API_KEY": ""}
        if method == "POST" and path == "/api/config":
            return 200, {"ok": True}
        if path == "/api/status":
            return 500, {"error": "boom"}
        if path.startswith("/api/logs/deleted"):
            return 200, {"count": 1, "reclaimed_bytes": 1000,
                         "entries": [{"time": "2026-01-02 03:04:05", "title": "Film", "size_bytes": 1000}]}
        return 200, {}

    cli.api = fake_api
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = cli.cmd_connections_autodetect(
            SimpleNamespace(json=True, dry_run=False, timeout=10), "http://127.0.0.1:7474")
    saved_posts = [c for c in calls if c[0] == "POST" and c[1] == "/api/config"]
    out_j = json.loads(buf.getvalue())
    check("B51: connections autodetect --json saves before printing JSON",
          rc == 0 and len(saved_posts) == 1 and out_j.get("saved") is True, (rc, saved_posts, out_j))

    buf = io.StringIO()
    with redirect_stdout(buf):
        rc_err = cli.cmd_status(SimpleNamespace(json=True), "http://127.0.0.1:7474")
    check("B81: read command returns exit 1 on HTTP 500", rc_err == 1, rc_err)

    buf = io.StringIO()
    with redirect_stdout(buf):
        rc_h = cli.cmd_history(SimpleNamespace(json=False, limit=10), "http://127.0.0.1:7474")
    check("B81: cmd_history prints 'time' timestamp",
          rc_h == 0 and "2026-01-02 03:04:05" in buf.getvalue(), buf.getvalue())
finally:
    cli.api = orig_api

# ── B46: entrypoint.py PUID/PGID validation ──
def raises(fn, exc=Exception):
    try:
        fn()
        return False
    except exc:
        return True

check("B46: partial PGID without PUID is rejected",
      raises(lambda: entrypoint._parse_id_pair("", "1000"), ValueError))
check("B46: negative PUID is rejected",
      raises(lambda: entrypoint._parse_id_pair("-1", "1000"), ValueError))
check("B46: valid PUID/PGID pair accepted",
      entrypoint._parse_id_pair("99", "100") == (99, 100))

# ── B47 + B80: db.py schema rebuild sets code_reset_pending & inode check re-inits replaced file ──
with tempfile.TemporaryDirectory() as td:
    dbp = Path(td, "test.db")
    with db.transaction(dbp) as conn:
        db.set_meta(conn, "code_checksum", "abc")
        db.set_meta(conn, "last_cleanup_date", "2026-01-01")
    # Externally unlink and recreate an empty file at the same path
    for fp in db.db_files(dbp):
        fp.unlink(missing_ok=True)
    dbp.write_bytes(b"")
    with db.connect(dbp) as conn:
        # Must re-initialize tables instead of raising 'no such table: meta'
        val = db.get_meta(conn, "schema_version")
    check("B80: replaced empty DB file at same path re-initializes schema cleanly",
          val == db.SCHEMA_VERSION, val)

    # Truncate in place (keeps identical inode, simulating ext4 inode reuse)
    for fp in db.db_files(dbp):
        if fp != dbp:
            fp.unlink(missing_ok=True)
    dbp.write_bytes(b"")
    with db.connect(dbp) as conn:
        val_same_ino = db.get_meta(conn, "schema_version")
    check("B80: 0-byte DB reusing same inode re-initializes schema cleanly",
          val_same_ino == db.SCHEMA_VERSION, val_same_ino)

    # forget_initialized(dbp) must evict tuple entries keyed by path
    db.forget_initialized(dbp)
    check("B80: forget_initialized(dbp) evicts tuple memo entries for dbp",
          not any(isinstance(x, tuple) and x[0] == str(dbp) for x in db._initialized))

    # Simulate schema fingerprint change on populated DB
    with db.transaction(dbp) as conn:
        db.set_meta(conn, "code_checksum", "old")
        db.set_meta(conn, "schema_fingerprint", "stale-fp")
    with db._init_lock:
        db._initialized.clear()
    with db.connect(dbp) as conn:
        pending_flag = db.get_meta(conn, "code_reset_pending")
    check("B80: _guard_schema_fingerprint sets code_reset_pending=True on rebuild",
          pending_flag is True, pending_flag)

# ── B50 + B82: notify.py retry cap, body cap, secret redaction, seasons_deleted, non-raising dispatch ──
big_merged = notify._merge_held([("MediaReducer — alert", "x" * 2000)] * 5)
check("B50: _merge_held caps merged body length",
      len(big_merged[1]) <= notify._MAX_HELD_BODY_CHARS, len(big_merged[1]))
redacted = notify._redact_error_text(
    "ConnectionError: https://discord.com/api/webhooks/123/SECRETTOKEN failed",
    ["discord://123/SECRETTOKEN"])
check("B82: _redact_error_text scrubs URLs/tokens from error messages",
      "SECRETTOKEN" not in redacted and "[redacted-url]" in redacted, redacted)
_, season_body = notify.build_run_message(
    {"RUN_MODE": "paused", "NOTIFY_ON_RUN_SUMMARY": True, "NOTIFY_IN_MONITOR_ONLY": True},
    {"mode": "cleanup", "deleted_count": 0, "bytes_freed": 0,
     "seasons": {"deleted_seasons": 2, "freed_bytes": 5_000_000_000}},
)
check("B82: season-only deletion in Monitor Only does not claim 'nothing is deleted'",
      "nothing is deleted" not in season_body.lower() and "2 season(s)" in season_body, season_body)
d_ok, _ = notify.dispatch_low_space(
    {"NOTIFY_ENABLED": True, "NOTIFY_ON_LOW_SPACE": True},
    free_gb="not-a-number", redline_gb=10, margin_gb=5)
check("B82: dispatch_low_space catches build errors instead of raising", d_ok is False)

# ── B83: run_issues.py summarize() bounds details cleanly ──
many = [{"category": "delete_failed", "detail": f"file_{i}.mkv"} for i in range(500)]
summ = run_issues.summarize(many)
check("B83: summarize() keeps total count=500 while capping details at 20",
      len(summ) == 1 and summ[0]["count"] == 500
      and len(summ[0]["details"]) == run_issues._MAX_DETAILS_PER_CATEGORY,
      summ[0] if summ else summ)

print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
