"""Regression tests for B62, B63, B65, B66, B70, B72, B74, B75, B76."""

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

TMP = Path(tempfile.mkdtemp(prefix="mr_batch5a_"))
LIB = TMP / "library"
CFG_DIR = TMP / "config"
(LIB / "movies").mkdir(parents=True)
CFG_DIR.mkdir(parents=True)
OUTSIDE_SECRET = TMP / "outside.txt"
OUTSIDE_SECRET.write_text("top secret", encoding="utf-8")

os.environ["MEDIAREDUCER_LIBRARY_PATH"] = str(LIB)
os.environ["MEDIAREDUCER_CONFIG_DIR"] = str(CFG_DIR)
os.environ["MEDIAREDUCER_CONFIG"] = str(CFG_DIR / "config.json")

import app as A
import db
import engine as E

A.CONFIG_PATH = CFG_DIR / "config.json"
A.FILESYSTEM_CHECK_PATH = str(LIB)
E.LIBRARY_ROOT = LIB
E.OUTPUT_DIR = CFG_DIR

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


# ── B62: Path traversal rejection in library path helpers ────────────────────
print("B62: library path traversal containment")
check("app _normalize_library_path rejects /library/..",
      A._normalize_library_path(f"{LIB}/..") is None)
check("app _normalize_library_path rejects ../outside",
      A._normalize_library_path("../outside.txt") is None)
check("app _normalize_library_path rejects nested escape",
      A._normalize_library_path(f"{LIB}/movies/../../outside.txt") is None)
check("app _normalize_library_path normalizes valid subfolder",
      A._normalize_library_path("movies") == f"{LIB}/movies")
check("app _config_file_issues flags MONITOR_DIRS with ..",
      any(i["key"] == "MONITOR_DIRS"
          for i in A._config_file_issues({"MONITOR_DIRS": [f"{LIB}/.."]})))
check("app _resolve_media_path_explained refuses escape under library prefix",
      A._resolve_media_path_explained(f"{LIB}/../outside.txt")[0] is None)
check("engine _normalize_library_path rejects /library/..",
      E._normalize_library_path(f"{LIB}/..") is None)
check("engine _normalize_library_path rejects ../outside",
      E._normalize_library_path("../outside.txt") is None)
E.MONITOR_DIRS = [f"{LIB}/..", "../outside", "movies"]
check("engine monitored_roots drops traversal entries",
      E.monitored_roots() == [LIB / "movies"], E.monitored_roots())
check("engine resolve_under_library refuses escape under library prefix",
      E.resolve_under_library(f"{LIB}/../outside.txt") is None)


# ── B63: /api/logs/archived/<filename> security ──────────────────────────────
print("B63: archived log file restrictions")
_write_cfg({"OUTPUT_DIR": str(CFG_DIR), "MONITOR_DIRS": [str(LIB / "movies")]})
logs_d = A.logs_dir()
logs_d.mkdir(parents=True, exist_ok=True)
(logs_d / "run.log").write_text("hello log\n", encoding="utf-8")
(logs_d / "evil.html").write_text("<script>alert(1)</script>", encoding="utf-8")
sym = logs_d / "link.log"
if sym.exists() or sym.is_symlink():
    sym.unlink()
sym.symlink_to(OUTSIDE_SECRET)

client = A.app.test_client()
r_ok = client.get("/api/logs/archived/run.log")
check("valid .log served 200 text/plain no-store",
      r_ok.status_code == 200
      and r_ok.mimetype == "text/plain"
      and "no-store" in (r_ok.headers.get("Cache-Control") or "")
      and r_ok.headers.get("X-Content-Type-Options") == "nosniff",
      (r_ok.status_code, r_ok.mimetype, dict(r_ok.headers)))
r_html = client.get("/api/logs/archived/evil.html")
check("non-.log extension rejected 404", r_html.status_code == 404, r_html.status_code)
r_sym = client.get("/api/logs/archived/link.log")
check("symlink rejected 404", r_sym.status_code == 404, r_sym.status_code)


# ── B65: /api/logs/section?kind=library ──────────────────────────────────────
print("B65: log section kind=library")
A.log_path().write_text(
    "====== READING LIBRARY ======\n"
    "Resolving file paths for 3 movies...\n"
    "====== SCORING ======\n"
    "Processing 3 unique movie entries.\n",
    encoding="utf-8",
)
r_lib = client.get("/api/logs/section?kind=library")
j_lib = r_lib.get_json()
check("GET /api/logs/section?kind=library returns 200 and stops before SCORING",
      r_lib.status_code == 200 and j_lib.get("ok") and j_lib.get("found")
      and "READING LIBRARY" in j_lib.get("content", "")
      and "SCORING" not in j_lib.get("content", ""),
      (r_lib.status_code, j_lib))


# ── B66: /api/debug/cache does not shadow stamp ──────────────────────────────
print("B66: /api/debug/cache stamp is a formatted string")
db_p = A.db_path()
with db.connect(db_p) as conn:
    db.set_meta(conn, "plan_config", {"HEADROOM_GB": 50})
HDR = {"X-MediaReducer": "1"}
r_cache = client.post("/api/debug/cache", headers=HDR)
j_cache = r_cache.get_json()
check("POST /api/debug/cache returns string stamp, not plan_config dict",
      r_cache.status_code == 200 and isinstance(j_cache.get("stamp"), str)
      and len(j_cache["stamp"]) >= 19,
      j_cache.get("stamp"))


# ── B70: load_config memo includes st_ino and save_config invalidates memo ───
print("B70: config memo invalidation on same-length atomic save")
_write_cfg({"HEADROOM_GB": 10, "OUTPUT_DIR": str(CFG_DIR), "MONITOR_DIRS": [str(LIB / "movies")]})
c1 = A.load_config()
# Same byte length change: 10 -> 20
c1_new = dict(c1)
c1_new["HEADROOM_GB"] = 20
A.save_config(c1_new)
c2 = A.load_config()
check("load_config immediately sees same-length save_config write",
      c2.get("HEADROOM_GB") == 20, c2.get("HEADROOM_GB"))


# ── B72: Concurrent IMDb downloads serialized & unique tmp files ─────────────
print("B72: concurrent /api/imdb/download serialized")
imdb_p = A.imdb_ratings_path()
imdb_p.unlink(missing_ok=True)
call_count = 0
started = threading.Event()
release = threading.Event()


def _fake_download(url):
    global call_count
    call_count += 1
    started.set()
    release.wait(timeout=2.0)
    return b"tconst\taverageRating\tnumVotes\ntt0000001\t7.5\t1000\n"


results = []


def _worker():
    c = A.app.test_client()
    r = c.post("/api/imdb/download", headers=HDR)
    results.append(r.status_code)


with mock.patch.object(A, "_download_imdb_gz", side_effect=_fake_download):
    t1 = threading.Thread(target=_worker)
    t1.start()
    started.wait(timeout=2.0)
    t2 = threading.Thread(target=_worker)
    t2.start()
    time.sleep(0.15)
    release.set()
    t1.join(timeout=5.0)
    t2.join(timeout=5.0)

check("concurrent IMDb downloads only fetch once (200 + 429)",
      call_count == 1 and sorted(results) == [200, 429],
      (call_count, results))
check("no leftover .tmp files after IMDb download",
      not list(CFG_DIR.glob("title.ratings.tsv.*.tmp")))


# ── B74: api_save_config allowlist & MAX_CONTENT_LENGTH ──────────────────────
print("B74: api_save_config allowlist and MAX_CONTENT_LENGTH")
check("MAX_CONTENT_LENGTH is configured",
      isinstance(A.app.config.get("MAX_CONTENT_LENGTH"), int)
      and A.app.config["MAX_CONTENT_LENGTH"] >= 1024 * 1024)
_write_cfg({
    "HEADROOM_GB": 20,
    "REDLINE_GB": None,
    "MAX_HEADROOM_PCT": 15,
    "DELETE_DELAY_DAYS": 1,
    "RUN_MODE": "off",
    "OUTPUT_DIR": str(CFG_DIR),
    "MONITOR_DIRS": [str(LIB / "movies")],
    "_RADARR_DETECTED_SECTION_ID": "real-sec-42",
})
payload = dict(A.load_config())
payload["EVIL_EXTRA_KEY"] = "injected"
payload["_RADARR_DETECTED_SECTION_ID"] = "forged-sec-99"
payload["_RUN_MODE_AUTOPAUSE_REASON"] = "forged-reason"
with mock.patch.object(A, "_health_for_config_save", return_value={"critical_ok": True}):
    r_save = client.post("/api/config", json=payload, headers=HDR)
raw_disk = json.loads(A.CONFIG_PATH.read_text(encoding="utf-8"))
check("api_save_config drops unallowlisted keys and forged internal keys",
      r_save.status_code == 200
      and "EVIL_EXTRA_KEY" not in raw_disk
      and raw_disk.get("_RADARR_DETECTED_SECTION_ID") == "real-sec-42"
      and "_RUN_MODE_AUTOPAUSE_REASON" not in raw_disk,
      (r_save.status_code, r_save.get_json(), raw_disk.get("_RADARR_DETECTED_SECTION_ID")))


# ── B75: _coerce_float rejects NaN/inf/bool & scoring handles OverflowError ──
print("B75: non-finite & bool float rejection")
check("_coerce_float rejects True", A._coerce_float(True) == (None, False))
check("_coerce_float rejects NaN", A._coerce_float("nan") == (None, False))
check("_coerce_float rejects inf", A._coerce_float("inf") == (None, False))
check("_coerce_float rejects -inf", A._coerce_float(float("-inf")) == (None, False))
check("_coerce_float accepts finite float", A._coerce_float("12.5") == (12.5, True))

bad_score_cfg = {
    "GRACE_PERIOD_DAYS": "inf",
    "SCORE_BALANCE": "nan",
    "MAX_IMDB_RATING": "inf",
    "NEAR_TIE_PTS": "nan",
    "QUALITY_BIAS": float("inf"),
    "MAX_STALENESS_MONTHS": True,
}
A._normalize_retention_scoring(bad_score_cfg)
check("_normalize_retention_scoring safely defaults inf/nan/bool",
      bad_score_cfg["GRACE_PERIOD_DAYS"] == 30
      and bad_score_cfg["SCORE_BALANCE"] == 50
      and bad_score_cfg["MAX_IMDB_RATING"] is None
      and bad_score_cfg["NEAR_TIE_PTS"] is None
      and bad_score_cfg["QUALITY_BIAS"] == 0
      and bad_score_cfg["MAX_STALENESS_MONTHS"] == 36,
      bad_score_cfg)

st_nan = A._space_threshold_state(
    {"HEADROOM_GB": 50, "MAX_HEADROOM_PCT": "inf", "REDLINE_GB": "nan"},
    disk={"used_gb": 100, "total_gb": 1000, "free_gb": 900, "pct_used": 10},
    library_gb=50.0,
)
check("_space_threshold_state blocks inf/nan without crashing",
      not st_nan.get("ok_for_cleanup") and not st_nan.get("ok_for_simulate")
      and bool(st_nan.get("simulate_tooltip")),
      st_nan)


# ── B76: Secret scrubbing for URL-/JSON-encoded secrets & IMDB_RATINGS_URL ──
print("B76: encoded secret and IMDB_RATINGS_URL credential scrubbing")
key_special = "sec+ret/key=with%20chars\"quote"
_auth = ":".join(("alice", "SuperSecretPass99"))
imdb_priv = "https://" + _auth + "@private.imdb.internal/ratings.tsv.gz"
cfg_scrub = {
    "TAUTULLI_API_KEY": key_special,
    "IMDB_RATINGS_URL": imdb_priv,
}
san = A._ReportSanitizer(cfg_scrub)
from urllib.parse import quote, quote_plus
sample_text = (
    f"raw={key_special} "
    f"url={quote(key_special, safe='')} "
    f"plus={quote_plus(key_special)} "
    f"json={json.dumps(key_special)} "
    f"imdb={imdb_priv}"
)
scrubbed = san.scrub(sample_text)
check("_ReportSanitizer scrubs raw, url-encoded, quote_plus, json-escaped secrets & IMDB auth",
      key_special not in scrubbed
      and quote(key_special, safe="") not in scrubbed
      and quote_plus(key_special) not in scrubbed
      and "SuperSecretPass99" not in scrubbed
      and "private.imdb.internal" not in scrubbed,
      scrubbed)

_write_cfg({
    "TAUTULLI_API_KEY": key_special,
    "IMDB_RATINGS_URL": imdb_priv,
    "OUTPUT_DIR": str(CFG_DIR),
    "MONITOR_DIRS": [str(LIB / "movies")],
})
with A.app.test_request_context("/api/debug/test"):
    resp = A.app.response_class(
        response=json.dumps({
            "ok": True,
            "text": f"err: {quote(key_special, safe='')} and {imdb_priv}",
        }),
        mimetype="application/json",
    )
    resp = A._scrub_debug_secrets(resp)
    body = resp.get_data(as_text=True)
check("_scrub_debug_secrets scrubs URL-encoded key & IMDB_RATINGS_URL credentials",
      quote(key_special, safe="") not in body
      and "SuperSecretPass99" not in body,
      body)

print(f"\nResult: {len(fails)} failure(s)")
if fails:
    sys.exit(1)
