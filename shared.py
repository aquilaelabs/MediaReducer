"""Pass mechanics shared by the two executors.

The movie pass (engine.py, a subprocess) and the TV season pass (app.py,
in-process) are ONE cleanup with two deletion units. Everything that must
mean the same thing on both sides lives here, imported by both, so the two
passes cannot drift:

  • the pool deficit arithmetic (how far over Headroom / the Library Size
    Cap the disk is — what a day's deletions must cover);
  • the delay clock (the calendar date a mark becomes deletable);
  • the deleted.log line format (one history, both writers);
  • the shared eligibility rungs (IMDb rules, the grace period, the
    unplayed skip) — each ladder keeps its own rung ORDER and its own
    per-type rungs, but the decision inside a shared rung exists once.

Scoring shares the same way through scoring_constants (both curves are
assembled from one set of term helpers there). What legitimately differs
stays out: the deletion unit, the inventory source, the queue storage, and
Redline (movie-only by design).
"""
import datetime as _dt
import math as _math
import os as _os
import posixpath as _posixpath
import re as _re
import time as _time
import urllib.parse as _urlparse
from pathlib import Path as _Path


# ── Numeric config domains ───────────────────────────────────────────────────
# ONE table of what each numeric setting may be. The two sides act on it
# differently — the app REFUSES a bad value (a save is rejected, a hand-edited
# file is flagged and locks the run buttons), the engine COERCES to something
# usable and records an error that aborts the run — but the bounds themselves
# must not differ, or the gate disagrees with what actually deletes.
#
# nullable means the setting has an OFF state written as null/blank — not that
# a missing key is acceptable (an absent key falls back to its default before
# it ever reaches here).
_NUM = {
    "HEADROOM_GB":              (0,      None, False, False, "must be a number of GB, zero or greater"),
    "REDLINE_GB":               (0,      None, False, True,  "must be a number of GB above zero, or null"),
    "MAX_HEADROOM_PCT":         (0,      100,  False, False, "must be a percentage above 0 and at most 100"),
    "MAX_LIBRARY_GB":           (0,      None, False, True,  "must be a number of GB above zero, or null"),
    "GRACE_PERIOD_DAYS":        (0,      None, True,  False, "must be a whole number of days, zero or greater"),
    # Floor of 1: a marked movie is never deleted the same day, so 0 has no
    # meaning here and the GUI never writes it.
    "DELETE_DELAY_DAYS":        (1,      365,  True,  False, "must be a whole number of days from 1 to 365"),
    "LOG_RETENTION_DAYS":       (0,      None, True,  False, "must be a whole number of days, zero or greater"),
    "IMDB_RATINGS_MAX_AGE_DAYS": (1,     None, False, False, "must be a number of days, one or greater"),
    "SCORE_BALANCE":            (0,      100,  False, False, "must be a number from 0 to 100"),
    "MAX_IMDB_RATING":          (0,      10,   False, True,  "must be a number from 0 to 10, or null"),
    "NEAR_TIE_PTS":             (0.5,    25,   False, True,  "must be a number from 0.5 to 25 points, or null"),
    "QUALITY_BIAS":             (0,      100,  True,  False, "must be a whole number from 0 to 100"),
    "TV_SERIES_WATCH_BUMP":     (0,      25,   False, False, "must be a number of points from 0 to 25"),
    "TV_WATCH_WEIGHT":          (100,    200,  False, False, "must be a percentage from 100 to 200"),
    # 0 is the off switch: no season is ever too big. The GUI writes it, so
    # unlike DELETE_DELAY_DAYS's 0 this is a real value, not a lockout.
    "TV_MAX_SEASON_EPISODES":   (0,      999,  True,  False, "must be a whole number of episodes from 0 to 999 (0 turns it off)"),
    "MAX_STALENESS_MONTHS":     (1,      120,  False, False, "must be a number of months from 1 to 120"),
}
# Keys whose minimum is a floor the value must stay ABOVE rather than reach.
_EXCLUSIVE_MIN = {"REDLINE_GB", "MAX_HEADROOM_PCT", "MAX_LIBRARY_GB"}

NUMERIC_KEYS = tuple(_NUM)


def numeric_rule(key):
    """(min, max, integer, nullable, text) for a numeric setting, or None when
    the key is not one."""
    return _NUM.get(key)


def is_blank(value) -> bool:
    """The spellings of "not set" a config file or a form field can carry."""
    return value is None or (isinstance(value, str)
                             and value.strip().lower() in ("", "none", "null"))


def coerce_number(key, raw):
    """(value, error) for one numeric setting, against the one rule table.

    value is the number to use — int when it is whole, None for a nullable
    setting that is switched off — and is None whenever there is an error, so a
    caller that ignores the error cannot accidentally use a rejected value.
    error is the human sentence, or "" when the value is fine.

    Bools are refused rather than read as 0/1: JSON true in a threshold is a
    mistake, and silently arming a 1 GB floor from it is the wrong direction.
    """
    rule = _NUM.get(key)
    if rule is None:
        return None, ""
    low, high, integer, nullable, text = rule
    if is_blank(raw):
        return (None, "") if nullable else (None, text)
    if isinstance(raw, bool):
        return None, text
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None, text
    # inf/nan slip past every comparison below (nan fails them all, and a
    # bound-less field never catches inf), so they go first.
    if value != value or value in (float("inf"), float("-inf")):
        return None, text
    if key in _EXCLUSIVE_MIN:
        if value <= low:
            return None, text
    elif value < low:
        return None, text
    if high is not None and value > high:
        return None, text
    if integer and not float(value).is_integer():
        return None, text
    return (int(value) if float(value).is_integer() else value), ""


# ── The pool deficit ─────────────────────────────────────────────────────────

def pool_deficit_gb(used_gb, used_limit_gb, library_gb, cap_gb) -> float:
    """GB a day's deletions must free: the LARGER of the headroom overage
    (used space past its limit) and the Library Size Cap overage (the cap
    measures every monitored directory, movies and TV together). A None
    limit/cap contributes nothing; Redline is an emergency, never sized
    here."""
    def _num(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None

    used = _num(used_gb)
    limit = _num(used_limit_gb)
    headroom_deficit = max(0.0, used - limit) if (used is not None and limit is not None) else 0.0
    lib = _num(library_gb)
    cap = _num(cap_gb)
    cap_deficit = max(0.0, lib - cap) if (lib is not None and lib > 0 and cap is not None) else 0.0
    return max(headroom_deficit, cap_deficit)


# ── The Library Size Cap's safety floor ──────────────────────────────────────

def marked_awaiting_bytes(entries) -> int:
    """Bytes the movie queue has already CLOCKED for deletion: entries with
    marked_at set, decided deletions with a date that only wait out the delay
    — not the merely-eligible rest (marked_at None) no run has committed to.
    A hand-edited size that is not a number reads as 0."""
    total = 0
    for e in (entries.values() if isinstance(entries, dict) else ()):
        if isinstance(e, dict) and e.get("marked_at") is not None:
            try:
                total += max(0, int(float(e.get("size_bytes") or 0)))
            except (TypeError, ValueError, OverflowError):
                pass
    return total


def cap_floor(library_gb, queued_gb, max_pct):
    """The lowest Library Size Cap one cleanup pass may trim the library to,
    EXACT (unrounded), and the queued GB it netted out: (floor, netted). The
    floor is None when there is no library measurement or no usable
    percentage. The app judges a cap against it when it is saved and armed;
    the engine re-checks it against the day's library before a Live run. One
    function, so the two cannot disagree: the engine once checked the raw
    library while the app netted the queue, and a library that grew while
    marks waited stayed armed with every daily run refusing to delete.

    Measured against the library NET OF WHAT IS ALREADY MARKED, because those
    bytes are spoken for: they are on the way out, held only by the deletion
    delay. Against the raw size the guard fires on its own tail — a legal cap
    with marks waiting out the delay, a library that keeps growing meanwhile,
    and the floor climbs over a cap nobody touched. Netting them out cannot
    excuse a cap that is simply set too low: subtracting the queue lowers the
    floor by (100 − pct)% of the queue, so a gap the queue does not cover still
    trips. With a delay, a run deletes only marks that have waited it out, so
    nothing it deletes goes unannounced.

    CLAMPED to one pass's worth (pct% of the library). A queue bigger than that
    is not evidence the cap is fine — it is the symptom of a cap far below the
    floor that a Simulate already marked the whole library against. Netting it
    in full would let those bytes lower the bar and then jump over it: with a
    23,489 GB library and 8,800 GB marked, the unclamped floor lands at 12,486
    and admits a 12,500 GB cap whose first pass deletes 37% of the library —
    the exact thing this rule exists to stop."""
    try:
        lib, pct = float(library_gb), float(max_pct)
    except (TypeError, ValueError):
        return None, 0.0
    if not (lib > 0 and 0 < pct <= 100):
        return None, 0.0
    try:
        queued = max(0.0, float(queued_gb or 0.0))
    except (TypeError, ValueError):
        queued = 0.0
    netted = min(queued, lib * pct / 100)
    return max(0.0, lib - netted) * (100 - pct) / 100, netted


# ── Run reporting ────────────────────────────────────────────────────────────

def overshoot_note(committed_bytes, target_bytes, verb="freed") -> str:
    """A sentence naming the excess when a run committed materially more than
    it needed, else "".

    `verb` names what the run did with those bytes — "freed" for deletions,
    "marked" for a delay-clocked covering set, or a combined phrase for both.
    The caller states what happened; this sizes it.

    Deletion units are atomic — a movie file, a whole season — so a run stops
    at the FIRST item that covers what is left, and that item can be far
    bigger than the remainder. The selection step keeps the waste as small as
    the near-tied candidates allow, but when nothing near-tied is small enough
    the excess is real and irreversible.

    Deliberately quiet about small change: at least 1 GB over AND at least
    half the target again, so an ordinary run that lands a little past its
    goal says nothing.
    """
    try:
        committed, target = float(committed_bytes), float(target_bytes)
    except (TypeError, ValueError):
        return ""
    excess = committed - target
    if target <= 0 or excess < 1_000_000_000 or committed < target * 1.5:
        return ""
    return (f"{verb} {committed / 1e9:.1f} GB to satisfy a {target / 1e9:.1f} GB target "
            f"— {excess / 1e9:.1f} GB more than needed. Deletion units are whole "
            "files and whole seasons, so a run stops at the first item that "
            "covers the rest.")


def same_run(stamp_a, stamp_b) -> bool:
    """Whether two run_started_at stamps name the SAME run.

    The one pairing rule for everything stamped with a run identity — the
    engine's summary matching its season-side report, the app's notify
    preview matching the persisted last_pass. Tolerance, not equality: the
    stamp round-trips through env repr() and JSON on its way between the two
    processes, and a microsecond of representation drift must not silently
    unpair a run from its own report."""
    try:
        return (stamp_a is not None and stamp_b is not None
                and abs(float(stamp_a) - float(stamp_b)) < 0.001)
    except (TypeError, ValueError):
        return False


def split_media_counts(rows):
    """(movies, tv) row counts for a snapshot's mixed-media row list. A row
    with no media_type is a movie — older snapshot rows carry none, and both
    report builders must read them the same way."""
    rows = rows or []
    movies = sum(1 for m in rows
                 if isinstance(m, dict) and (m.get("media_type") or "movie") == "movie")
    return movies, len(rows) - movies


def composed_overshoot_note(freed_bytes, marked_bytes, target_bytes) -> str:
    """overshoot_note worded by what the run actually did: freed, marked, or
    both. Each executor passes its own freed/marked split. Vanished bytes
    belong in NEITHER argument: they covered the target, but this run neither
    freed nor marked them."""
    try:
        freed = max(0.0, float(freed_bytes or 0))
        marked = max(0.0, float(marked_bytes or 0))
    except (TypeError, ValueError):
        return ""
    if freed and marked:
        return overshoot_note(freed + marked, target_bytes,
                              verb="freed and marked a combined")
    if marked:
        return overshoot_note(marked, target_bytes, verb="marked")
    return overshoot_note(freed, target_bytes)


# ── The delay clock ──────────────────────────────────────────────────────────

def delete_on_date(marked_at, delay_days):
    """The calendar date a mark becomes deletable: the LOCAL date it was
    marked plus the delay it was marked under. Whole calendar days — a mark
    made at 23:59 with a 1-day delay is deletable at the next day's run, same
    as one made at 00:01. None for an unusable epoch."""
    try:
        days = max(1, int(delay_days))
        t = _time.localtime(float(marked_at))
        return _dt.date(t.tm_year, t.tm_mon, t.tm_mday) + _dt.timedelta(days=days)
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def delete_on_str(marked_at, delay_days) -> str:
    """delete_on_date as the ISO string both sides compare against today
    ("" for an unusable epoch)."""
    d = delete_on_date(marked_at, delay_days)
    return str(d) if d else ""


# ── The deletion history ─────────────────────────────────────────────────────

def _clean_log_field(val) -> str:
    """Strip CR/LF and '|' so a single deleted.log entry stays one parseable line."""
    return str(val or "").replace("\r", " ").replace("\n", " ").replace("|", "-")


def deleted_log_line(title, path, size_bytes, *, score=None, plays=None,
                     last_played_text=None, media=None, season=None) -> str:
    """One deleted.log line — the format both writers append and one parser
    reads. Carries the WHY (score/plays/last watch) and, for TV, the type
    fields the history view renders. Rationale fields are best-effort: the
    deletion record itself must land even when a value is junk."""
    try:
        size_part = (f" | size_bytes={int(size_bytes)}"
                     if size_bytes is not None and int(size_bytes) >= 0 else "")
    except (TypeError, ValueError):
        size_part = ""
    parts = []
    if score is not None:
        try:
            sv = float(score)
            if _math.isfinite(sv):
                parts.append(f"score={round(sv, 1)}")
        except (TypeError, ValueError):
            pass
    if plays is not None:
        try:
            parts.append(f"plays={int(plays)}")
        except (TypeError, ValueError):
            pass
    if last_played_text is not None:
        parts.append(f"last_played={_clean_log_field(last_played_text)}")
    if media:
        parts.append(f"media={_clean_log_field(media)}")
        if season is not None:
            try:
                parts.append(f"season={int(season)}")
            except (TypeError, ValueError):
                pass
    why = (" | " + " | ".join(parts)) if parts else ""
    return (f"{_time.strftime('%Y-%m-%d %H:%M:%S')} | {_clean_log_field(title)} | "
            f"{_clean_log_field(path)}{size_part}{why}\n")


# ── The wrong-library tripwire ───────────────────────────────────────────────

def wrong_library_problem(checked, bad) -> bool:
    """True when enough sampled movie files disagree with the disk to look
    like the WRONG library — a stale backup or copy mounted at /library, or a
    server database describing different files. Applied to BOTH failure
    shapes: files whose bytes differ from the server's count, and files that
    match nothing at all. A few of either are normal library churn (a quality
    upgrade the server hasn't rescanned; a stale entry whose file was renamed
    or removed) — those warn, never block, because an unresolvable or
    misdescribed entry simply scans as missing and is never deleted.

    The rule the engine pre-check (fails the run) and the configuration check
    (fails the health check) both apply: at least 3 disagreeing files AND more
    than half of the samples."""
    try:
        checked, bad = int(checked), int(bad)
    except (TypeError, ValueError):
        return False
    return bad >= 3 and checked > 0 and bad * 2 > checked


# ── The shared eligibility rungs ─────────────────────────────────────────────
# Each pass keeps its own ladder ORDER and its own per-type rungs (the
# movie switch, TV's scope/latest-season/season-eligibility rules); the
# decision INSIDE a rung both ladders have exists once here.

def imdb_rung(rating, votes, *, in_use, require_votes, cutoff):
    """'no_imdb_data' (IMDb is in use but there isn't enough data to judge),
    'high_rated' (above the cutoff), or None. Movies require a vote count
    too (their ratings come row-by-row and a rating without votes is
    suspect); series ratings come from the dataset, which always carries
    votes, so absence of the rating alone is the gap."""
    r_val = None
    if rating is not None and not isinstance(rating, bool):
        try:
            cand = float(rating)
            if _math.isfinite(cand):
                r_val = cand
        except (TypeError, ValueError):
            r_val = None
    if in_use and (r_val is None or (require_votes and not votes)):
        return "no_imdb_data"
    if cutoff is not None and r_val is not None:
        try:
            c_val = float(cutoff)
            if _math.isfinite(c_val) and r_val > c_val:
                return "high_rated"
        except (TypeError, ValueError):
            pass
    return None


def grace_rung(added_at, grace_days, now) -> bool:
    """True = added within the grace period, held back."""
    try:
        added = float(added_at or 0)
        days = float(grace_days or 0)
    except (TypeError, ValueError):
        return False
    return bool(days and added > 0 and (now - added) < days * 86400)


def unplayed_rung(played, skip_unplayed) -> bool:
    """True = never played while the skip-unplayed switch is on."""
    return bool(skip_unplayed) and not played


# ── The one-pool split ─────────────────────────────────────────────────────
# Movies and seasons are one deletion order on one score scale, with one
# deficit between them. Which executor frees what is decided here, once: the
# engine calls it with a fresh scan's movie scores, the app's season pass with
# the stored movie queue when a manual Cleanup has to split the deficit it
# faces NOW (the last scan's split was sized for the deficit THEN).

def least_wasteful_index(pool, remaining, near_tie):
    """Index of the next item to take from the worst-first pool.

    The head, unless the near-tied band at the head holds MORE than what is
    left to free — then only some of that band needs to go. Those scores are
    equivalent by definition, so the least wasteful cover wins: the SMALLEST
    item that still finishes the job, movie or season alike. When nothing in
    the band covers it alone, the largest goes first (fastest progress), the
    same rule the movie deletion loop applies at its own boundary.

    This is the only place the two media types are compared by size, and it is
    deliberately the last question asked: score decides which items reach the
    boundary at all, and this decides only which of several equally-scored
    ones is the cheapest way to finish. Without it the type with the bigger
    unit — always TV — would overshoot every small deficit by a whole season
    while a near-tied movie covered it with a fraction of the waste.
    """
    if not near_tie or remaining <= 0:
        return 0
    head = pool[0][0]
    band = []
    for i, t in enumerate(pool):
        if t[0] - head > near_tie:
            break
        band.append(i)
    # Short-circuit, not a guard: when the whole band is needed every member is
    # taken whatever order they go in, so this cannot change the outcome — it
    # skips the work and mirrors the condition the movie loop uses to decide
    # whether a tie group forms at all.
    if sum(pool[i][1] for i in band) <= remaining:
        return 0
    covers = [i for i in band if pool[i][1] >= remaining]
    if covers:
        return min(covers, key=lambda i: (pool[i][1], pool[i][0]))
    return max(band, key=lambda i: (pool[i][1], -pool[i][0]))


def split_pool(season_entries, movie_entries, deficit_bytes, near_tie):
    """(tv_share_bytes, takes) for one deficit over the merged pool.

    season_entries: (score, size_bytes, key) per eligible season; movie_entries:
    (score, size_bytes) per eligible movie. The covering prefix of the merged
    worst-first order decides who frees what: seasons inside it are the season
    side's (takes, in pick order, as [{key, size_bytes}]); the movie bytes are
    the movie side's. An exact score tie goes to the larger item (fewest units
    disturbed); at the boundary the near-tie band takes the least wasteful
    cover."""
    pool = [(float(score or 0.0), int(size or 0), "season", key)
            for score, size, key in season_entries]
    pool += [(float(score or 0.0), int(size or 0), "movie", None)
             for score, size in movie_entries]
    pool.sort(key=lambda t: (t[0], -t[1]))
    covered, tv_share, takes = 0, 0, []
    while pool and covered < deficit_bytes:
        _score, size, kind, key = pool.pop(
            least_wasteful_index(pool, deficit_bytes - covered, near_tie))
        if kind == "season":
            tv_share += size
            takes.append({"key": key, "size_bytes": size})
        covered += size
    return tv_share, takes


# ── Safe HTTP URL & bounded body reader (B43) ────────────────────────────────
_MAX_HTTP_RESPONSE_BYTES = 32 * 1024 * 1024  # 32 MiB ceiling for JSON API responses


def require_http_url(url) -> str:
    """Validate that `url` uses an explicit http:// or https:// scheme with a
    host. Prevents urllib.request.urlopen from opening file:// or other local
    schemes when a service URL is hand-edited or posted via /api/config/check."""
    raw = str(url or "").strip()
    parsed = _urlparse.urlsplit(raw)
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        raise ValueError(
            f"Unsupported URL (must be http:// or https:// with a host): {parsed.scheme or 'no scheme'}"
        )
    return raw


def read_bounded(resp, max_bytes: int = _MAX_HTTP_RESPONSE_BYTES) -> bytes:
    """Read an HTTP response body up to `max_bytes`, raising ValueError if the
    server streams beyond the limit (prevents OOM from runaway responses)."""
    data = resp.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"HTTP response exceeded {max_bytes} byte safety limit")
    return data


# ── Shared environment, API shape, and path helpers ──────────────────────────
# Used identically by app.py and engine.py so path containment, appdata
# discovery, and .env loading cannot drift between the web process and engine.


def load_dotenv(default_dir) -> None:
    """Load a .env file (next to the caller, or MEDIAREDUCER_ENV_FILE) for
    bare-metal runs; a real env var always wins."""
    env_path = _Path(_os.environ.get("MEDIAREDUCER_ENV_FILE") or (_Path(default_dir) / ".env"))
    try:
        text = env_path.read_text(encoding="utf-8")
    except OSError:
        return
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        if key and key not in _os.environ:
            _os.environ[key] = value.strip().strip('"').strip("'")


def as_list(value) -> list:
    """Normalize API fields that may be a single dict, a list, or blank."""
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return [value]
    return []


def normalize_library_path(value, root_path) -> str | None:
    """Return a normalized path strictly under `root_path`, or None if blank or
    if '..' segments escape the library root."""
    root = _posixpath.normpath(str(root_path).replace("\\", "/"))
    root_name = root.rsplit("/", 1)[-1] or "library"
    raw = str(value or "").strip().replace("\\", "/")
    if not raw:
        return None
    if raw in ("/", root, root_name):
        return root
    if raw.startswith(root + "/"):
        candidate = _posixpath.normpath(raw)
    elif raw.startswith(root_name + "/"):
        candidate = _posixpath.normpath(f"{root}/{raw[len(root_name) + 1:]}")
    elif raw.startswith("/"):
        # Unknown absolute path outside the library root: normalize first so
        # trailing '..' segments cannot smuggle a traversal, then keep only
        # the leaf folder name under root.
        norm_foreign = _posixpath.normpath(raw)
        if norm_foreign in ("/", ".", ".."):
            return None
        leaf = norm_foreign.rsplit("/", 1)[-1]
        if not leaf or leaf in (".", ".."):
            return None
        candidate = _posixpath.normpath(f"{root}/{leaf}")
    else:
        candidate = _posixpath.normpath(f"{root}/{raw.lstrip('/')}")
    if candidate == root:
        return root
    if not candidate.startswith(root + "/"):
        return None
    return candidate


def norm_service_path(value) -> str:
    """Normalize a media-server or *arr path for cross-container prefix checks."""
    raw = str(value or "").strip().replace("\\", "/")
    if not raw:
        return ""
    raw = _re.sub(r"/+", "/", raw)
    return raw.rstrip("/").lower() if len(raw) > 1 else raw.lower()


def path_under_or_same(path, root) -> bool:
    p = norm_service_path(path)
    r = norm_service_path(root)
    return bool(p and r and (p == r or p.startswith(r.rstrip("/") + "/")))


def find_appdata_file(base, *names: str) -> _Path | None:
    """Locate one of `names` inside a mounted appdata directory, or None.

    Checks the mount root and `config/` first, then performs a shallow bounded
    walk (depth < 4) so Unraid parent mounts work without scanning media trees.
    """
    base = _Path(base)
    for d in (base, base / "config"):
        for name in names:
            p = d / name
            try:
                if p.exists():
                    return p
            except OSError:
                pass
    try:
        if base.exists():
            for root, dirs, files in _os.walk(base):
                rel = _Path(root).relative_to(base)
                if len(rel.parts) >= 4:
                    dirs[:] = []
                    continue
                for name in names:
                    if name in files:
                        return _Path(root) / name
    except OSError:
        pass
    return None
