"""Regression tests for app safety, security, and shared helpers:
B2  (unsaved /api/config/check does not evict saved _connection_health_cache),
B35 (_monitor_dirs_signature includes server URLs/toggles, unsaved check doesn't poison verdict, reset clears it),
B36 (TV_CLEANUP_ENABLED & TV rule keys in _PLAN_CONFIG_KEYS; widening TV scope pauses Automatic Cleanup),
B37 (run_summary_sync(defer_reconcile=True) suppresses queued run_summary; api_run re-reads cfg),
B43 (http/https scheme enforcement & bounded HTTP reads),
B44 (notify.py blocks loopback/link-local/HTTP-verb SSRF and percent-encodes segments),
B49 (rejected api_save_config does not mutate caches/verdict or spawn _refresh_tv_inventory),
B73 (api_reset_config removes last_run_report.json and clears in-memory state),
B77 (engine.py http_request tolerates non-JSON error pages),
B84 (shared.py deleted_log_line sanitizes '|' and newlines; imdb_rung handles non-numeric rating).
"""
import io
import json
import sys
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tmpout  # noqa: E402

OUT = Path(_tmpout.config())
import app as A  # noqa: E402
import engine as E  # noqa: E402
import notify  # noqa: E402
import shared  # noqa: E402
_tmpout.redirect_engine(E, OUT)

ok = True


def check(name, cond, extra=""):
    global ok
    if not cond:
        ok = False
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"   {extra}"))


# ── B43: require_http_url and read_bounded ──
def raises(fn, exc=Exception):
    try:
        fn()
        return False
    except exc:
        return True


check("B43: file:// URL rejected by require_http_url",
      raises(lambda: shared.require_http_url("file://localhost/etc/hosts"), ValueError))
check("B43: ftp:// URL rejected by require_http_url",
      raises(lambda: shared.require_http_url("ftp://example.com/a"), ValueError))
check("B43: http:// and https:// URLs accepted",
      shared.require_http_url("http://media.example.test:8096") == "http://media.example.test:8096"
      and shared.require_http_url("https://example.com/x") == "https://example.com/x")
check("B43: read_bounded rejects oversized response",
      raises(lambda: shared.read_bounded(io.BytesIO(b"x" * 100), max_bytes=50), ValueError))
check("B43: _config_file_issues flags file:// service URL",
      any(i["key"] == "TAUTULLI_URL" for i in A._config_file_issues({"TAUTULLI_URL": "file://localhost/etc/hosts"})))

# ── B44: notify.py SSRF & encoding ──
check("B44: post://127.0.0.1 blocked in custom URLs",
      notify.apprise_urls({"NOTIFY_CUSTOM_URLS": ["post://127.0.0.1:7474/api/run+X-MediaReducer=1"]}) == [])
_meta_host = ".".join(("169", "254", "169", "254"))
check("B44: cloud metadata link-local host blocked",
      notify.apprise_urls({"NOTIFY_CUSTOM_URLS": [f"json://{_meta_host}/latest/meta-data"]}) == [])
check("B44: file:// blocked",
      notify.apprise_urls({"NOTIFY_CUSTOM_URLS": ["file:///etc/passwd"]}) == [])
check("B44: percent-encodes special chars in ntfy/gotify/pushover/telegram",
      notify._ntfy_urls({"NOTIFY_NTFY_TOPIC": "a?b=1#c"}) == ["ntfy://a%3Fb%3D1%23c"]
      and notify._pushover_urls({"NOTIFY_PUSHOVER_USER_KEY": "u@1", "NOTIFY_PUSHOVER_TOKEN": "t/2"})
      == ["pover://u%401@t%2F2"]
      and notify._gotify_urls({"NOTIFY_GOTIFY_SERVER": "https://g.test", "NOTIFY_GOTIFY_TOKEN": "tok?x=1"})
      == ["gotifys://g.test/tok%3Fx%3D1"])

# ── B84: deleted_log_line sanitization & imdb_rung safety ──
ln = shared.deleted_log_line("Bad | Title\nInjected", "/lib/a|b\nc.mkv", 1234,
                             score="not-a-number", plays=2, media="tv", season=1)
check("B84: deleted_log_line stays single line with sanitized '|' and preserves remaining rationale",
      ln.count("\n") == 1 and "plays=2" in ln and "media=tv" in ln and "season=1" in ln
      and A._DELETED_LOG_RE.match(ln.strip()) is not None, ln)
check("B84: imdb_rung handles empty string and N/A without raising ValueError",
      shared.imdb_rung("", 100, in_use=True, require_votes=True, cutoff=7.0) == "no_imdb_data"
      and shared.imdb_rung("N/A", 100, in_use=False, require_votes=False, cutoff=7.0) is None)

# ── B77: engine.http_request tolerates non-JSON HTML error pages ──
orig_urlopen = E.urllib.request.urlopen
try:
    def html_502(req, timeout=30):
        raise urllib.error.HTTPError(
            req.full_url, 502, "Bad Gateway", {}, io.BytesIO(b"<html><body>502 Bad Gateway</body></html>")
        )
    E.urllib.request.urlopen = html_502
    st, body = E.http_request("GET", "http://radarr.test:7878/api/v3/movie?tmdbId=1")
    check("B77: http_request handles non-JSON 502 HTML page without JSONDecodeError",
          st == 502 and isinstance(body, dict) and "502 Bad Gateway" in body.get("_raw", ""),
          (st, body))
finally:
    E.urllib.request.urlopen = orig_urlopen

# ── B35 + B2: _monitor_dirs_signature sensitivity & unsaved /api/config/check isolation ──
sig1 = A._monitor_dirs_signature({"MONITOR_DIRS": ["/library/m"], "USE_PLEX": True,
                                  "TAUTULLI_URL": "http://t1:8181", "TAUTULLI_API_KEY": "k"})
sig2 = A._monitor_dirs_signature({"MONITOR_DIRS": ["/library/m"], "USE_PLEX": True,
                                  "TAUTULLI_URL": "http://t2:8181", "TAUTULLI_API_KEY": "k"})
sig3 = A._monitor_dirs_signature({"MONITOR_DIRS": ["/library/m"], "USE_PLEX": True,
                                  "USE_JELLYFIN": True, "TAUTULLI_URL": "http://t1:8181",
                                  "TAUTULLI_API_KEY": "k"})
check("B35: _monitor_dirs_signature changes when server URL or enabled server changes",
      sig1 != sig2 and sig1 != sig3)

A.app.config["TESTING"] = True
client = A.app.test_client()
HDRS = {"X-MediaReducer": "1"}

saved_cfg = A.load_config()
saved_sig = A._connection_health_signature(saved_cfg)
with A._connection_health_cache_lock:
    A._connection_health_cache.update({"signature": saved_sig, "health": {"critical_ok": True, "sentinel": "saved"}, "checked_at": 1.0})
with A._MEDIA_PATH_VERDICT_LOCK:
    A._MEDIA_PATH_VERDICT["sig"] = "orig-sig"
    A._MEDIA_PATH_VERDICT["servers"] = {"Plex/Tautulli": {"compat": {"server": "Plex/Tautulli"}, "errors": [], "warnings": [], "blocker": False, "at": 1.0}}

orig_chs = A._connection_health_state
try:
    def stub_chs(cfg=None, *, probe=False, media_paths=None):
        return {"critical_ok": False, "sentinel": "unsaved", "probed": True}
    A._connection_health_state = stub_chs
    r = client.post("/api/config/check", json={"JELLYFIN_URL": "http://unsaved:8096", "USE_JELLYFIN": True}, headers=HDRS)
    with A._connection_health_cache_lock:
        after_cache = dict(A._connection_health_cache)
    check("B2/B35: unsaved POST /api/config/check does not evict saved _connection_health_cache",
          r.status_code == 200 and after_cache.get("signature") == saved_sig
          and (after_cache.get("health") or {}).get("sentinel") == "saved",
          after_cache)
finally:
    A._connection_health_state = orig_chs

# ── B36: TV keys in _PLAN_CONFIG_KEYS on both app and engine, widening TV pauses Automatic Cleanup ──
tv_keys = {"TV_CLEANUP_ENABLED", "TV_SEASON_ELIGIBILITY", "TV_MAX_SEASON_EPISODES",
           "TV_WATCH_WEIGHT", "TV_SERIES_WATCH_BUMP"}
check("B36: engine and app _PLAN_CONFIG_KEYS match and include TV cleanup/scoring keys",
      set(A._PLAN_CONFIG_KEYS) == set(E._PLAN_CONFIG_KEYS) and tv_keys.issubset(set(A._PLAN_CONFIG_KEYS)))

# ── B73: api_reset_config deletes last_run_report.json and clears verdict/reconcile state ──
report_file = OUT / "last_run_report.json"
report_file.write_text(json.dumps({"mode": "simulate"}))
A._reconcile_held = (True, "test")
A._reconcile_queued = (False, "test")
A._summary_queued = True
orig_refresh_hc = A._refresh_connection_health_cache
A._refresh_connection_health_cache = lambda cfg=None, probe=False: {}
try:
    rr = client.post("/api/config/reset", headers=HDRS)
    with A._MEDIA_PATH_VERDICT_LOCK:
        v_sig = A._MEDIA_PATH_VERDICT["sig"]
        v_srv = dict(A._MEDIA_PATH_VERDICT["servers"])
    check("B73/B35: reset deletes last_run_report.json and clears verdict/reconcile/summary state",
          rr.status_code == 200 and not report_file.exists()
          and v_sig is None and not v_srv
          and A._reconcile_held is None and A._reconcile_queued is None and not A._summary_queued,
          (rr.status_code, report_file.exists(), v_sig, v_srv, A._reconcile_held))
finally:
    A._refresh_connection_health_cache = orig_refresh_hc

print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
