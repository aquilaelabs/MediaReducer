# Troubleshooting

**The Configuration tab is red.** A selected connection is failing. Opening the
page jumps to the failing fields; fix the values or mounts, then **Check for
Errors**.

**A Config section is locked.** While a run is active every section is locked, on
both tabs — the engine has already read its settings, so an edit would be
discarded or silently apply to the next run. It unlocks when the run finishes.
Otherwise read the banner: usually no server selected, credentials
missing/failing, `/config` unreadable, server paths not matching `/library`, no
monitored path saved, or Scheduler Mode set to Automatic Cleanup.

**A run won't stop.** **Stop** asks the engine to finish the file it is on and
exit. If a run is wedged and Stop has had a minute, **Advanced → Force stop**
kills it outright — the one control that stays available while a run locks
everything else. It costs something: the run's log is not archived, and a file
being deleted at that instant can be missing from the history. If Force stop
reports the engine didn't die, it is stuck in a system call the kernel won't
interrupt, nearly always a network share that stopped answering; check the mount.

**Protected collections don't appear.** They load only after the relevant API
connects. **Check for Errors**, then return to Media Library Paths.

**The library table is empty.** It is built by runs — run a Simulate with a
connected server and at least one monitored path.

**Library size looks stale.** Use the storage card's ↻, or clear the cache.
Stats also refresh on the 15-minute clock and before every run.

**Radarr did not remove a movie.** Radarr cleanup runs only when enabled, Radarr
is connected, and the deleted file was the copy in Radarr's detected section.
Redline emergency deletions skip Radarr cleanup.

**Nothing is eligible.** If the Dashboard says you are over space limits but
nothing is eligible, a media type is off in Cleanup Scope or a filter is
disqualifying everything — the Filtering & Scoring table names the rule for each
row.
