# First-time setup

On first launch the UI shows a welcome guide; reopen it any time with **?** in
the header. Work down the Configuration tab.

Everything the page locks, greys or explains describes your **saved** settings,
not the form in front of you — a section unlocks and a mode becomes selectable
when a save makes it true. The threshold calculators are the exception: they
follow what you type, because they decide nothing.

![The Configuration tab: Scheduler Mode expanded, with the other sections collapsed below it](screenshots/configuration.png)

## 1. Scheduler Mode

A fresh install starts **Paused** with the other modes ghosted. Monitor Only
unlocks once you connect a media server, add a monitored path, arm a space
threshold and run **Simulate**, then switches on by itself.

- **Paused** — no scheduled activity. Storage numbers still refresh and
  Dashboard runs still work.
- **Monitor Only** — never deletes on its own. A 15-minute refresh keeps the
  marked queue and library size current; a daily Simulate keeps the plan fresh.
- **Automatic Cleanup** — deletes on schedule. Locked until setup is complete,
  the health check passes, and at least one media type is allowed in
  [Cleanup Scope](filtering-and-scoring.md#cleanup-scope).

Restarts keep Paused and Monitor Only. Automatic Cleanup drops back to Monitor
Only, since a restart is usually an upgrade or a crash and the plan on disk may
no longer describe the library. Clear **Set to Monitor Only at startup** to have
it come back armed — though a missing or badly out-of-date library database
still demotes, which is the point of the demote.

## 2. Connections

Pick Plex, Jellyfin, or both if they point at the same files. **Auto Detect API
Keys** fills what it can from the mounted appdata. URL fields can stay blank —
MediaReducer assumes your server's address on its standard port. The API key is
the on/off switch for each service, so leaving an optional one blank keeps it
off.

**Check for Errors** confirms every API answers and that server paths match real
files under `/library`. When something fails the Configuration tab turns red and
jumps you to the bad fields.

## 3. Media Library Paths

Add the `/library` folders MediaReducer may manage — the deletion allow-list for
movies and TV alike:

```text
Movies
TV Shows
Kids Movies
```

An empty list means it manages nothing, and run controls stay locked. Within
those folders it handles the video formats both Plex and Jellyfin support
(`.mkv .mp4 .m4v .avi .mov .wmv .ts .m2ts .mts .webm .mpg .mpeg .m2v .flv .3gp
.3g2 .asf .divx .ogm .ogv`). Everything else — subtitles, artwork,
disc-structure rips — is never counted or deleted. Change the set with
`mediareducer config set MOVIE_EXTENSIONS=…`, then run a fresh Simulate.

With Plex or Jellyfin connected this section also offers protected collection
pickers; selected collections are always skipped.

Two optional integrations live here, **both off by default** — reaching into
another app's state is opt-in:

- **Optional Radarr cleanup** removes a deleted movie from Radarr so it is not
  re-downloaded. It never asks Radarr to delete files.
- **Optional Sonarr cleanup** unmonitors a season in Sonarr *before* the files
  go. Left off, seasons still delete, and Sonarr re-downloads any that stay
  monitored.

## 4. Space Thresholds

Unlocks after a monitored path is saved. Each threshold states the figure it
needs to reach and how far away it is, against your real storage, as you type.

- **Headroom target** — cleanup runs when free space drops below this, and frees
  back up to it.
- **Redline emergency floor** — optional. Below it, cleanup runs immediately and
  frees just enough to get back above. Must sit below the Headroom target.
  Movies only; Redline never deletes TV.
- **Library Size Cap** — optional cap on the measured size of everything under
  your monitored paths, movies and TV together. The daily cleanup trims the
  whole pool back under it.
- **Deletion delay** — whole days a mark waits before a daily cleanup deletes
  it. Redline and manual runs skip the wait. Each mark keeps the delay it was
  made under; **Reset marked delays** moves existing ones to a new value.

Anything that could delete more than you expect opens a dialog spelling out the
consequence first.

**Every threshold can be off at once**, which is how a fresh install ships:
nothing to enforce, so Monitor Only and Automatic Cleanup stay unavailable. With
only a Redline floor, Redline becomes the only thing that ever deletes and the
deletion delay is retired. With only a Library Size Cap, the daily schedule and
delay apply without a free-space target.

## 5. Notifications

Optional outbound alerts — see [Notifications](notifications.md).

## 6. Advanced

IMDb dataset settings, display/time settings, log retention, cache tools, the
headroom safety cap, **Force stop**, **Debug mode** and **Reset MediaReducer**.

Two appearance settings live here too, stored **per browser** in cookies rather
than in the config, so your phone and your desktop can differ:

- **Reduce visual effects** — no animations, transitions or background blur.
- **Disable background blur** — the frosted glass on its own. Worth turning off
  if scrolling feels slow; it starts off on Firefox for Android, where it costs
  the most.
