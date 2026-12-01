"""Quality bias: the lean inside File size optimization's tied group from the
fewest-titles pick toward the lowest-quality file.

What it promises, and what this pins:
  • at 0 the pick is exactly the fewest-titles pick it replaced, on any group;
  • quality ranks resolution first, then bitrate scaled for the codec, and a
    file of unknown quality sits mid-rank instead of going first;
  • it only reorders the tied group: a better-scored movie outside the window
    never jumps ahead of a worse one;
  • resolution, bitrate and codec survive every place a plan is rebuilt from:
    the library snapshot, the queue, and a cross-server merge (where the codec
    has to travel with the bitrate it describes);
  • the Filtering & Scoring save takes it, clamps nothing silently, and turns
    away a value out of range.

The preview's copy of the pick is held to the engine by tests/parity
(tiegroup_parity.cjs), not here."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tmpout  # noqa: E402
_OUT = _tmpout.config(_tmpout.make("mr-qbias."))
import _dbstate  # noqa: E402
import db  # noqa: E402
import engine as E  # noqa: E402

ok = True


def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name)
    ok = ok and cond


logged = []
E.log = lambda msg, *a, **k: logged.append(str(msg))
_tmpout.redirect_engine(E, Path(_OUT))
GB = 1_000_000_000


def m(title, size_gb, score, res=None, kbps=0, codec=None):
    return {"title": title, "file_size": int(size_gb * GB), "retention_score": score,
            "resolution": res, "bitrate": kbps, "video_codec": codec}


# ── quality ranking ──────────────────────────────────────────────────────────
check("unknown quality is None, not the lowest quality",
      E._quality_key({}) is None and E._quality_key({"bitrate": 0, "resolution": ""}) is None)
check("resolution decides before bitrate",
      E._quality_key({"resolution": "1080", "bitrate": 30000})
      < E._quality_key({"resolution": "2160", "bitrate": 15000}))
check("HEVC at 6 Mbps ranks above H.264 at 8 Mbps",
      E._quality_key({"resolution": "1080", "bitrate": 8000, "video_codec": "h264"})
      < E._quality_key({"resolution": "1080", "bitrate": 6000, "video_codec": "hevc"}))
check("an unknown codec counts as H.264",
      E._quality_key({"resolution": "1080", "bitrate": 8000, "video_codec": "weird"})
      == E._quality_key({"resolution": "1080", "bitrate": 8000, "video_codec": "h264"}))
check("4k and 720p spellings read as heights",
      E._quality_key({"resolution": "4k", "bitrate": 1})[0] == 2160
      and E._quality_key({"resolution": "720p", "bitrate": 1})[0] == 720)


# ── at 0, exactly the old pick ───────────────────────────────────────────────
def legacy_pick(group, remaining):
    """The fewest-titles pick as it stood before the Quality bias."""
    best_i, best_key = None, None
    for i, c in enumerate(group):
        if c["file_size"] >= remaining:
            key = (c["file_size"], c["retention_score"])
            if best_key is None or key < best_key:
                best_key, best_i = key, i
    if best_i is not None:
        return best_i
    best_i, best_key = 0, None
    for i, c in enumerate(group):
        key = (-c["file_size"], c["retention_score"])
        if best_key is None or key < best_key:
            best_key, best_i = key, i
    return best_i


rng = random.Random(7)
same = True
for _ in range(2000):
    n = rng.randint(1, 6)
    group = [m(f"t{i}", rng.choice([1, 3, 3, 5, 8, 20, 40]), rng.choice([10.0, 10.5, 11.0]),
               rng.choice([None, "720", "1080", "2160"]), rng.choice([0, 2000, 8000]),
               rng.choice([None, "h264", "hevc"])) for i in range(n)]
    remaining = rng.choice([1, 4, 10, 30, 200]) * GB
    want = group[legacy_pick(group, remaining)]["title"]
    got = E._pop_from_tie_group([dict(c) for c in group], remaining, quiet=True, bias=0)["title"]
    same = same and got == want
check("bias 0 picks exactly what the fewest-titles rule picked, on 2000 random groups", same)


# ── the run: a deletion loop with the window on ──────────────────────────────
def run_loop(pending, target_gb, bias):
    E.QUALITY_BIAS = bias
    pend = sorted((dict(c) for c in pending), key=lambda c: c["retention_score"])
    tie, out, freed = [], [], 0
    while (pend or tie) and freed < target_gb * GB:
        c = E._pop_next_deletion(pend, tie, target_gb * GB - freed, quiet=True)
        out.append(c["title"])
        freed += c["file_size"]
    return out


E.NEAR_TIE_PTS = 2.0
LIB = [
    m("Big 4K remux", 40, 10.0, "2160", 60000, "hevc"),
    m("Old DVD rip", 3, 10.5, "480", 1500, "mpeg4"),
    m("720p web", 4, 11.0, "720", 3000, "h264"),
    m("1080p bluray", 9, 11.5, "1080", 12000, "h264"),
    m("Well liked", 2, 30.0, "480", 900, "mpeg2video"),
]
check("bias 0: one big file covers the 10 GB",
      run_loop(LIB, 10, 0) == ["Big 4K remux"])
check("bias 100: the low-quality titles go first, even though it takes more of them",
      run_loop(LIB, 10, 100) == ["Old DVD rip", "720p web", "1080p bluray"])
check("...and never a better-scored movie outside the tied window, however poor its quality",
      "Well liked" not in run_loop(LIB, 10, 100))
E.NEAR_TIE_PTS = None
check("with File size optimization off the bias has nothing to act on: strict score order",
      run_loop(LIB, 10, 100) == ["Big 4K remux"])
E.NEAR_TIE_PTS = 2.0

logged.clear()
E.QUALITY_BIAS = 100
E._pop_from_tie_group([dict(c) for c in LIB[:4]], 10 * GB)
check("a pick the bias changed says so in the run log, naming both files and why",
      any(line.startswith("Quality bias: Old DVD rip") and "Big 4K remux" in line
          and "480p MPEG4" in line for line in logged))
E.QUALITY_BIAS = 0


# ── the facts survive every rebuild ──────────────────────────────────────────
snap = E._snapshot_entry("Film", 2001, 7.0, 1000, 1, 1, 0, 0, 5 * GB, path="/library/Film.mkv",
                        resolution="1080", bitrate=8000, video_codec="hevc")
_dbstate.reset(E.DB_FILE)
with db.transaction(E.DB_FILE) as conn:
    db.replace_movies(conn, [snap])
    db.set_meta(conn, "snapshot_built_at", 1)
    db.set_meta(conn, "pending_schema", 1)
    db.replace_queue(conn, {"/library/Film.mkv": {"title": "Film", "score": 10.0,
                                                  "size_bytes": 5 * GB, "resolution": "1080",
                                                  "bitrate": 8000, "video_codec": "hevc"}})
store = _dbstate.read(E.DB_FILE)
snap_row = store["library_snapshot"]["movies"][0]
check("the library snapshot keeps resolution, bitrate and codec",
      (snap_row["resolution"], snap_row["bitrate"], snap_row["video_codec"]) == ("1080", 8000, "hevc"))
cand = E._candidate_from_snapshot_row(snap_row)
check("a plan rebuilt from the snapshot ranks quality as the scan did",
      E._quality_key(cand) == E._quality_key({"resolution": "1080", "bitrate": 8000,
                                              "video_codec": "hevc"}))
entry = store["pending"]["entries"]["/library/Film.mkv"]
check("the queue keeps them too, for a delete straight from the marked queue",
      E._entry_quality(entry) == {"resolution": "1080", "bitrate": 8000, "video_codec": "hevc"})

def row(**over):
    # Fresh each time: the merge folds into the first row in place.
    return {"path": Path("/library/Same.mkv"), "title": "Same", "source": "plex",
            "play_count": 0, "last_played": 0, "added_at": 0, "distinct_users": 0,
            "resolution": "1080", "bitrate": 6000, "video_codec": "hevc",
            "file_size": GB, **over}


merged, _n = E._merge_candidates_by_path(
    [row(), row(source="jellyfin", bitrate=9000, video_codec="h264")])
check("a cross-server merge carries the codec with the bitrate it takes",
      (merged[0]["bitrate"], merged[0]["video_codec"]) == (9000, "h264"))
merged, _n = E._merge_candidates_by_path(
    [row(video_codec=None), row(source="jellyfin", bitrate=1000, video_codec="hevc")])
check("...and fills in a codec the kept row was missing",
      (merged[0]["bitrate"], merged[0]["video_codec"]) == (6000, "hevc"))


# ── the setting ──────────────────────────────────────────────────────────────
E.CONFIG_ERRORS = []
check("the engine reads a whole number from 0 to 100",
      E._num("QUALITY_BIAS", "60") == 60 and not E.CONFIG_ERRORS)
check("...and turns away 101 with a config error",
      E._num("QUALITY_BIAS", "101", default=0) == 0 and E.CONFIG_ERRORS)
E.CONFIG_ERRORS = []

import app  # noqa: E402

cfg = {}
app._normalize_retention_scoring(cfg)
check("an install without the key reads as 0, the fewest-titles behaviour it had",
      cfg["QUALITY_BIAS"] == 0)
check("the Filtering & Scoring page is handed it",
      "QUALITY_BIAS" in app._score_page_config({"QUALITY_BIAS": 40})
      and app._score_page_config({"QUALITY_BIAS": 40})["QUALITY_BIAS"] == 40)
check("a change rebuilds the deletion plan from the snapshot",
      "QUALITY_BIAS" in app._RECONCILE_PURE_KEYS and "QUALITY_BIAS" in app._PLAN_CONFIG_KEYS)
check("engine and app stamp the plan with the same keys",
      tuple(E._PLAN_CONFIG_KEYS) == tuple(app._PLAN_CONFIG_KEYS))

print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
