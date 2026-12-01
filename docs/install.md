# Install

## Requirements

- Docker Compose (or Unraid's Compose Manager).
- A media library mounted into the container at `/library`.
- Plex with Tautulli, Jellyfin, or both. Plex mode requires Tautulli; a Plex
  URL + token additionally unlock protected Plex collections. Jellyfin mode
  requires a Jellyfin URL + API key.
- Internet access from the container for the IMDb ratings dataset.
- Radarr and Sonarr are optional.

## How paths are matched

MediaReducer deletes from its own `/library` mount, and your media servers see
the same files under different paths. Movies are matched by **fingerprint** —
the movie's folder name + file name, with the server's byte count
disambiguating same-named copies — so mount prefixes never need to line up:

```text
MediaReducer: /library/movies/Bob (2020)/Bob.mkv
Plex:         /data/movies/Bob (2020)/Bob.mkv        ✓ same folder + file name
Jellyfin:     /media/x/films/Bob (2020)/Bob.mkv      ✓ same folder + file name
```

What must agree is the folder and file name. A server that sees a bare file with
no movie folder (`/downloads/Bob.mkv`) can only match through a unique
(file name, size) hit; a bare name alone never matches, since that could be a
different film. TV series match at folder grain — the series folder name under a
monitored path. A series folder name found under **two** monitored paths is
ambiguous and is skipped rather than guessed at.

**The file on disk is the size authority.** A file whose bytes differ from the
server's count — usually a quality upgrade the server hasn't rescanned — still
matches, and plans, deletions and history all carry the on-disk bytes.

When **most** sampled files disagree in size, that looks like the wrong library
(a stale backup mounted at `/library`) and is treated as an error: the
configuration check fails and a run's pre-check aborts before anything is
scored. **Check for Errors**, and saving your monitored paths, both re-run the
whole check against the current disk.

## Docker Compose

```bash
git clone https://github.com/aquilaelabs/MediaReducer.git /mnt/user/appdata/mediareducer
cd /mnt/user/appdata/mediareducer
cp .env.example .env
```

```env
PLEX_LIBRARY_PATH=/mnt/user/media
TAUTULLI_APPDATA=/mnt/user/appdata/tautulli
RADARR_APPDATA=/mnt/user/appdata/radarr
SONARR_APPDATA=/mnt/user/appdata/sonarr
MEDIAREDUCER_DATA=/mnt/user/appdata/mediareducer/config
WEBUI_PORT=7474
```

`PLEX_LIBRARY_PATH` is the root folder containing your media folders: if your
movies are at `/mnt/user/media/Movies`, set it to `/mnt/user/media` and add
`Movies` as a monitored path in the UI. `WEBUI_PORT` moves only the host side;
the container keeps serving on 7474, so its health check is unaffected.

```bash
docker compose up -d --build      # then open http://your-server-ip:7474
```

### Volumes

| Container path | Required | Purpose |
| --- | --- | --- |
| `/library` | **yes** | Media files MediaReducer may scan and delete from. Must be writable. |
| `/config` | **yes** | Config, logs, cache, IMDb data, deletion history. |
| `/tautulli` | no | Lets **Auto Detect** read the Tautulli API key *and* the Plex token/URL from `config.ini`. |
| `/radarr` | no | Lets **Auto Detect** read the Radarr API key from `config.xml`. |
| `/sonarr` | no | Same, for Sonarr. |

The appdata mounts are a setup convenience only — everything after Auto Detect
goes over HTTP, so you can skip them and type the keys in yourself. There is no
Jellyfin mount because Jellyfin issues API keys from its dashboard and stores
none on disk. Every URL field defaults to its service's documented port (8181
Tautulli, 32400 Plex, 8096 Jellyfin, 7878 Radarr, 8989 Sonarr); ports are never
read from appdata, so enter the URL yourself for a non-standard one.

Whatever is at `/library` is what MediaReducer *can* delete; monitored paths are
a setting on top of that. To put a folder beyond reach, mount it read-only at
the matching spot underneath — `/mnt/user/media/Music` → `/library/Music:ro`.
Add it alongside the `/library` mount, never instead of it: free space is
measured on `/library` itself, so subfolder mounts alone would read the
container's own layer rather than the array.

### Container user & health

The container runs as root, which works on any host. Set `PUID`/`PGID` in the
compose file to run as a specific user instead — that user needs write access to
your media files and `/config`. On Unraid that is usually `PUID=99` / `PGID=100`;
elsewhere use `id -u` / `id -g`. The image has a health check, so `docker ps`
shows `healthy` rather than just `running`.

## Running outside Docker

MediaReducer is `app.py` (web UI) and `engine.py` (worker). Run `python3 app.py`
and it serves on 7474 — the same URL either way. Each path can point anywhere:

| Variable | Default | Points at |
| --- | --- | --- |
| `MEDIAREDUCER_LIBRARY` | `/library` | Your media library — the only place it can delete from. |
| `MEDIAREDUCER_CONFIG` | `/config/config.json` | Where config and state are written. |
| `MEDIAREDUCER_TAUTULLI_APPDATA` | `/tautulli` | Auto Detect only. |
| `MEDIAREDUCER_RADARR_APPDATA` | `/radarr` | Auto Detect only. |
| `MEDIAREDUCER_SONARR_APPDATA` | `/sonarr` | Auto Detect only. |
| `MEDIAREDUCER_PORT` | `7474` | Port to listen on. |

```bash
MEDIAREDUCER_LIBRARY=/mnt/tank/media \
MEDIAREDUCER_CONFIG=~/.mediareducer/config.json \
python3 app.py
```

The library path stays the deletion boundary wherever you put it.

## Persistent files

In the `/config` mount (`MEDIAREDUCER_DATA` on the host):

| File | Purpose |
| --- | --- |
| `config.json` | Saved configuration. |
| `lastrun.log` | Most recent run log. Every Simulate, Cleanup and Debug Cleanup archives a copy into `logs/`. |
| `deleted.log` | Deletion history (erasable from the Dashboard). |
| `logs/` | Archived run logs. |
| `mediareducer.db` | All cached state in one SQLite file: metadata, schedule state, storage stats, the library snapshot, and the last plan. Survives restarts. |
| `progress.json` | Run progress for the web UI, carried across restarts. |
| `last_run_report.json` | Summary of the last run, used to build notifications. |
| `title.ratings.tsv` | IMDb ratings dataset. |

**Reset MediaReducer** (Advanced) removes configuration and state but always
keeps the deletion history, the run logs and the IMDb dataset. It also clears
the appearance cookies, though only for the browser that pressed it.

You can hand-edit `config.json`, but it is checked against the same rules the UI
uses, so an invalid edit locks things down until fixed.

## Updating

```bash
cd /mnt/user/appdata/mediareducer
git pull
docker compose up -d --build
```

Settings and logs live in `/config`, so rebuilding never removes them.
