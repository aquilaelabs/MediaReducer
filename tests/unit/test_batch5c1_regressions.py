"""Regression tests for B3, B19, B20, B21, B22, B23, B24."""

import fcntl
import gzip
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

TMP = Path(tempfile.mkdtemp(prefix="mr_batch5c1_"))
LIB = TMP / "library"
CFG_DIR = TMP / "config"
(LIB / "movies").mkdir(parents=True)
CFG_DIR.mkdir(parents=True)

os.environ["MEDIAREDUCER_LIBRARY_PATH"] = str(LIB)
os.environ["MEDIAREDUCER_CONFIG_DIR"] = str(CFG_DIR)
os.environ["MEDIAREDUCER_CONFIG"] = str(CFG_DIR / "config.json")

import app as A
import engine as E

A.CONFIG_PATH = CFG_DIR / "config.json"
A.FILESYSTEM_CHECK_PATH = str(LIB)
E.LIBRARY_ROOT = LIB
E.OUTPUT_DIR = CFG_DIR
E.IMDB_RATINGS_PATH = CFG_DIR / "title.ratings.tsv"
E.LOGFILE = CFG_DIR / "lastrun.log"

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


# ── B3: Fresh unreadable/empty IMDb .tsv falls back to download / local .gz ──
print("B3: unreadable fresh IMDb TSV recovers from local .gz & download rejects garbled TSV")
E._IMDB_RATINGS_MEMO = None
E.RUN_MODE = "debug_sim"
E.IMDB_RATINGS_PATH.write_bytes(b"\xff\xfe\x00not-utf8-garbled")
gz_path = E.IMDB_RATINGS_PATH.with_name(E.IMDB_RATINGS_PATH.name + ".gz")
valid_tsv = b"tconst\taverageRating\tnumVotes\ntt0133093\t8.7\t2000000\n"
gz_path.write_bytes(gzip.compress(valid_tsv))
with mock.patch.object(E.urllib.request, "urlopen", side_effect=OSError("offline")), \
     mock.patch.object(E, "log"), mock.patch.object(E, "record_issue"):
    ratings = E.ensure_imdb_ratings()
check("fresh corrupt title.ratings.tsv unpacks local .gz fallback instead of aborting",
      ratings.get("tt0133093") == (8.7, 2000000), ratings)

# api_imdb_download rejects TSV with header-only / zero valid rows
_write_cfg({"OUTPUT_DIR": str(CFG_DIR), "MONITOR_DIRS": [str(LIB / "movies")]})
A.imdb_ratings_path().unlink(missing_ok=True)
client = A.app.test_client()
with mock.patch.object(A, "_download_imdb_gz", return_value=b"tconst\taverageRating\tnumVotes\nbad\trow\tnope\n"):
    r_bad = client.post("/api/imdb/download", headers=HDR)
check("api_imdb_download rejects garbled body with 0 valid rows and does not write file",
      r_bad.status_code == 400 and not A.imdb_ratings_path().exists(),
      (r_bad.status_code, r_bad.get_json()))


# ── B19: Engine unhandled crash writes traceback to stderr and exits 1 ───────
print("B19: engine crash traceback logging")
src_engine = (ROOT / "engine.py").read_text(encoding="utf-8")
check("engine __main__ catches Exception and logs traceback.format_exc()",
      "traceback.format_exc()" in src_engine and "sys.stderr.write(tb)" in src_engine)
src_app = (ROOT / "app.py").read_text(encoding="utf-8")
check("app run_script captures engine stderr into engine-stderr.log",
      "engine-stderr.log" in src_app)


# ── B20: _graceful_shutdown waits for in-process TV pass ─────────────────────
print("B20: _graceful_shutdown waits for in-process TV cleanup pass")
A._shutting_down = False
A._run_active = True
A._run_process = None
A._tv_pass_active = True
A._tv_pass_done.clear()
A._run_stop_requested.clear()
tv_finished = []


def _tv_worker_sim():
    if A._run_stop_requested.wait(timeout=2.0):
        time.sleep(0.15)
        tv_finished.append("done")
        A._tv_pass_active = False
        A._tv_pass_done.set()


th = threading.Thread(target=_tv_worker_sim)
th.start()
exited = None
try:
    with mock.patch.object(A, "_mark_progress_terminal"):
        A._graceful_shutdown(signal.SIGTERM, None)
except SystemExit as e:
    exited = e.code
finally:
    th.join(timeout=3.0)
    A._shutting_down = False
    A._run_active = False
    A._tv_pass_active = False
    A._tv_pass_done.set()
    A._run_stop_requested.clear()
check("_graceful_shutdown signals stop and waits for in-process TV pass before exiting",
      exited == 0 and tv_finished == ["done"], (exited, tv_finished))


# ── B21: Cross-process flock prevents concurrent engine runs ─────────────────
print("B21: fcntl.flock prevents overlapping engine.py runs")
lock_file = CFG_DIR / ".engine.lock"
held_fd = os.open(str(lock_file), os.O_CREAT | os.O_RDWR, 0o600)
fcntl.flock(held_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
try:
    env = os.environ.copy()
    env["MEDIAREDUCER_CONFIG"] = str(A.CONFIG_PATH)
    env["MEDIAREDUCER_MODE_OVERRIDE"] = "debug_info"
    proc = subprocess.run(
        [sys.executable, str(ROOT / "engine.py")],
        env=env, capture_output=True, text=True, timeout=15,
    )
finally:
    fcntl.flock(held_fd, fcntl.LOCK_UN)
    os.close(held_fd)
check("second concurrent engine.py exits 1 without colliding when .engine.lock is held",
      proc.returncode == 1 and "already running" in proc.stderr,
      (proc.returncode, proc.stderr))


# ── B22: Debug Cleanup preview keeps marks on unmounted branch ───────────────
print("B22: Debug Cleanup preview shares fast-path selection and keeps unmounted branch marks")
unmounted_branch = LIB / "offline_array" / "Film (2020)" / "Film (2020).mkv"
E.MONITOR_DIRS = [str(LIB / "movies"), str(LIB / "offline_array")]
logged = []
with mock.patch.object(E, "log", side_effect=lambda m="": logged.append(str(m))):
    sel = E._select_fast_path_plan(
        [(str(unmounted_branch), {"title": "Offline Film", "score": 10.0, "size_bytes": 5 * 10**9})],
        {str(unmounted_branch)},
        is_protected=lambda *a: False,
        join={},
        fresh={},
        preview=True,
    )
check("Debug Cleanup preview marks offline branch as unmounted (not dead/dropped)",
      sel["unmounted"] == 1 and sel["dead"] == []
      and any("not mounted" in ln for ln in logged)
      and not any("dropped from queue" in ln for ln in logged),
      (sel, logged))


# ── B23: Stale Configuration & Filtering/Scoring tabs get 409 ────────────────
print("B23: stale config revision rejected with 409")
_write_cfg({
    "HEADROOM_GB": 50,
    "REDLINE_GB": None,
    "MAX_HEADROOM_PCT": 15,
    "DELETE_DELAY_DAYS": 1,
    "RUN_MODE": "off",
    "SCORE_BALANCE": 50,
    "OUTPUT_DIR": str(CFG_DIR),
    "MONITOR_DIRS": [str(LIB / "movies")],
})
tab_a_cfg = A.load_config()
tab_a_rev = A._config_revision(tab_a_cfg, scope="config")
tab_b_payload = dict(tab_a_cfg, HEADROOM_GB=80)
with mock.patch.object(A, "_health_for_config_save", return_value={"critical_ok": True}), \
     mock.patch.object(A, "_reconcile_after_save", return_value="none"), \
     mock.patch.object(A, "run_summary", return_value=(False, "skip")):
    r_b = client.post("/api/config", json=tab_b_payload,
                      headers={**HDR, "X-Config-Revision": tab_a_rev})
    r_a_stale = client.post("/api/config", json=dict(tab_a_cfg, LOG_RETENTION_DAYS=45),
                            headers={**HDR, "X-Config-Revision": tab_a_rev})
check("Tab B saves with fresh revision, Tab A stale save rejected 409 without reverting Headroom",
      r_b.status_code == 200 and r_a_stale.status_code == 409
      and A.load_config().get("HEADROOM_GB") == 80,
      (r_b.status_code, r_a_stale.status_code, A.load_config().get("HEADROOM_GB")))

score_rev = A._config_revision(A.load_config(), scope="score")
with mock.patch.object(A, "_reconcile_after_save", return_value="none"):
    rs1 = client.post("/api/score-config", json={"SCORE_BALANCE": 70},
                      headers={**HDR, "X-Config-Revision": score_rev})
    rs2 = client.post("/api/score-config", json={"SCORE_BALANCE": 30},
                      headers={**HDR, "X-Config-Revision": score_rev})
check("stale /api/score-config save rejected 409 without reverting SCORE_BALANCE",
      rs1.status_code == 200 and rs2.status_code == 409
      and A.load_config().get("SCORE_BALANCE") == 70,
      (rs1.status_code, rs2.status_code, A.load_config().get("SCORE_BALANCE")))


# ── B24: Failed reconcile_from_snapshot exits non-zero ───────────────────────
print("B24: failed reconcile exits 1")
E._release_engine_lock()
E._MODE_OVERRIDE = "reconcile"
rc_code = None
with mock.patch.object(E, "_load_config_from_file"), \
     mock.patch.object(E, "reconcile_from_snapshot", side_effect=RuntimeError("corrupt db")), \
     mock.patch.object(E, "log"), mock.patch.object(E, "reset_log"), \
     mock.patch.object(E, "debug_startup"):
    try:
        E.main()
    except SystemExit as e:
        rc_code = e.code
    finally:
        E._release_engine_lock()
check("failed reconcile_from_snapshot raises SystemExit(1)", rc_code == 1, rc_code)

print(f"\nResult: {len(fails)} failure(s)")
if fails:
    sys.exit(1)
