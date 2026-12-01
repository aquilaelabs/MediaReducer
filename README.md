# MediaReducer

> [!WARNING]
> **This is early, experimental software, and its whole job is deleting files.**
> Keep backups, lean on Simulate, and don't point it at media you can't stand
> to lose. There is no recycle bin.

MediaReducer keeps a media library inside the space you give it. It reads your
library from Plex (through Tautulli), Jellyfin, or both, scores every movie and
TV season by watch history and IMDb rating, and deletes the lowest-value ones
first when your storage thresholds are crossed.

It is built for a NAS where the media is secondary: the backups and documents
come first, the library lives in the leftover space, and when that runs out
MediaReducer picks what you are least likely to miss. For fine-grained,
rule-based control, [Maintainerr](https://github.com/jorenn92/Maintainerr) is
probably a better fit.

![The dashboard after a Simulate: storage and cleanup-target cards, and the run stepper with its dry-run result](docs/screenshots/dashboard.png)

## What it does

- **One deletion order** for movies and whole TV seasons, scored 0–100 from how
  often, how recently and by how many people something was watched, plus its
  IMDb rating.
- **Three triggers:** a free-space Headroom target, a Redline emergency floor,
  and a Library Size Cap, with an optional delay before a marked title goes.
- **Simulate first:** every run can be previewed, and Automatic Cleanup can't be
  turned on until a Simulate has shown you the plan.
- **Exclusions, not score penalties:** protected collections, Jellyfin
  favorites, a grace period for new additions, an IMDb rating cutoff and
  unplayed titles can each be kept out entirely, and anything it can't identify
  for certain is always skipped.
- **Optional Radarr and Sonarr cleanup**, so what it deletes isn't downloaded
  again, and **notifications** through Apprise.

> **Do not expose the web UI to the internet.** There is no login: anyone who
> reaches it can reconfigure MediaReducer and delete your media. Keep it on
> your LAN and use a VPN from outside. Behind a reverse proxy, see
> [Safety rules](docs/safety.md).

## Quick start

```bash
git clone https://github.com/aquilaelabs/MediaReducer.git /mnt/user/appdata/mediareducer
cd /mnt/user/appdata/mediareducer
cp .env.example .env          # set PLEX_LIBRARY_PATH to the folder holding your media
docker compose up -d --build  # then open http://your-server-ip:7474
```

On Unraid, the template in [`unraid/`](unraid/) does the same. Then, in the web
UI:

1. **Configuration → Connections:** pick Plex, Jellyfin or both, and Auto Detect
   the API keys.
2. **Media Library Paths:** add the folders it may manage, such as `Movies` and
   `TV Shows`.
3. **Space Thresholds:** set a Headroom target.
4. **Filtering & Scoring → Cleanup Scope:** allow movies, TV shows or both.
5. **Dashboard → Simulate,** and check the plan before you turn on Automatic
   Cleanup.

## Documentation

- [Install](docs/install.md): requirements, volumes, how paths are matched,
  running outside Docker, updating
- [First-time setup](docs/setup.md): every section of the Configuration tab
- [Filtering & Scoring](docs/filtering-and-scoring.md): eligibility rules and the
  score
- [Running cleanups](docs/running.md): the Dashboard, run modes, TV cleanup
- [Notifications](docs/notifications.md) · [Safety rules](docs/safety.md) ·
  [Command line](docs/command-line.md) ·
  [Troubleshooting](docs/troubleshooting.md)
- For contributors: [Development](docs/development.md) ·
  [Architecture](docs/architecture.md)

## License

MIT. See [LICENSE](LICENSE).
