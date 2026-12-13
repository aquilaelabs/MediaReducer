"""Regression tests for B26, B67, B68, B69."""

import json
import os
import sys
import tempfile
import threading
import time
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

TMP = Path(tempfile.mkdtemp(prefix="mr_batch5b1b_"))
LIB = TMP / "library"
CFG_DIR = TMP / "config"
(LIB / "tv").mkdir(parents=True)
CFG_DIR.mkdir(parents=True)

os.environ["MEDIAREDUCER_LIBRARY_PATH"] = str(LIB)
os.environ["MEDIAREDUCER_CONFIG_DIR"] = str(CFG_DIR)
os.environ["MEDIAREDUCER_CONFIG"] = str(CFG_DIR / "config.json")

import app as A

A.CONFIG_PATH = CFG_DIR / "config.json"
A.FILESYSTEM_CHECK_PATH = str(LIB)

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


# ── B26: TV season watch-history collapse guard ──────────────────────────────
print("B26: TV season watch-history reset guard")
old_tv = [
    {
        "media_type": "tv", "title": f"Show {i}", "year": 2020,
        "source_id": f"plex:{i}", "path": f"{LIB}/tv/Show {i}",
        "tv_status": "ended", "tv_in_scope": True,
        "tv_seasons": [{"n": 1, "eps": 10, "eps_watched": 10, "size_bytes": 10**9, "last_played": 1700000000}],
    }
    for i in range(6)
]
wiped_tv = [
    {
        "media_type": "tv", "title": f"Show {i}", "year": 2020,
        "source_id": f"plex:{i}", "path": f"{LIB}/tv/Show {i}",
        "tv_status": "ended", "tv_in_scope": True,
        "tv_seasons": [{"n": 1, "eps": 10, "eps_watched": 0, "size_bytes": 10**9, "last_played": 0}],
    }
    for i in range(6)
]
drop = A._tv_watch_history_collapse(old_tv, wiped_tv)
check("_tv_watch_history_collapse detects collapse from 6 -> 0 watched seasons",
      drop == (6, 0), drop)

_write_cfg({
    "OUTPUT_DIR": str(CFG_DIR),
    "MONITOR_DIRS": [str(LIB / "tv")],
    "TV_CLEANUP_ENABLED": True,
    "HEADROOM_GB": 500,
    "USE_PLEX": True,
    "PLEX_URL": "http://127.0.0.1:32400",
    "PLEX_TOKEN": "tok",
})
cfg = A.load_config()
with mock.patch.object(A, "_tv_fresh_rows_strict", return_value=wiped_tv), \
     mock.patch.object(A, "_read_library_snapshot", return_value=({"movies": old_tv}, None)):
    rep_exec = A._run_tv_cleanup_pass(cfg, execute=True)
check("real TV cleanup pass aborts fail-closed on watch-history collapse",
      bool(rep_exec.get("aborted")) and "watch history" in rep_exec["aborted"].lower()
      and not rep_exec.get("deleted_seasons"),
      rep_exec)


# ── B67: TV marks included in marked_count, unschedule, and reconcile keys ───
print("B67: TV marks in marked_count, _unschedule_pending_marks, and _RECONCILE_PURE_KEYS")
check("TV settings included in _RECONCILE_PURE_KEYS",
      {"TV_CLEANUP_ENABLED", "TV_SEASON_ELIGIBILITY", "TV_MAX_SEASON_EPISODES",
       "TV_WATCH_WEIGHT", "TV_SERIES_WATCH_BUMP"}.issubset(set(A._RECONCILE_PURE_KEYS)))

# Mark 2 TV seasons with 0 movies queued -> marked_count must be 2 (not 0)
A._save_tv_cleanup_state({
    "marked": {
        "plex:1:s1": {"marked_at": time.time(), "delay_days": 3, "title": "Show 1", "season": 1,
                      "path": str(LIB / "tv" / "Show 1"), "size_bytes": 2 * 10**9, "score": 10.0},
        "plex:2:s1": {"marked_at": time.time(), "delay_days": 3, "title": "Show 2", "season": 1,
                      "path": str(LIB / "tv" / "Show 2"), "size_bytes": 2 * 10**9, "score": 12.0},
    },
})
with mock.patch.object(A, "_read_library_snapshot", return_value=({"movies": []}, None)), \
     mock.patch.object(A, "_pending_raw", return_value={}), \
     mock.patch.object(A, "_connection_health_for_ui", return_value={"critical_ok": True}):
    st_json = A.app.test_client().get("/api/status").get_json()
check("api_status marked_count counts marked TV seasons when 0 movies queued",
      st_json.get("marked_count") == 2, st_json.get("marked_count"))

unsched = A._unschedule_pending_marks()
check("_unschedule_pending_marks clears TV season marks too",
      unsched == 2 and A._tv_marked_count() == 0,
      (unsched, A._tv_marked_count()))


# ── B68: Flat Plex TV dir, Jellyfin multi-version MediaSources, duplicate JF guard ──
print("B68: flat Plex show path, multi-version Jellyfin MediaSources, duplicate JF merge guard")


def _fake_plex_get(url, token, path, timeout=15):
    if path == "/library/sections":
        return {"MediaContainer": {"Directory": [{"key": "2", "type": "show"}]}}
    if "/all?type=2" in path:
        return {"MediaContainer": {"Metadata": [
            {"ratingKey": "10", "title": "Flat Show", "year": 2021, "addedAt": 1000},
            {"ratingKey": "11", "title": "Nested Show", "year": 2022, "addedAt": 1000},
        ]}}
    if "/all?type=4" in path:
        return {"MediaContainer": {"Metadata": [
            {"grandparentRatingKey": "10", "parentIndex": 1, "addedAt": 1000,
             "Media": [{"Part": [{"size": 5000, "file": "/data/tv/Flat Show/S01E01.mkv"}]}]},
            {"grandparentRatingKey": "11", "parentIndex": 1, "addedAt": 1000,
             "Media": [{"Part": [{"size": 5000, "file": "/data/tv/Nested Show/Season 01/S01E01.mkv"}]}]},
        ]}}
    return {}


with mock.patch.object(A, "_plex_get", side_effect=_fake_plex_get):
    px_rows = A._plex_series_inventory({"plex_url": "http://127.0.0.1:32400", "plex_token": "tok"})
by_t = {r["title"]: r["path"] for r in (px_rows or [])}
check("flat Plex TV library keeps series folder instead of climbing to /data/tv",
      by_t.get("Flat Show") == "/data/tv/Flat Show"
      and by_t.get("Nested Show") == "/data/tv/Nested Show",
      by_t)


def _fake_jf_get(url, key, path, params=None, timeout=15):
    if path == "/Items":
        return {"Items": [{"Path": "/media/tv/Multi"}]}
    if path.endswith("/Episodes"):
        return {"Items": [{
            "ParentIndexNumber": 1,
            "Path": "/media/tv/Multi/Season 01/S01E01 - 1080p.mkv",
            "MediaSources": [
                {"Path": "/media/tv/Multi/Season 01/S01E01 - 1080p.mkv", "Size": 1000},
                {"Path": "/media/tv/Multi/Season 01/S01E01 - 4K.mkv", "Size": 4000},
            ],
        }]}
    return {}


with mock.patch.object(A, "_jellyfin_get", side_effect=_fake_jf_get), \
     mock.patch.object(A, "_effective_connection_values", return_value={"jellyfin_url": "http://127.0.0.1:8096", "jellyfin_key": "k"}):
    rels, err = A._tv_season_relpaths(cfg, "jellyfin:abc", 1, "Multi")
rel_strs = [str(p) for p, _ in rels]
check("Jellyfin multi-version episode collects ALL MediaSources paths",
      err is None and len(rels) == 2
      and "Season 01/S01E01 - 1080p.mkv" in rel_strs
      and "Season 01/S01E01 - 4K.mkv" in rel_strs,
      (err, rels))

merged_tv = A._merge_tv_sources(
    jf_rows=[
        {"title": "Twin", "year": 2020, "imdb_id": "tt1111111", "jf_source_id": "jellyfin:first",
         "source_id": "jellyfin:first", "tv_seasons": [{"n": 1, "eps": 1, "size_bytes": 100}],
         "size_bytes": 100, "size_gb": 0.0, "tv_episodes": 1},
        {"title": "Twin", "year": 2020, "imdb_id": "tt1111111", "jf_source_id": "jellyfin:second",
         "source_id": "jellyfin:second", "tv_seasons": [{"n": 1, "eps": 1, "size_bytes": 200}],
         "size_bytes": 200, "size_gb": 0.0, "tv_episodes": 1},
    ],
    px_rows=[
        {"title": "Twin", "year": 2020, "imdb_id": "tt1111111", "source_id": "plex:99",
         "tv_seasons": [{"n": 1, "eps": 1, "size_bytes": 100}],
         "size_bytes": 100, "size_gb": 0.0, "tv_episodes": 1},
    ],
)
px_merged = next(r for r in merged_tv if r.get("source_id") == "plex:99")
check("_merge_tv_sources does not let a duplicate Jellyfin row overwrite jf_source_id",
      len(merged_tv) == 2 and px_merged.get("jf_source_id") == "jellyfin:first",
      merged_tv)


# ── B69: force_stop_script handles in-process TV pass ────────────────────────
print("B69: force_stop_script stops in-process TV cleanup pass and marks progress terminal")
A._run_active = True
A._run_process = None
A._tv_pass_active = True
A._tv_pass_done.clear()
A._run_stop_requested.clear()


def _sim_tv_pass_exit():
    # Wait until stop is requested, then finish cleanly
    if A._run_stop_requested.wait(timeout=2.0):
        A._tv_pass_active = False
        A._tv_pass_done.set()


t = threading.Thread(target=_sim_tv_pass_exit)
t.start()
try:
    ok_fs, msg_fs = A.force_stop_script()
    t.join(timeout=3.0)
finally:
    A._run_active = False
    A._tv_pass_active = False
    A._tv_pass_done.set()
    A._run_stop_requested.clear()
prog = json.loads(A.progress_path().read_text(encoding="utf-8"))
check("force_stop_script signals, waits for TV pass, and marks progress.json terminal",
      ok_fs is True and "TV cleanup" in msg_fs and prog.get("status") == "stopped",
      (ok_fs, msg_fs, prog))

print(f"\nResult: {len(fails)} failure(s)")
if fails:
    sys.exit(1)
