# Filtering & Scoring

Every rule deciding *what* can be deleted and *in what order*, previewed live
against your full library. Four collapsible categories; a category holding a
field that needs attention shows a red **!** on its header.

![The Filtering & Scoring tab: cleanup scope, the single-movie score explorer, and the full library scored in deletion order](screenshots/filtering-scoring.png)

## Cleanup Scope

Two per-type switches, **Movies** and **TV shows**, both off by default.
Deleting files is opt-in: a fresh install scans, scores and shows you
everything, and deletes nothing until you say which types it may touch. A type
switched off is still scanned and scored — it just never becomes eligible. TV
is also the master switch for [TV cleanup](running.md#tv-cleanup).

With both off there is nothing to delete, so Automatic Cleanup cannot be
selected, though Simulate still previews what cleanup would do. Turning both off
while Automatic Cleanup is armed drops the scheduler to Monitor Only and says
why on the Dashboard.

## Scoring & Ordering

One scale for the whole pool: every eligible movie and season scores 0–100,
higher means keep, lowest deletes first. The score blends:

- **Watch history** — how often played, how recently, by how many people. A
  never-watched title still gets credit for being recently added, and **Max
  staleness** sets how long until it counts as fully stale.
- **IMDb rating** — weighted by how many votes back it. A season reads its
  show's rating.

The dial starts even. Little play history: lean on IMDb. Plenty: lean on watch
history. **File size optimization** (on by default) breaks near-ties by deleting
bigger files first, so you lose the fewest titles, and picks the lower-quality
copy of a duplicated movie. **Quality bias** (off by default) leans that choice
toward the lowest-quality files instead — resolution first, then bitrate allowing
for the codec — even when that costs more titles. It only reorders titles whose
scores already tie.

## Eligibility Filters

Applied before scoring — movies per title, TV per season, judged on the show's
facts where noted:

- **Minimum age (grace period)** — added within this many days is skipped; a new
  show holds back all its seasons.
- **Don't delete unplayed titles** — optional. Skips movies with no play history
  and a show's never-watched seasons.
- **Maximum IMDb rating** — optional. Nothing rated above the cutoff is deleted,
  including any season of a show rated above it.
- **Jellyfin favorites** — optional. A favorited show holds back all its
  seasons. Jellyfin only; Plex has no favorites.
- **No IMDb data** — always on while IMDb has weight. Without a rating or votes
  there is not enough to judge on.

Protected collections also apply, and are set on the Configuration tab.

## TV Show Scoring

- **Season eligibility** — which seasons may delete: **only the oldest**
  (default), **any except the newest** (most recently *added*, which may not be
  the highest-numbered), or **all**. The latest season on disk is always held
  back unless the server says the show has ended.
- **Season episode cap** (default 50) — a season with more episodes than this is
  held back whatever it scores. Anime that never re-numbers, long-running
  dailies and flattened folders all present a whole show as one season, where
  deleting "a season" deletes the lot; ordinary seasons top out around 26, so
  the default leaves room. A season whose episode count is unknown is judged by
  the other rules. **0** turns the cap off.
- **TV show watch weight** (100–200%) — converts season plays to movie-watch
  equivalents: plays ÷ episodes × this weight. At 100%, playing a full season
  once counts like one movie watch; at 200%, two.
- **All-season watch boost** (0–25 points) — every watched episode lifts *every*
  season of that show, growing as more is watched. This is what lifts a watched
  show's untouched seasons above the seasons of shows nobody watches. 0 turns it
  off.

## Library table

Your entire library as of the last run, scored with the settings on screen —
empty until your first Simulate. Each row shows its breakdown, and a filtered
row says which rule filtered it. The **#** column is the real deletion order;
type an **Over headroom calculator** target and it reorders live across the
whole library. Sliders below let you dial up a hypothetical movie and watch its
score react.
