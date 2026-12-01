"""_fresh_watch_data's Jellyfin fetch must survive a marked set the size of the
whole queue. The ids ride the query string, and a Library Size Cap far below
the library puts EVERY marked movie in the re-verify set — thousands of ids in
one URL is an HTTP 414, which read every Jellyfin movie as unverifiable and
shrank a Debug Cleanup's deletable set to just the Plex-only stragglers.

Pinned here: the ids go out in batches small enough to fit a URL; every id is
still read; and a failed batch leaves every Jellyfin id unverifiable — a sum
missing one user's plays undercounts, and the delete-time check reads an
undercount as "not watched since it was marked"."""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
os.environ.setdefault("MEDIAREDUCER_CONFIG", tempfile.mktemp())
import engine as E

ok = True
def check(name, cond, extra=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"   {extra}"))
    ok = ok and cond

E.log = lambda *a, **k: None
E.USE_PLEX = False           # Jellyfin half only; the Tautulli half is per-movie already
E.USE_JELLYFIN = True
E._jellyfin_user_ids = lambda: ["u1", "u2"]

IDS = [f"jf:{n:032x}" for n in range(250)]     # GUID-sized, like real Jellyfin ids

calls = []
def fake_request(path, params):
    ids = params["Ids"].split(",")
    calls.append((path, len(ids)))
    if len(ids) > 100:
        raise RuntimeError("HTTP Error 414: URI Too Long")
    return {"Items": [{"Id": i, "UserData": {"PlayCount": 1, "IsFavorite": False,
                                             "LastPlayedDate": None}} for i in ids]}
E._jellyfin_request = fake_request

out = E._fresh_watch_data(IDS)
check("every id is read despite being far past one URL's worth",
      len(out) == 250, len(out))
check("no single request carries more than a URL-safe batch",
      calls and max(n for _, n in calls) <= 100, calls[:3])
check("plays sum across BOTH users, batched exactly like unbatched",
      all(v["play_count"] == 2 for v in out.values()),
      {k: v for k, v in list(out.items())[:2]})

# A batch that fails mid-user. The other user still answers, but a sum without
# u2 cannot say whether u2 watched anything since the movie was marked, and the
# delete-time check (_confirmed_unwatched) would read the shortfall as "no new
# watch". So no Jellyfin id comes back at all: every one is unverifiable, and
# every one is spared.
fail_for = {"u2"}
def flaky_request(path, params):
    if any(f"Users/{u}/" in path for u in fail_for) and "00000000000000000000000000000064" in params["Ids"]:
        raise RuntimeError("boom mid-user")   # second batch (ids 100+) fails
    return fake_request(path, params)
E._jellyfin_request = flaky_request

calls.clear()
out = E._fresh_watch_data(IDS)
check("one user's failed read leaves every Jellyfin id unverifiable", out == {}, len(out))

# The case that matters: a movie only u2 watched since it was marked. The
# snapshot knew 1 play (u1's); u1 still reads 1; u2's new play is unreadable.
snap = {"source_id": None, "jf_source_id": IDS[150], "plays": 1, "last_played": 0}
check("...so a movie only the unreadable user watched is never confirmed unwatched",
      E._confirmed_unwatched(snap, out) is False)
fail_for = set()
check("...and with every user read, an unwatched movie is confirmed as before",
      E._confirmed_unwatched(dict(snap, plays=2), E._fresh_watch_data(IDS)) is True)

print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
