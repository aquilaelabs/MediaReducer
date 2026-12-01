# Notifications

Optional outbound alerts via [Apprise](https://github.com/caronc/apprise),
entirely off until you turn **Enable notifications** on.

**When to alert** — the three below start on:

- **Run summaries** — the scheduled daily Simulate and every cleanup: the plan,
  what it removed and freed, and the storage picture. A manually started Simulate
  never notifies (you are watching the dashboard); a manual Cleanup does.
- **Marked between runs** — the 15-minute check can mark more as the disk fills.
  Once per change, never repeatedly.
- **Low space warning** — free space comes within your margin of the Redline
  floor. Sent once on entering the zone, re-armed only after space recovers.
- **Alert in Monitor Only** (off) — Monitor Only stays silent unless ticked;
  Paused always sends nothing. Nothing is lost either way: the first alert after
  you tick this reports what changed meanwhile.

Every alert says which mode produced it. Under Automatic Cleanup the dates read
as deletions; under Monitor Only the same dates read as eligibility.

**What to include** — both start off, so out-of-the-box alerts stay short:

- **Movie names** — lists the movies deleted, newly marked, or first in line.
  Long lists are trimmed; without it you still get counts and dates. Seasons
  reach the alerts as counts either way, never as names.
- **Failed runs and errors** — alerts when a run stops dead, and lists what went
  wrong on runs that finished with errors, in the same words the log uses.

**Where to send** — fill in only what you use:

| Service   | What to enter                                             |
|-----------|-----------------------------------------------------------|
| Discord   | The channel's webhook URL                                 |
| Telegram  | Bot token + chat ID                                       |
| Slack     | An incoming-webhook URL                                   |
| Pushover  | User key + application token                              |
| ntfy      | Topic (and an optional server for self-hosted)            |
| Gotify    | Server URL + application token                            |
| Custom    | Any [Apprise URL](https://github.com/caronc/apprise/wiki) — email via `mailto://`, Matrix, Home Assistant and 100+ more, one per line |

**Send test notification** fires a test to your saved destinations, so save
first — the button is greyed until a saved service exists. Each destination is
rate-limited to one message per 10 seconds as a backstop; you should never
notice. A user-initiated **Stop** is silent, and so is a **Debug Cleanup**.

Alerts are best-effort: delivered *after* a run's work is done and recorded, on a
separate thread with a timeout, so a slow notification service can never delay or
abort a cleanup.
