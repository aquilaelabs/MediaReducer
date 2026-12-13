"""Regression tests for B16, B64, B71, B78, B79."""

import json
import os
import sys
import tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

TMP = Path(tempfile.mkdtemp(prefix="mr_batch5b1a_"))
LIB = TMP / "library"
CFG_DIR = TMP / "config"
(LIB / "movies" / "Alpha (2020)").mkdir(parents=True)
CFG_DIR.mkdir(parents=True)
MOVIE_A = LIB / "movies" / "Alpha (2020)" / "Alpha (2020).mkv"
MOVIE_A.write_bytes(b"0" * 4096)

os.environ["MEDIAREDUCER_LIBRARY_PATH"] = str(LIB)
os.environ["MEDIAREDUCER_CONFIG_DIR"] = str(CFG_DIR)
os.environ["MEDIAREDUCER_CONFIG"] = str(CFG_DIR / "config.json")

import app as A
import engine as E

A.CONFIG_PATH = CFG_DIR / "config.json"
A.FILESYSTEM_CHECK_PATH = str(LIB)
E.LIBRARY_ROOT = LIB
E.OUTPUT_DIR = CFG_DIR

HDR = {"X-MediaReducer": "1"}
fails = []


def check(name, cond, detail=""):
    if cond:
        print(f"  PASS  {name}")
    else:
        print(f"  FAIL  {name} {detail}")
        fails.append(name)


def _write_cfg(data: dict):
    A.CONFIG_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    with A._config_memo_lock:
        A._config_memo.update({"key": None, "cfg": None, "issues": []})


client = A.app.test_client()

# ── B64: /api/config/check is POST-only and GET /config doesn't write config ──
print("B64: CSRF protection on /api/config/check & read-only GET /config")
A.CONFIG_PATH.unlink(missing_ok=True)
with A._config_memo_lock:
    A._config_memo.update({"key": None, "cfg": None, "issues": []})
r_get_check = client.get("/api/config/check")
check("GET /api/config/check rejected with 405", r_get_check.status_code == 405, r_get_check.status_code)
r_post_no_hdr = client.post("/api/config/check", json={})
check("POST /api/config/check without X-MediaReducer rejected 403",
      r_post_no_hdr.status_code == 403, r_post_no_hdr.status_code)

r_cfg_page = client.get("/config")
check("GET /config does not create or mutate config.json",
      r_cfg_page.status_code == 200 and not A.CONFIG_PATH.exists(),
      (r_cfg_page.status_code, A.CONFIG_PATH.exists()))

_write_cfg({"OUTPUT_DIR": str(CFG_DIR), "MONITOR_DIRS": [str(LIB / "movies")]})
r_seen = client.post("/api/onboarding/seen", headers=HDR)
check("POST /api/onboarding/seen marks onboarding seen under CSRF",
      r_seen.status_code == 200 and A.load_config().get(A.CONNECTION_ONBOARDING_SEEN_KEY) is True)


# ── B16: api_save_config preserves concurrent scheduler safety auto-pause ─────
print("B16: concurrent scheduler safety auto-pause survives api_save_config")
_write_cfg({
    "RUN_MODE": "headroom",
    "HEADROOM_GB": 50,
    "REDLINE_GB": None,
    "MAX_HEADROOM_PCT": 15,
    "DELETE_DELAY_DAYS": 1,
    "USE_JELLYFIN": True,
    "JELLYFIN_URL": "http://127.0.0.1:8096",
    "JELLYFIN_API_KEY": "jfkey",
    "MOVIE_CLEANUP_ENABLED": True,
    "OUTPUT_DIR": str(CFG_DIR),
    "MONITOR_DIRS": [str(LIB / "movies")],
})
base_payload = dict(A.load_config())


def _probe_with_concurrent_autopause(cfg):
    # Simulate a scheduler tick auto-pausing Automatic Cleanup mid-probe!
    c = A.load_config()
    c["RUN_MODE"] = "paused"
    c["_RUN_MODE_AUTOPAUSE_REASON"] = "Space Thresholds unsafe (scheduler)"
    A.save_config(c)
    return {"critical_ok": True, "jellyfin_connected": True, "probed": True}


with mock.patch.object(A, "_health_for_config_save", side_effect=_probe_with_concurrent_autopause), \
     mock.patch.object(A, "_space_threshold_state", return_value={"ok_for_cleanup": True, "simulate_required": False}), \
     mock.patch.object(A, "_library_db_fresh", return_value=True), \
     mock.patch.object(A, "_reconcile_after_save", return_value="none"), \
     mock.patch.object(A, "run_summary", return_value=(False, "skip")):
    r_b16 = client.post("/api/config", json=base_payload, headers=HDR)
j_b16 = r_b16.get_json()
after_b16 = A.load_config()
check("concurrent scheduler auto-pause is preserved instead of overwritten to headroom",
      r_b16.status_code == 200
      and after_b16.get("RUN_MODE") == "paused"
      and "scheduler" in (after_b16.get("_RUN_MODE_AUTOPAUSE_REASON") or "")
      and j_b16.get("automatic_run_mode_paused") is True,
      (r_b16.status_code, after_b16.get("RUN_MODE"), after_b16.get("_RUN_MODE_AUTOPAUSE_REASON"), j_b16))


# ── B71: _retry_held_reconcile does not clobber newer held request mid-probe ──
print("B71: _retry_held_reconcile keeps newer held request written during probe")
with A._reconcile_held_lock:
    A._reconcile_held = (True, "old-save")


def _probe_updates_held(cfg, probe=True):
    with A._reconcile_held_lock:
        A._reconcile_held = (True, "newer-save")
    return {"critical_ok": True}


with mock.patch.object(A, "_refresh_connection_health_cache", side_effect=_probe_updates_held), \
     mock.patch.object(A, "run_reconcile") as mock_rec:
    launched = A._retry_held_reconcile(after_b16)
with A._reconcile_held_lock:
    remaining_held = A._reconcile_held
check("_retry_held_reconcile preserves newer _reconcile_held arrived mid-probe",
      launched is False and remaining_held == (True, "newer-save") and not mock_rec.called,
      (launched, remaining_held, mock_rec.called))
with A._reconcile_held_lock:
    A._reconcile_held = None


# ── B78: verify_runtime_api_health validates Radarr with blank URL/key & daily window not burned early ──
print("B78: Radarr blank credentials fail at startup & daily window waits for build_candidates")
E.RUN_MODE = "headroom"
E.USE_PLEX = False
E.USE_JELLYFIN = False
E.RADARR_OVERSEERR_SECTION_ID = "1"
E.RADARR_URL = ""
E.RADARR_API_KEY = ""
aborted = []
with mock.patch.object(E, "_abort_api_failure", side_effect=lambda msg, **kw: aborted.append(msg) or (_ for _ in ()).throw(SystemExit(1))):
    try:
        E.verify_runtime_api_health()
    except SystemExit:
        pass
check("verify_runtime_api_health aborts when RADARR_OVERSEERR_SECTION_ID set with blank URL/key",
      len(aborted) == 1 and "Radarr" in aborted[0], aborted)

# _run_gate should NOT call write_last_cleanup_date() before build_candidates()
E.DAILY_RUN_TIME = "00:00"
E.HEADROOM_GB = 50
E.REDLINE_GB = None
E.MAX_LIBRARY_GB = None
with mock.patch.object(E, "write_last_cleanup_date") as mock_wcd, \
     mock.patch.object(E, "read_last_cleanup_date", return_value="2000-01-01"), \
     mock.patch.object(E, "log"), mock.patch.object(E, "log_blank"):
    exited = E._run_gate(
        _manual_cleanup=False, _is_sim=False, daily_breach=True, redline_hit=False,
        immediate_trigger=False, trigger="Headroom", to_free_gb=10.0, to_free_bytes=10 * 10**9,
        used_gb=600.0, max_gb=550.0, free_gb=400.0, library_gb=300.0,
    )
check("_run_gate does not burn daily window before build_candidates()",
      exited is False and not mock_wcd.called, (exited, mock_wcd.called))


# ── B79: extract_file_path fallback, Tautulli pagination/dedup, _merge_candidates_by_path ──
print("B79: extract_file_path, Tautulli pagination/dedup, candidate merge")
E.MONITOR_DIRS = [str(LIB / "movies")]
E._reset_library_index() if hasattr(E, "_reset_library_index") else None
resolved = E.extract_file_path({
    "file": "/nonexistent/stale/missing.mkv",
    "path": str(MOVIE_A),
    "file_size": 4096,
}, quiet=True)
check("extract_file_path continues past unresolvable first key to resolvable fallback",
      resolved == MOVIE_A, resolved)

# Tautulli pagination respects recordsFiltered across short pages and keeps keyless rows distinct
pages_served = [
    {"recordsFiltered": 3, "data": [
        {"title": "Keyless 1"},
        {"title": "Keyless 2"},
    ]},
    {"recordsFiltered": 3, "data": [
        {"title": "Movie 3", "rating_key": "rk3", "file": str(MOVIE_A)},
    ]},
]
page_calls = []


def _fake_tautulli(cmd, **kw):
    if cmd == "get_libraries":
        return [{"section_id": "1", "section_type": "movie", "section_name": "Movies", "is_active": 1}]
    if cmd == "get_library_media_info":
        page_calls.append(kw.get("start"))
        idx = len(page_calls) - 1
        return pages_served[idx] if idx < len(pages_served) else {"recordsFiltered": 3, "data": []}
    if cmd == "get_history":
        return {"recordsFiltered": 0, "data": []}
    return {}


with mock.patch.object(E, "tautulli_api", side_effect=_fake_tautulli), \
     mock.patch.object(E, "log"):
    movies_t = E.get_all_movies_from_tautulli()
check("Tautulli pagination advances by len(rows) until recordsFiltered and does not collapse keyless rows",
      page_calls == [0, 2] and len(movies_t) == 3,
      (page_calls, len(movies_t)))

# _merge_candidates_by_path preserves _jf_source_id and earliest added_at
merged_c, dup_n = E._merge_candidates_by_path([
    {
        "path": MOVIE_A, "title": "Alpha", "source": "plex", "rating_key": "101",
        "play_count": 1, "last_played": 1000, "added_at": 5000, "distinct_users": 1,
        "bitrate": 1000, "section_id": "1",
    },
    {
        "path": MOVIE_A, "title": "Alpha", "source": "jellyfin", "rating_key": "jf:abc99",
        "play_count": 2, "last_played": 2000, "added_at": 3000, "distinct_users": 2,
        "bitrate": 1000, "section_id": None,
    },
])
check("_merge_candidates_by_path preserves _jf_source_id and merges added_at",
      dup_n == 1 and len(merged_c) == 1
      and merged_c[0].get("_jf_source_id") == "jf:abc99"
      and merged_c[0].get("added_at") == 3000
      and merged_c[0].get("play_count") == 3,
      merged_c)

print(f"\nResult: {len(fails)} failure(s)")
if fails:
    sys.exit(1)
