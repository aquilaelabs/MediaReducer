"""Regression tests for protection, watch-history, and reconcile bugs:
B28 (Plex _match_keys & metadata Guid lookup), B29 (Jellyfin BoxSet across all users),
B30 (IMDb-ID protection in _make_protection_check / snapshot / _revalidate_pending_marks),
B31 (non-ASCII TV series normalization), B32 (TV same-title distinct show isolation),
B33 (newly-watched user bump, Played=True with PlayCount=0, upkeep favorites),
B34 (_reconcile_after_save preserving _reconcile_held across pure-key saves).
"""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tmpout  # noqa: E402

OUT = Path(_tmpout.config())
import app as A  # noqa: E402
import engine as E  # noqa: E402
_tmpout.redirect_engine(E)

ok = True


def check(name, cond, extra=""):
    global ok
    if not cond:
        ok = False
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"   {extra}"))


E.log = lambda *a, **k: None

# ── B28: Plex fetch_protected_paths enriches missing Guids via /library/metadata/{rk} ──
orig_plex_req = E.plex_request
orig_use_plex = E.USE_PLEX
orig_plex_url = E.PLEX_URL
orig_plex_tok = E.PLEX_TOKEN
orig_prot_cols = E.PROTECTED_COLLECTIONS
orig_run_mode = E.RUN_MODE
try:
    E.USE_PLEX = True
    E.PLEX_URL = "http://plex:32400"
    E.PLEX_TOKEN = "tok"
    E.PROTECTED_COLLECTIONS = {"Keepers"}
    E.RUN_MODE = "headroom"
    meta_calls = []

    def fake_plex(path):
        if path == "/library/sections":
            return 200, {"MediaContainer": {"Directory": [{"type": "movie", "key": "1"}]}}
        if path == "/library/sections/1/collections":
            return 200, {"MediaContainer": {"Metadata": [{"title": "Keepers", "ratingKey": "c1"}]}}
        if path == "/library/collections/c1/children":
            # Has Media/Part (so item_paths is non-empty) but omits Guid
            return 200, {"MediaContainer": {"Metadata": [{
                "ratingKey": "rk42",
                "Media": [{"Part": [{"file": "/srv/Movies/Film (2020)/film.mkv"}]}],
            }]}}
        if path == "/library/metadata/rk42":
            meta_calls.append(path)
            return 200, {"MediaContainer": {"Metadata": [{
                "ratingKey": "rk42",
                "Guid": [{"id": "imdb://tt1234567"}, {"id": "tmdb://98765"}],
            }]}}
        return 404, None

    E.plex_request = fake_plex
    p_paths, p_keys, p_imdb, p_tmdb = E.fetch_protected_paths()
    check("B28: metadata endpoint fetched when collection children omit Guid",
          meta_calls == ["/library/metadata/rk42"], meta_calls)
    check("B28: IMDb and TMDb IDs populated from metadata lookup",
          "tt1234567" in p_imdb and "98765" in p_tmdb, (p_imdb, p_tmdb))
finally:
    E.plex_request = orig_plex_req
    E.USE_PLEX = orig_use_plex
    E.PLEX_URL = orig_plex_url
    E.PLEX_TOKEN = orig_plex_tok
    E.PROTECTED_COLLECTIONS = orig_prot_cols
    E.RUN_MODE = orig_run_mode

# ── B29: Jellyfin protected BoxSets union across ALL users, not just users[0] ──
orig_jf_req = E._jellyfin_request
orig_use_jf = E.USE_JELLYFIN
orig_jf_cols = E.JELLYFIN_PROTECTED_COLLECTIONS
try:
    E.USE_JELLYFIN = True
    E.JELLYFIN_PROTECTED_COLLECTIONS = {"Family Keepers"}
    E.RUN_MODE = "headroom"

    def fake_jf(path, params=None, timeout=30):
        params = params or {}
        if path == "Users":
            return [{"Id": "kids-user"}, {"Id": "admin-user"}]
        if path == "Users/kids-user/Items" and params.get("IncludeItemTypes") == "BoxSet":
            return {"Items": [{"Id": "box1", "Name": "Family Keepers"}]}
        if path == "Users/admin-user/Items" and params.get("IncludeItemTypes") == "BoxSet":
            return {"Items": [{"Id": "box1", "Name": "Family Keepers"}]}
        if path == "Users/kids-user/Items" and params.get("ParentId") == "box1":
            return {"Items": [{"Id": "pg-movie", "ProviderIds": {"Imdb": "tt0000001"}}]}
        if path == "Users/admin-user/Items" and params.get("ParentId") == "box1":
            return {"Items": [
                {"Id": "pg-movie", "ProviderIds": {"Imdb": "tt0000001"}},
                {"Id": "r-rated-movie", "ProviderIds": {"Imdb": "tt0000002"}},
            ]}
        return {"Items": []}

    E._jellyfin_request = fake_jf
    jf_ids, jf_paths, jf_imdb, jf_tmdb = E._jellyfin_protected_items()
    check("B29: restricted movie hidden from users[0] is still protected via other user",
          "r-rated-movie" in jf_ids and "tt0000002" in jf_imdb, (jf_ids, jf_imdb))
finally:
    E._jellyfin_request = orig_jf_req
    E.USE_JELLYFIN = orig_use_jf
    E.JELLYFIN_PROTECTED_COLLECTIONS = orig_jf_cols

# ── B30: IMDb-ID protection in _make_protection_check and _snapshot_entry ──
snap_row = E._snapshot_entry("Legacy Movie", 1999, 7.0, 5000, 1, 1, 0, 0, 1000,
                             imdb_id="TT9999999", path="/library/Movies/legacy.mkv")
check("B30: _snapshot_entry persists normalized imdb_id",
      snap_row.get("imdb_id") == "tt9999999", snap_row.get("imdb_id"))
prot_fn = E._make_protection_check(set(), set(), set(), set(), set(), set(), set(),
                                   plex_imdb={"tt9999999"})
check("B30: _make_protection_check matches Plex IMDb ID from snapshot",
      prot_fn("/library/Movies/other.mkv", None, snap_row) is True)
check("B30: _make_protection_check matches IMDb ID from queue entry",
      prot_fn("/library/Movies/other.mkv", {"imdb_id": "tt9999999"}, None) is True)
check("B30: _make_protection_check does not match unrelated IMDb ID",
      prot_fn("/library/Movies/other.mkv", None, {"imdb_id": "tt1111111"}) is False)

# ── B31: Unicode-aware _norm_series_title preserves non-Latin titles ──
check("B31: Japanese series title normalizes to non-empty distinct key",
      A._norm_series_title("進撃の巨人") == "進撃の巨人", A._norm_series_title("進撃の巨人"))
check("B31: Cyrillic series title normalizes cleanly",
      A._norm_series_title("Бригада!") == "бригада", A._norm_series_title("Бригада!"))
check("B31: Korean and Arabic series titles are distinct and non-empty",
      bool(A._norm_series_title("오징어 게임"))
      and A._norm_series_title("오징어 게임") != A._norm_series_title("مسلسل"))

# ── B32: Same-title distinct TV shows do not cross-contaminate watch/protection ──
orig_taut = A._tautulli_api_request
orig_jf_get = A._jellyfin_get
orig_plex_get = A._plex_get
try:
    def bsg_tautulli(conn, cmd, timeout=8, **params):
        if int(params.get("start") or 0) > 0:
            return {"data": [], "recordsFiltered": 1}
        return {"data": [{
            "grandparent_title": "Battlestar Galactica",
            "grandparent_rating_key": "2004",
            "user_id": 1, "rating_key": "ep1", "date": 1_700_000_000,
            "parent_media_index": 1,
        }], "recordsFiltered": 1}

    def bsg_jf(url, key, path, params=None, timeout=15):
        params = params or {}
        if path == "/Users":
            return [{"Id": "u1"}]
        if params.get("Filters") == "IsFavorite":
            return {"Items": [{"Id": "jf2004", "Name": "Battlestar Galactica",
                               "ProductionYear": 2004, "ProviderIds": {"Imdb": "tt0407362"}}]}
        if params.get("IncludeItemTypes") == "BoxSet":
            return {"Items": [{"Id": "b1", "Name": "Keep"}]}
        if params.get("ParentId") == "b1":
            return {"Items": [{"Type": "Series", "Id": "jf2004",
                               "Name": "Battlestar Galactica", "ProductionYear": 2004,
                               "ProviderIds": {"Imdb": "tt0407362"}}]}
        if params.get("Filters") == "IsPlayed":
            return {"Items": [{"SeriesId": "jf2004", "SeriesName": "Battlestar Galactica",
                               "Id": "jfe1", "ParentIndexNumber": 1,
                               "UserData": {"PlayCount": 2, "LastPlayedDate": "2024-01-01T00:00:00Z"}}]}
        return {"Items": []}

    def bsg_plex(url, token, path, timeout=15):
        if path == "/library/sections":
            return {"MediaContainer": {"Directory": [{"type": "show", "key": "2"}]}}
        if path == "/library/sections/2/collections":
            return {"MediaContainer": {"Metadata": [{"title": "Keep", "ratingKey": "c1"}]}}
        if path == "/library/collections/c1/children":
            return {"MediaContainer": {"Metadata": [{
                "title": "Battlestar Galactica", "ratingKey": "2004", "year": 2004,
            }]}}
        return {}

    A._tautulli_api_request = bsg_tautulli
    A._jellyfin_get = bsg_jf
    A._plex_get = bsg_plex
    bsg_rows = [
        A._new_tv_row(title="Battlestar Galactica", year=2004, path="/tv/BSG 2004",
                      seasons=[{"n": 1, "eps": 10, "size_bytes": 1000}], added_at=0,
                      status="ended", source_id="plex:2004", jf_source_id="jellyfin:jf2004",
                      imdb_id="tt0407362"),
        A._new_tv_row(title="Battlestar Galactica", year=1978, path="/tv/BSG 1978",
                      seasons=[{"n": 1, "eps": 10, "size_bytes": 1000}], added_at=0,
                      status="ended", source_id="plex:1978", jf_source_id="jellyfin:jf1978",
                      imdb_id="tt0076984"),
    ]
    bsg_cfg = {
        "USE_PLEX": True, "USE_JELLYFIN": True,
        "TAUTULLI_URL": "http://t:8181", "TAUTULLI_API_KEY": "k",
        "PLEX_URL": "http://p:32400", "PLEX_TOKEN": "t",
        "JELLYFIN_URL": "http://j:8096", "JELLYFIN_API_KEY": "k",
        "PROTECTED_COLLECTIONS": ["Keep"], "JELLYFIN_PROTECTED_COLLECTIONS": ["Keep"],
        "OUTPUT_DIR": str(OUT),
    }
    A._annotate_tv_watch(bsg_rows, bsg_cfg)
    bsg2004, bsg1978 = bsg_rows
    check("B32: BSG 2004 receives its plays, favorite, and protection",
          bsg2004["plays"] == 2 and bsg2004.get("favorite") is True and bsg2004.get("protected") is True,
          bsg2004)
    check("B32: BSG 1978 is NOT contaminated with BSG 2004 watch history or protection",
          bsg1978["plays"] == 0 and not bsg1978.get("favorite") and not bsg1978.get("protected"),
          bsg1978)
finally:
    A._tautulli_api_request = orig_taut
    A._jellyfin_get = orig_jf_get
    A._plex_get = orig_plex_get

# ── B33: _fresh_retention_score bumps users to >=1 on fresh watch; Played=True counts ──
NOW = 1_700_000_000
unwatched_snap = {"path": "/m.mkv", "source_id": "1", "plays": 0, "users": 0,
                  "last_played": 0, "added_at": NOW - 86400 * 1000, "rating": 5.0, "votes": 1000}
E.SCORE_BALANCE = 0
E.HISTORY_WEIGHT, E.QUALITY_WEIGHT = E.score_balance_weights(0)
s_fresh, _, _, _, _ = E._fresh_retention_score(
    unwatched_snap, {"1": {"play_count": 1, "last_played": NOW, "favorite": False}}, NOW)
s_with_1_user, _ = E.compute_retention_score({
    "total_play_count": 1, "last_played_at": NOW, "added_at": unwatched_snap["added_at"],
    "distinct_users_watched": 1, "imdb_rating": 5.0, "imdb_num_votes": 1000,
}, now=NOW)
s_with_0_users, _ = E.compute_retention_score({
    "total_play_count": 1, "last_played_at": NOW, "added_at": unwatched_snap["added_at"],
    "distinct_users_watched": 0, "imdb_rating": 5.0, "imdb_num_votes": 1000,
}, now=NOW)
check("B33: fresh watch on 0-user movie scores with distinct_users_watched >= 1",
      abs(s_fresh - s_with_1_user) < 1e-6 and s_fresh > s_with_0_users,
      (s_fresh, s_with_1_user, s_with_0_users))

# ── B34: _reconcile_after_save preserves _reconcile_held across pure-key saves ──
orig_refresh_health = A._refresh_connection_health_cache
orig_run_reconcile = A.run_reconcile
orig_held = A._reconcile_held
try:
    reconcile_calls = []
    A.run_reconcile = lambda refetch=False, trigger="": reconcile_calls.append((refetch, trigger))
    A._refresh_connection_health_cache = lambda cfg, probe=False: {"critical_ok": False}
    A._reconcile_held = None
    c0 = {"MONITOR_DIRS": ["movies"], "PROTECT_JELLYFIN_FAVORITES": False, "GRACE_PERIOD_DAYS": 30}
    c1 = {**c0, "PROTECT_JELLYFIN_FAVORITES": True}
    c2 = {**c1, "GRACE_PERIOD_DAYS": 15}
    r1 = A._reconcile_after_save(c0, c1, source="save1")
    r2 = A._reconcile_after_save(c1, c2, source="save2")
    check("B34: pure-key save while server is down keeps protection refetch held",
          r1 == "held_connection" and r2 == "held_connection"
          and A._reconcile_held == (True, "save2") and not reconcile_calls,
          (r1, r2, A._reconcile_held, reconcile_calls))
    # Once server recovers, a pure-key save runs reconcile WITH refetch=True
    A._refresh_connection_health_cache = lambda cfg, probe=False: {"critical_ok": True}
    c3 = {**c2, "GRACE_PERIOD_DAYS": 10}
    r3 = A._reconcile_after_save(c2, c3, source="save3")
    check("B34: after server recovers, subsequent pure-key save runs reconcile with refetch=True",
          r3 == "started" and A._reconcile_held is None and reconcile_calls == [(True, "save3")],
          (r3, A._reconcile_held, reconcile_calls))
finally:
    A._refresh_connection_health_cache = orig_refresh_health
    A.run_reconcile = orig_run_reconcile
    A._reconcile_held = orig_held

print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
