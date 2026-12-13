"""Container entrypoint: optional PUID/PGID privilege drop, then run the app.

Without PUID/PGID the container runs as root (Docker's default). Setting them
runs MediaReducer as that user instead, so deletions in /library happen
with exactly that user's permissions, so it must be allowed to write your
media files (on Unraid, PUID=99 PGID=100 = nobody:users). /config is chowned
to the mapped user so state and logs stay writable. Pure Python on purpose:
no gosu/su-exec dependency.
"""
import os
import sys


def _chown_tree(path: str, uid: int, gid: int) -> None:
    """Recursively chown `path` without following symlinks (B85: uses os.fwalk +
    dir_fd + follow_symlinks=False and os.lchown on the root, logging OSErrors)."""
    warned = 0
    try:
        os.lchown(path, uid, gid)
    except OSError as e:
        print(f"WARNING: could not chown {path}: {e}", file=sys.stderr, flush=True)
    if os.path.islink(path):
        return
    try:
        for root, dirs, files, dirfd in os.fwalk(path, follow_symlinks=False):
            for name in dirs + files:
                try:
                    os.chown(name, uid, gid, dir_fd=dirfd, follow_symlinks=False)
                except OSError as e:
                    warned += 1
                    if warned <= 5:
                        print(f"WARNING: could not chown {os.path.join(root, name)}: {e}",
                              file=sys.stderr, flush=True)
    except OSError as e:
        print(f"WARNING: could not walk {path} for chown: {e}", file=sys.stderr, flush=True)
    if warned > 5:
        print(f"WARNING: {warned - 5} additional chown error(s) suppressed.",
              file=sys.stderr, flush=True)


def _parse_id_pair(puid: str, pgid: str) -> tuple[int, int]:
    """Validate PUID/PGID pair (B46: both must be set together and be valid
    non-negative integers so partial PUID/PGID never silently runs as root)."""
    if bool(puid) != bool(pgid):
        raise ValueError(
            f"Both PUID and PGID must be set together (got PUID={puid!r} PGID={pgid!r})."
        )
    uid = int(puid)
    gid = int(pgid)
    if not (0 <= uid <= 2147483647) or not (0 <= gid <= 2147483647):
        raise ValueError(
            f"PUID and PGID must be non-negative integers in 0..2147483647 "
            f"(got PUID={uid} PGID={gid})."
        )
    return uid, gid


if __name__ == "__main__":
    puid = os.environ.get("PUID", "").strip()
    pgid = os.environ.get("PGID", "").strip()
    if os.getuid() == 0 and (puid or pgid):
        try:
            uid, gid = _parse_id_pair(puid, pgid)
        except ValueError as e:
            print(f"ERROR: {e}", file=sys.stderr, flush=True)
            sys.exit(1)
        config_dir = os.path.dirname(os.environ.get("MEDIAREDUCER_CONFIG", "/config/config.json")) or "/config"
        if os.path.isdir(config_dir):
            # Always re-walk: a run without PUID, a root docker-exec, or a backup
            # restore can leave root-owned files inside a tree whose top level
            # still matches. A stale skip would break config saves and log
            # rotation. The walk is cheap relative to app startup.
            _chown_tree(config_dir, uid, gid)
        os.setgroups([gid])
        os.setgid(gid)
        os.setuid(uid)
        os.environ["HOME"] = "/tmp"
        print(f"Running as uid={uid} gid={gid} (PUID/PGID mapping).", flush=True)

    os.execvp(sys.executable, [sys.executable, "app.py"])
