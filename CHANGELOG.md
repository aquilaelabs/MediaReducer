# Changelog

## 0.9.2: 2026-12-22

### Fixed

- Prevent Jellyfin-only movies with unresolvable file paths from querying Tautulli with a Jellyfin rating_key (which returned HTTP 400 and aborted scans during SCORING); also reuse Tautulli metadata fetched during path resolution and retry transient Tautulli errors. (433f4af)

## 0.9.1: 2026-12-22

### Fixed

- TV seasons now stop on a watch-history reset just like movies, and Plex protected collections match by item ID and normalized path so protected movies cannot slip into cleanup (ae71cfe)
- Redline cleanups are no longer blocked by the Library Size Cap floor, Simulate and Manual Cleanup split deficits cleanly across movies and TV seasons, and TV cleanup reconciles season marks, handles flat Plex libraries and multi-version Jellyfin episodes, updates shared pool space after skipped deletions, and responds to Force Stop (ae71cfe)
- Unreadable fresh IMDb files recover from a local .gz copy and concurrent downloads are locked; external IDs are URL-encoded and non-JSON errors no longer crash runs; Radarr health checks catch blank credentials and the daily window stamps after candidate collection; Tautulli/Jellyfin merging no longer drops or overcounts entries; and deleted files and schema resets are tracked cleanly across symlinks and restarts (ae71cfe)
- Engine crashes now write tracebacks to the run log and logs/engine-stderr.log, a file lock prevents overlapping engine runs, container shutdown waits for in-process TV cleanup, Debug Cleanup preview matches real unmounted-branch handling, failed snapshot reconciles exit non-zero, SQLite rebuilds/reads are atomic, and failed notifications back off with a retry cap (ae71cfe)
- Saving Configuration preserves scheduler safety auto-pauses, rejects stale saves from another tab, defers cache/inventory work until the save succeeds, and locks config reloads; unsaved Check for Errors probes no longer evict saved connection status or poison the wrong-library tripwire (ae71cfe)
- Reset to first-time setup uses a confirmation modal instead of firing on a double-click and clears old run reports and cached state; invalid-config resets no longer crash on QUALITY_BIAS; startup-pause and default-URL Radarr toggles save and unlock cleanly; invalid numbers and legacy delays are handled safely; and accordion headers, lockout states, and the debug dialog support proper keyboard focus (ae71cfe)
- Arriving on the Dashboard renders the last run's state, figures, progress bar, and formatted time immediately without a repaint flash; background polls no longer reset busy buttons, unlock Debug mode during Automatic Cleanup, or overwrite newer log/history views; Filtering & Scoring matches Python on Season 0 and unvoted IMDb entries; and library log jumps and cache debug downloads work cleanly (ae71cfe)
- Desktop controls align at 34px with >=44px phone tap targets, cards/sub-panels use consistent 16px/12px radii, paths use the monospace token, and literal colors and light theme-color follow tokens; the CLI preserves numeric API keys and saves auto-detected connections with --json; and Docker Compose, .dockerignore, and HEALTHCHECK work cleanly without optional mounts or proxies (ae71cfe)

### Security

- Monitored library paths now reject '..' traversal segments, archived log downloads only serve regular .log files without following symlinks, and container startup permission fixes no longer follow symlinks (ae71cfe)
- Service URLs now require http:// or https:// with bounded response reads, and notification URLs reject unsafe schemes and loopback/internal targets (ae71cfe)
- Connection checks require POST with CSRF protection, Configuration saves enforce an allowlist and size limit, Filtering & Scoring and IMDb help escape untrusted fields and URLs, debug reports scrub encoded secrets, and the CLI sanitizes report filenames (ae71cfe)

## 0.9.0: 2026-12-01

### Added

- Filtering & Scoring has a Quality bias setting: where scores tie at the space target, it can delete the lowest-quality files first (resolution, then bitrate for the codec) instead of one big file, even if more titles go. Off by default (bd3136b)

### Changed

- MediaReducer has moved to github.com/aquilaelabs/MediaReducer, and its image to ghcr.io/aquilaelabs/mediareducer. The old ghcr.io/stencil-projects path no longer serves updates: change an Unraid container's Repository field to ghcr.io/aquilaelabs/mediareducer:latest to keep receiving them (1bd6db8)

### Fixed

- Switching tabs no longer flashes: the page you leave fades as you click and the next one fades in from the same point, instead of its content blinking out to almost nothing; a reload or Back no longer fades at all (f1c405c)
- In the light theme, the theme button no longer reads Light for a moment before changing to Dark on every page you open (f1c405c)
- A movie or TV season hardlinked to another file on the disk (an import Radarr or Sonarr hardlinked from a download still seeding) is no longer deleted. Deleting it freed no space, so free space stayed low and each check deleted another title. Filtering & Scoring shows it as filtered — hardlinked (3434464)
- If Tautulli, Plex or Jellyfin loses its watch history, the next run stops instead of treating every movie as never watched. Nothing is deleted; run Simulate once if you cleared the history on purpose (ed8f893)
- When one Jellyfin user's watch history can't be read just before a delete, Jellyfin movies are now kept that time, so a movie only that user had watched is never deleted (44bd01e)
- A TV season that can't be deleted (its file list unreadable, or a file failing the path checks) is no longer left unmonitored in Sonarr (31b3949)

## 0.8.0: 2026-09-28

- Unraid installs follow the :latest image tag now. A container installed from an earlier template is still pointing at :alpha, which has stopped moving — change its Repository field to ghcr.io/stencil-projects/mediareducer:latest to keep receiving updates. (d1871a7)
- The version number now reads 0.7.0. That is not a downgrade from 1.0.0-alpha.21 — the old counter never tracked how finished the app was, and 0.7.0 says plainly that this is pre-1.0 software still settling. (d1871a7)

### Added

- The welcome guide shows which build you are running beside the version, as the commit it was built from (v0.7.0 · build 7ac4b2c), so two builds of the same version can be told apart (803721c)

### Changed

- The welcome guide's warning no longer names port 7474, which is wrong once the port is moved, and its start button now opens Configuration (aaf0b13)
- When a connection fails, Configuration now says why and where — nothing listening on that port, the API key refused, the wrong service on that port, no answer — instead of 'Check the URL and API key' for everything (aaf0b13)
- In Automatic Cleanup, TV seasons now wait out the deletion delay from the run that chose them, as films do — they used to go a day later (aaf0b13)
- When a connection fails, Configuration outlines only the field to fix — the URL for a wrong address or port, the API key when the key was refused (d23c9c0)
- A Radarr or Sonarr address that points at the other app's port now says which app is there, instead of reporting the API key as refused (d23c9c0)
- Pages load lighter: the tab icon, stylesheets and scripts are cached and fetched once per version instead of riding along with every page, and Configuration asks the server for each thing once instead of twice (d3a8bcd)
- The light and dark themes now reach every control (links, code, checkboxes, dropdowns), keyboard focus is visible on every button and field, and on phones the header, run stats and connection cards no longer overlap or break their numbers (d3a8bcd)
- Wording across the app is shorter and uses one name for each thing (Space Thresholds, Off, deleted and freed, Done), explains scoring in plain words, and capitalizes section headings alike; the Cleanup confirmation says the delay is skipped for seasons too (9e7b299)

### Fixed

- A Cleanup that frees its space by deleting TV seasons now says what it deleted, instead of 'Nothing to do' with Deleted 0 (aaf0b13)
- The Library Size Cap's 'no lower than' figure is now always a value you can actually save and run with; saving a cap below it says so (aaf0b13)
- Filtering & Scoring labels a show whose folder is claimed twice as 'ambiguous folder' instead of 'off monitored paths', which pointed at path settings that were fine (aaf0b13)
- In Monitor Only the dashboard no longer states a dated deletion as fact; it says what a run would delete, since nothing deletes on its own (aaf0b13)
- Filtering & Scoring shows each TV season's own plays, watchers, last watch and added date instead of the whole show's (aaf0b13)
- A manual Cleanup's log no longer lists every eligible film as 'spared' when it only checked the few it needed (aaf0b13)
- The dashboard's Scanned tile counts TV seasons as well as films, so it can no longer read lower than Eligible; the lifetime tile says files, which is what it counts (aaf0b13)
- Turning on 'Remove deleted movies from Radarr' now looks for Radarr's Plex library again when it was not found before, instead of only when Radarr's details change (aaf0b13)
- A manual Cleanup now deletes the lowest-scoring items of the whole pool, TV seasons included; after a threshold change it could delete higher-scoring films while lower-scoring seasons stayed (aaf0b13)
- A Simulate whose plan is TV seasons now marks them and says so, instead of 'nothing marked' and a dashboard asking for another Simulate; the next-deletion line counts seasons too (aaf0b13)
- After a settings save, the rebuilt deletion plan includes TV seasons, so the Marked list and the next-deletion line show what a Cleanup would really remove (aaf0b13)
- With both Plex and Jellyfin on, a show the two title differently (like 'The Office (US)' and 'The Office') is managed as one show again instead of being left out of cleanup (aaf0b13)
- Right after a Cleanup the dashboard shows the new library size and keeps the Cleanup's result, instead of briefly claiming the library is still over its limits and replacing the result with a Simulate's (aaf0b13)
- After a Cleanup, changing a setting no longer puts the films it just deleted back in the Marked list as the next deletion (aaf0b13)
- Before deleting a TV season, MediaReducer now finds the show in Sonarr by its folder or IMDb id, so a show Sonarr names differently is unmonitored instead of being downloaded again (d23c9c0)
- A TV season MediaReducer deleted no longer comes back into the plan while Plex or Jellyfin still list it, so the dashboard stops counting seasons that are already gone (d23c9c0)
- Automatic Cleanup no longer stays switched on while every daily run refuses to delete: when the library grows while marks wait out their delay, the run now judges the Library Size Cap the same way the app does (d23c9c0)
- Messages that contradicted what the app does are corrected: a Simulate says it marked items (it does), a failed IMDb download says the run stopped, and the safety-percentage note says it blocks the Cleanup button as well (d3a8bcd)
- A Simulate no longer warns that the Headroom target is out of reach, or overstates the space left used, when films and TV seasons together reach the target (d3a8bcd)
- The IMDb help that opens when a run stops for lack of ratings now covers a ratings file that could not be read, and says to replace that file — a new .gz in the config folder only helps when the download failed (9e7b299)
