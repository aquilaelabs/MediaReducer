# Safety rules

**Do not expose the web UI to the internet.** There is no login, so anyone who
reaches it can reconfigure MediaReducer and delete your media. Keep it on your
LAN and use a VPN from outside. If you already reverse-proxy it,
`MEDIAREDUCER_TRUSTED_HOSTS` lets that domain past the DNS-rebinding guard —
that is not a login, so put authentication in front of the proxy yourself.

- No monitored paths means no scan and no deletion.
- Every deletion must resolve inside `/library` *and* inside a monitored path.
  Symlinked media is never deleted.
- Hardlinked media is never deleted either: when another file on the disk
  shares its data (Radarr and Sonarr hardlink imports from a download that is
  still seeding), deleting it would free no space. It is filtered as
  *hardlinked* on Filtering & Scoring and becomes eligible once the other copy
  is gone.
- A scan that finds under half the watched movies the last one did (a
  Tautulli or media-server history reset) stops before scoring anything. Run
  Simulate once to accept history you cleared on purpose.
- Deleting is opt-in per media type, and both types ship off.
- A required media API failing during a run aborts it, and a run won't start
  until every selected server is healthy. Radarr blocks a real Cleanup (so it
  can forget what you delete) but never a Simulate.
- Protections fail closed: a protected collection that no longer matches
  anything aborts the run rather than running unprotected. Protected
  collections and filtered titles are hard exclusions, not score penalties.
- Plex/Jellyfin identity mismatches are skipped, never deleted. So is a series
  folder name that matches under more than one monitored path.
- The container drops every Linux capability but the four `entrypoint.py` needs
  to become the PUID/PGID user, runs with `no-new-privileges`, and never mounts
  the docker socket. `config.json` is written `0600` — it holds your tokens.
- Editing connection or monitoring settings while Automatic Cleanup is on drops
  it to Monitor Only. A threshold change keeps it running and rebuilds the plan,
  unless the change leaves the library over a limit.
- Every run does a fresh safety pre-check before acting. Stop is always safe:
  deletions already made are permanent and recorded, but nothing is left
  half-done.
