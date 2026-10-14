# The design language

What this project looks like, in one place. Written by BuilderBot's Design view from the notebook, so edit it there, or edit here and say so in the notebook. Every surface follows it; a change to the look is a change to this file first.

It governs MediaReducer's web UI: its three pages, the shared header, the log window and popups (static/css).

## Color

Color comes only from these tokens, named once in the stylesheet. The app starts on Dark; a theme picker, where the app has one, offers the themes by name, and every theme names the same tokens:

### Dark (dark, the default)

| token | value | for |
|---|---|---|
| `--page-bg` | `#171a1f` | the page, under three fixed hue washes (steel blue top left, clay top right, sage bottom right) |
| `--surface-0` | `#12161d` | the deepest inset surfaces |
| `--surface-1` | `#1e232be0` | glass cards and accordion sections (translucent) |
| `--surface-2` | `#272d37d1` | card headers, fields, sub-panels (translucent) |
| `--surface-3` | `#353d4ac7` | hover and raised (translucent) |
| `--popup-bg` | `#20262f` | popups, and the base the toasts are tinted from |
| `--border` | `#7c776c57` | hairlines and card edges (translucent) |
| `--border-strong` | `#a0998b7a` | field edges and emphasised hairlines (translucent) |
| `--text-primary` | `#ece8df` | the text |
| `--text-secondary` | `#c9c3b8` | secondary text |
| `--text-muted` | `#938d82` | labels and hints |
| `--accent` | `#8ea3ce` | steel blue: the primary action, the active tab, a run that takes nothing away |
| `--border-accent` | `#8ea3ce` | the edge of an accent control, and the keyboard focus ring |
| `--text-accent` | `#a8b8dc` | links, code, accent text |
| `--text-warning` | `#d2a77f` | clay: a warning, Debug Cleanup |
| `--border-warning` | `#b98968` | the edge of a warning control |
| `--text-danger` | `#e7a0a3` | an error, and the one action that deletes |
| `--border-danger` | `#b36a6f` | the edge of a destructive control |
| `--success` | `#7e9b84` | sage: finished steps and bars |
| `--text-success` | `#a3c1a9` | success text, 4.5:1 or better on the cards |
| `--term-bg` | `#151922` | the log terminal |
| `--term-text` | `#d7d1c7` | log terminal text |
| `--popup-bg-2` | `#29313b` | a popup's header and foot |
| `--bg-accent` | `#6e84b729` | accent tint: the Save fill, selected rows, the in-field focus ring (translucent) |
| `--bg-accent-strong` | `#6e84b742` | a stronger accent tint (translucent) |
| `--bg-warning` | `#b9896829` | warning tint (translucent) |
| `--bg-danger` | `#b36a6f29` | danger tint: the fill of a destructive control and the danger pill (translucent) |
| `--bg-neutral` | `#c9c3b81a` | neutral tint (translucent) |
| `--bg-sage` | `#7e9b8429` | success tint (translucent) |
| `--press-text` | `#f6f4ef` | the label on a pressed or hovered button |
| `--score-history` | `#4ec9b0` | chart: watch history (teal), Filtering & Scoring only |
| `--score-imdb` | `#e8a355` | chart: IMDb (amber), Filtering & Scoring only |
| `--surface-tint` | `#29303cb3` | tinted control surface: outline buttons, neutral and accent pills, input add-ons, focused fields |
| `--surface-tint-warning` | `#2e3039b3` | the same control surface leaning to clay, for warning controls (surface-2 mixed 18% toward bg-warning) |
| `--bubble-field-bg` | `#1e232be0` | fields and slider tracks inside a sub-panel, so they sink into it (reads surface-1) |
| `--toast-info-bg` | `#303844` | an info toast: popup-bg mixed 12% toward text-accent |
| `--toast-success-bg` | `#323a48` | a success toast: popup-bg mixed 16% toward accent (steel blue, not sage) |
| `--toast-warning-bg` | `#403d3d` | a warning toast: popup-bg mixed 18% toward text-warning |
| `--toast-danger-bg` | `#443c44` | a danger toast: popup-bg mixed 18% toward text-danger |

### Light (light)

| token | value | for |
|---|---|---|
| `--page-bg` | `#d8d4ca` | the page, under three fixed hue washes (steel blue top left, clay top right, sage bottom right) |
| `--surface-0` | `#cdc8bd` | the deepest inset surfaces |
| `--surface-1` | `#e9e6dee0` | glass cards and accordion sections (translucent) |
| `--surface-2` | `#e1ddd4d9` | card headers, fields, sub-panels (translucent) |
| `--surface-3` | `#d6d1c6d9` | hover and raised (translucent) |
| `--popup-bg` | `#e9e6df` | popups, and the base the toasts are tinted from |
| `--border` | `#948d8180` | hairlines and card edges (translucent) |
| `--border-strong` | `#7871659e` | field edges and emphasised hairlines (translucent) |
| `--text-primary` | `#242c35` | the text (deep slate) |
| `--text-secondary` | `#4c565f` | secondary text |
| `--text-muted` | `#67665e` | labels and hints |
| `--accent` | `#5f75a7` | steel blue: the primary action, the active tab, a run that takes nothing away |
| `--border-accent` | `#5f75a7` | the edge of an accent control, and the keyboard focus ring |
| `--text-accent` | `#54689a` | links, code, accent text |
| `--text-warning` | `#8f6244` | clay: a warning, Debug Cleanup |
| `--border-warning` | `#a8794f` | the edge of a warning control |
| `--text-danger` | `#a25458` | an error, and the one action that deletes |
| `--border-danger` | `#b3706c` | the edge of a destructive control |
| `--success` | `#7e9b84` | sage: finished steps and bars |
| `--text-success` | `#4d6953` | success text, 4.5:1 or better on the cards |
| `--term-bg` | `#e9e6deeb` | the log terminal (translucent) |
| `--term-text` | `#242c35` | log terminal text |
| `--popup-bg-2` | `#ded9d0` | a popup's header and foot |
| `--bg-accent` | `#5f75a729` | accent tint: the Save fill, selected rows, the in-field focus ring (translucent) |
| `--bg-accent-strong` | `#5f75a742` | a stronger accent tint (translucent) |
| `--bg-warning` | `#a8794f29` | warning tint (translucent) |
| `--bg-danger` | `#a2545824` | danger tint: the fill of a destructive control and the danger pill (translucent) |
| `--bg-neutral` | `#5a564e1f` | neutral tint (translucent) |
| `--bg-sage` | `#6a87702e` | success tint (translucent) |
| `--press-text` | `#f6f4ef` | the label on a pressed button (a hovered one takes a deepened text-primary in this theme) |
| `--score-history` | `#0e7c6b` | chart: watch history (teal), Filtering & Scoring only |
| `--score-imdb` | `#c2610c` | chart: IMDb (amber), Filtering & Scoring only |
| `--surface-tint` | `#ddd8d2b9` | tinted control surface: outline buttons, neutral and accent pills, input add-ons, focused fields |
| `--surface-tint-warning` | `#dfd8cfb9` | the same control surface leaning to clay, for warning controls (surface-2 mixed 18% toward bg-warning) |
| `--bubble-field-bg` | `#e9e6dee0` | fields and slider tracks inside a sub-panel, so they sink into it (reads surface-1) |
| `--toast-info-bg` | `#d7d7d7` | an info toast: popup-bg mixed 12% toward text-accent |
| `--toast-success-bg` | `#d3d4d6` | a success toast: popup-bg mixed 16% toward accent (steel blue, not sage) |
| `--toast-warning-bg` | `#d9cec3` | a warning toast: popup-bg mixed 18% toward text-warning |
| `--toast-danger-bg` | `#dcccc7` | a danger toast: popup-bg mixed 18% toward text-danger |

#### Rules of Light's own

##### light/dimmed-stone

Applies to: static/css, templates; light theme

The light theme is dimmed stone, not white: the same hues and the same tonal ladder (page darkest, cards raised, insets sunk), pulled down so nothing glares. Its shadows are the palette's warm brown, not black. Its type, corners, spacing and motion are the default theme's: the radii, spacing and motion rules hold for both.

## Type

A geometric sans-serif such as Inter or Manrope, set as Inter, vendored in static/vendor; ui-monospace, Cascadia Code, Fira Code, Consolas for data.

## Shape

As the rule `radii` says:

Corners are generous and step down with the size of the thing: 16px on cards and on the accordion as a whole (its sections inside are square, divided by hairlines), 14px on popups, 12px on sub-panels inside a card, 10px on buttons, fields, dropdowns and pills, 8px on toasts, small chips and phone pills. Tracks, progress bars, switches and dots are fully round. Known drift, in the tracker as B11: Filtering & Scoring's own stylesheet sets its cards to 12px (14px under 760px), and sub-panels are 8px and 12px on Configuration and 8px, 10px and 12px on Filtering & Scoring.

## Space

As the rule `spacing` says:

Spacing is roomy around boxes and tight inside them. The page column has 28px above and below and 24px at the sides. Cards sit 16px apart and the groups inside a section 24px apart. A card's header is padded 12px by 16px and an accordion section's body starts 20px below its header. Inside a row, controls sit 8 to 12px apart, 10px most often. A field's label sits 4px above it, and its help line directly below in the muted colour. Spacing comes from Bootstrap's scale (mb-2, mb-3, g-3, g-4) in the templates, not from one-off margins.

## Motion

As the rule `motion` says:

Motion is short and says something changed. It is more than the quiet preset: besides eases on state changes there is a page entrance, a ripple on the tab pressed, stripes and a sweep on a running progress bar, and a pulse on a live status dot. Shared tokens: --pr-anim-in .22s ease-out, --pr-anim-out .18s. The page entrance rises 8px from 15% opacity over .7s, on the content only, and is not a view transition.

## Rules

Each is one rule of the design, by name; a session is handed one on the turn it edits a file or is asked about a word the rule names, and `bb design show NAME` reads one.

### tokens-only

Applies to: static/css, templates, static/js; colour, color, theme

Colour comes only from the tokens in static/css/base.css: :root is the dark theme (the default) and :root[data-theme="light"] the light one, so the toggle re-skins the whole app from one place. No hex in page CSS, templates or scripts. A colour only one page needs is still a token, declared once at the top of that page's stylesheet for both themes, as Filtering & Scoring's chart pair is. Known drift, in the tracker as B5: a few literals remain in dashboard.css and config.css, and the theme-color meta tags in base.html.

### bootstrap-mapped

Applies to: static/css, templates; bootstrap

Bootstrap 5.3.3 is the component base, but every --bs-* colour it reads (body, links, code, muted text, borders, check faces) is mapped to an app token in both themes. A stock Bootstrap blue, grey or pink showing through is a bug.

### css-files

Applies to: static/css, templates; stylesheet, css, cdn

CSS lives in static/css: base.css for everything shared and one file per page (dashboard, config, explorer). Only the welcome guide's styles stay inline. Nothing loads from a CDN: Bootstrap and Inter are vendored, because the app must work on a LAN with no internet.

### stamped-assets

Applies to: templates, app.py; asset_url, cache

The app's own static files (stylesheets, scripts, icons) are linked through asset_url, whose content hash makes a changed file a new URL; the vendored Bootstrap and Inter carry their version in the filename instead. Both are served immutable for a year, so an unchanged file is never refetched.

### glass

Applies to: static/css, templates; glass, blur, background

The material is frosted glass: translucent surfaces (surface-1 cards, surface-2 headers and fields) over a fixed page wash of three soft glows, steel blue top left, clay top right and sage bottom right, painted on a viewport-fixed layer so every page shows them the same. The 16px backdrop blur sits where content passes underneath: the sticky header and title bar, the accordion and the buttons. Cards themselves are not blurred.

### raised-and-sunk

Applies to: static/css, templates; button, field, input

Buttons are raised: a sheen, a light top edge and a shadow that lifts on hover and sinks under the press. Fields are the same material lit the other way, sunk with an inset shadow, so a field and its add-on button read as one object.

### hover-and-press

Applies to: static/css, templates; hover, pressed

A button's hover fill is the exact midpoint between its resting fill and its pressed fill. The pressed fill is the family's own colour a shade darker (accent and warning darken their border colour, neutral its muted text; danger keeps its own red), held at 86% so the glass still shows.

### radii

Applies to: static/css, templates; radius, corner, rounded

Corners are generous and step down with the size of the thing: 16px on cards and on the accordion as a whole (its sections inside are square, divided by hairlines), 14px on popups, 12px on sub-panels inside a card, 10px on buttons, fields, dropdowns and pills, 8px on toasts, small chips and phone pills. Tracks, progress bars, switches and dots are fully round. Known drift, in the tracker as B11: Filtering & Scoring's own stylesheet sets its cards to 12px (14px under 760px), and sub-panels are 8px and 12px on Configuration and 8px, 10px and 12px on Filtering & Scoring.

### spacing

Applies to: static/css, templates; spacing, padding, margin, gap

Spacing is roomy around boxes and tight inside them. The page column has 28px above and below and 24px at the sides. Cards sit 16px apart and the groups inside a section 24px apart. A card's header is padded 12px by 16px and an accordion section's body starts 20px below its header. Inside a row, controls sit 8 to 12px apart, 10px most often. A field's label sits 4px above it, and its help line directly below in the muted colour. Spacing comes from Bootstrap's scale (mb-2, mb-3, g-3, g-4) in the templates, not from one-off margins.

### colour-meaning

Applies to: static/css, static/js, templates; red, danger, warning, success

Colour says what an action does. Red is for what deletes or stops (Cleanup, a running Cleanup, Automatic Cleanup, Stop, Force stop, Reset MediaReducer, resetting invalid values, the Stopped and Failed pills) and for errors. Clay is for warnings and Debug Cleanup. Steel blue marks a run in progress that deletes nothing, and tints the success toast. Sage is for Done. Simulate's button is neutral, like other actions that change nothing.

### state-pill

Applies to: static/css, static/js, templates; pill, badge, status

Status is one component: the state pill (.pr-pill--state with is-accent, is-neutral, is-warning or is-danger, and is-done in sage on the run panel), 32px tall (24px on phones) with a dot and a short label, such as the run badge in the header and the run panel's Idle, Running, Cleaning, Debugging, Done, Done · errors, Stopped and Failed.

### contrast

Applies to: static/css, templates; contrast

Text on a card reads at 4.5:1 or better in both themes. That is why success text is its own sage shade, lighter than the success fill in the dark theme and darker in the light, and why the light theme darkens the text on a hover fill.

### type-scale

Applies to: static/css, templates; font size, type scale, rem

Type is Inter. Every size under 1rem comes from the scale --fs-3xs .6rem, --fs-2xs .68, --fs-xs .72, --fs-sm .78, --fs-md .82, --fs-lg .85, --fs-xl .88, --fs-2xl .95. Sizes are rem, never px, so a reader's browser font size is honoured on every page.

### weights

Applies to: static/css, templates; font weight, bold

Weights: 400 for prose, 500 for labels, 600 for headings, card titles and buttons, 700 for figures and marks that must hold at a glance (the dashboard figures, the brand name, Stop, the step numbers). The two heavier weights are one-offs: 750 on the Dashboard card figures' titles and 800 on a section header's issue mark.

### mono-data

Applies to: static/css, templates; monospace, log

Data is monospace (--font-mono: ui-monospace, Cascadia Code, Fira Code, Consolas): the log terminal, file paths, and code. The log uses term-bg and term-text, one line box (--log-line 1.25rem). Known drift, in the tracker as B12: Deletion History's paths and the folder browser's path use their own monospace stacks.

### motion

Applies to: static/css, static/js, templates; animation, transition, motion

Motion is short and says something changed. It is more than the quiet preset: besides eases on state changes there is a page entrance, a ripple on the tab pressed, stripes and a sweep on a running progress bar, and a pulse on a live status dot. Shared tokens: --pr-anim-in .22s ease-out, --pr-anim-out .18s. The page entrance rises 8px from 15% opacity over .7s, on the content only, and is not a view transition.

### theme-flip

Applies to: static/css, static/js, templates; theme toggle

A theme flip is one .22s cross-fade of the whole page (a view transition), with element transitions held off during it, so no element is caught between the two palettes.

### reduced-motion

Applies to: static/css, static/js, templates; reduced motion, reduce visual effects

No motion under prefers-reduced-motion, or with the Reduce visual effects setting on. Disable background blur turns the glass blur off. Both are per browser.

### shared-header

Applies to: templates/base.html, static/css/base.css, static/js/base.js; header, nav, tab

Every page shares one header: the name MediaReducer over MEDIA LIBRARY MANAGER, three tabs (Dashboard, Configuration, Filtering & Scoring), a run badge while a run is live (Running, Cleaning or Debugging), a ? button that opens the welcome guide, and the Light/Dark toggle.

### settings-pages

Applies to: templates/config.html, templates/deletion_score_explorer.html, static/js/config.js, static/js/explorer.js; save, revert, accordion

The two settings pages open with the page title and Revert and Save at the top right. Their content is accordion sections. Save applies, and Revert returns every field to what was last saved.

### phone-layout

Applies to: static/css, templates; phone, mobile, responsive

Layout holds from 320px up. On phones the header, the run stats and the connection cards restack and no number breaks across lines. There is no single breakpoint scale: each component breaks where it stops fitting. The common ones are 768px (the header goes to one row), 640px (pills drop to 24px and toasts span the bottom), 575px (the run stats go two by two), 520px and 390px (small buttons drop to 28px, then 26px) and 400px and under (the header tightens).

### em-dash-for-missing

Applies to: static/css, static/js, templates; placeholder, missing

A missing figure is an em dash, never 0: 0 means measured and found none, and a dash means the question does not apply or has no data yet.

### visible-focus

Applies to: static/css, templates; focus, keyboard

Keyboard focus is visible on everything you can tab to: a 2px outline in border-accent, offset 2px, on buttons, close buttons, tabs, linked pills, checkboxes, switches and sliders. Fields and dropdowns show it as a 2px ring of bg-accent around their own edge. Plain text links keep the browser's own focus ring.

### control-sizes

Applies to: static/css, templates; height, size, button, field, dropdown

Controls that share a row are the same height. The base sizes are 32px for buttons, state pills and inline dropdowns, and 34px for fields and full dropdowns. Open gaps are in the tracker as B4: Filtering & Scoring's number fields are 42px, and on phones small buttons drop to 28px (520px and under) and 26px (390px and under) and pills to 24px, all under the 44px tap target.

### page-width

Applies to: static/css, templates; width, layout, container

The page is one centred column, 1280px at most, with 28px above and below and 24px at the sides. The header aligns to the same column.

### section-headings

Applies to: templates, static/js, app.py, engine.py, notify.py, run_issues.py; heading, section

Section headings (accordion headers) are Title Case, because messages send people to them by name: Scheduler Mode, Connections, Media Library Paths, Space Thresholds, Notifications, Advanced, Cleanup Scope, Scoring & Ordering, Eligibility Filters, TV Show Scoring.

### group-titles

Applies to: templates; title

Group titles inside a section and card titles are sentence case (Server software, Deletion delay, IMDb ratings data).

### button-labels

Applies to: templates, static/js, app.py, engine.py, notify.py, run_issues.py; button, label

Buttons are sentence case and start with the verb (Clear cache, Reset to defaults, Download report). Feature names keep their capitals wherever they appear: Simulate, Cleanup, Automatic Cleanup, Monitor Only, Auto Detect, Check for Errors.

### one-name

Applies to: templates, static/js, app.py, engine.py, notify.py, run_issues.py, README.md; wording, rename, message

One name for each thing everywhere: Simulate for the dry run and Cleanup for the run that deletes; Space Thresholds for Headroom target, Redline floor and Library Size Cap; deleted and freed; Done. Say title where a row can be a movie or a TV season.

### plain-words

Applies to: templates, static/js, app.py, engine.py, notify.py, run_issues.py, README.md; wording, message, copy

Write short and plain: what happened, then what to do. No internal terms (no soft shelf, no near-ties). Em dashes, not hyphens, between clauses; an ellipsis character, not three dots; plurals written out, not (s).

### say-why-locked

Applies to: templates, static/js, app.py, engine.py, notify.py, run_issues.py; disabled, locked

A control that cannot be used says why, in the words of the fix, such as Connect or uncheck the selected media server first.

## Pages

Each page is a layout of labeled blocks on a frame, named for what it is for, on the platform it is built for.

### Dashboard (Web app)

Platform: a responsive web app: the layout holds at phone and desktop widths, and every tap target is at least 44px on a coarse pointer.
Layout of Dashboard on a desktop frame (12 columns by 10 rows: the frame shows 8 of them, and the page scrolls), from the Dashboard template, numbered in drawing order (a later block draws over an earlier one where they overlap):
  1. Header (the band at the top): the shared header: name, three tabs, running badge, ?, theme toggle, across the top, row 1 of 10
  2. Text (a block of prose): title Dashboard, then page notes when there are any (the database-reset note), across the middle, row 2 of 10
  3. Card (a box holding one thing): Storage, on the left, columns 1 to 4 of 12, rows 3 to 5 of 10
  4. Text (a block of prose): STORAGE, the GB free figure, used / total (% USED), and ↻ at the corner, on the left, columns 1 to 4 of 12, row 3 of 10, inside block 3 (Card: Storage)
  5. Text (a block of prose): Media library: its size in GB, on the left, columns 1 to 4 of 12, row 4 of 10, inside block 3 (Card: Storage)
  6. Chart (a chart or a meter): the disk bar: used, the library share, and marks for cap, headroom and redline, with a legend, on the left, columns 1 to 4 of 12, row 5 of 10, inside block 3 (Card: Storage)
  7. Card (a box holding one thing): Space Thresholds, with ⚙ at the corner linking to Space Thresholds settings, in the middle, columns 5 to 8 of 12, rows 3 to 5 of 10
  8. Text (a block of prose): Headroom target: the GB figure, or Not set, in the middle, columns 5 to 8 of 12, row 3 of 10, inside block 7 (Card: Space Thresholds)
  9. Text (a block of prose): Redline floor: the GB figure, or Off, or Redline only, in the middle, columns 5 to 8 of 12, row 4 of 10, inside block 7 (Card: Space Thresholds)
  10. Text (a block of prose): Library cap: the GB figure, or Not set; a breach note under the rows only when a limit is crossed, in the middle, columns 5 to 8 of 12, row 5 of 10, inside block 7 (Card: Space Thresholds)
  11. Card (a box holding one thing): Last Run, on the right, columns 9 to 12 of 12, rows 3 to 5 of 10
  12. Text (a block of prose): LAST RUN with the scheduler-mode pill (Paused, Monitor Only, Automatic Cleanup in red); when it ran; next run, on the right, columns 9 to 12 of 12, rows 3 to 4 of 10, inside block 11 (Card: Last Run)
  13. Button (an action to press): n MARKED · n ELIGIBLE: opens the history popup as Marked & Eligible Deletions, in the middle, columns 9 to 10 of 12, row 5 of 10, inside block 11 (Card: Last Run)
  14. Button (an action to press): n FILES · n GB, Lifetime deletions & space freed: opens Deletion History, on the right, columns 11 to 12 of 12, row 5 of 10, inside block 11 (Card: Last Run)
  15. Content (the main reading or working area): Run Controls, across the bottom, rows 6 to 10 of 10
  16. Text (a block of prose): Run Controls, the card header, on the left, columns 1 to 6 of 12, row 6 of 10, inside block 15 (Content: Run Controls)
  17. Button (an action to press): Simulate (quiet outline), in the middle, columns 7 to 8 of 12, row 6 of 10, inside block 15 (Content: Run Controls)
  18. Button (an action to press): Cleanup (red), or a clay Debug Cleanup (Dry Run) in debug mode, in the middle, columns 9 to 10 of 12, row 6 of 10, inside block 15 (Content: Run Controls)
  19. Button (an action to press): Stop, lit only while a run is live, in the middle, column 11 of 12, row 6 of 10, inside block 15 (Content: Run Controls)
  20. Button (an action to press): i: shows the run help (Simulate previews, Cleanup deletes, ↻ refreshes) under the header, on the right, column 12 of 12, row 6 of 10, inside block 15 (Content: Run Controls)
  21. Text (a block of prose): the state pill (Idle, Running, Cleaning, Debugging, Done, Done · errors, Stopped, Failed), who, and the message, on the left, columns 1 to 4 of 12, row 7 of 10, inside block 15 (Content: Run Controls)
  22. Tabs (a strip of tabs switching one area): the five steps: Checking, Reading library, Scoring, Cleanup, Done, each a numbered dot, on the right, columns 5 to 12 of 12, row 7 of 10, inside block 15 (Content: Run Controls)
  23. Chart (a chart or a meter): the progress bar with its label, percentage and the current item, across the middle, row 8 of 10, inside block 15 (Content: Run Controls)
  24. Card (a box holding one thing): Scanned: jumps to the scan section of the log, on the left, columns 1 to 3 of 12, row 9 of 10, inside block 15 (Content: Run Controls)
  25. Card (a box holding one thing): Eligible: jumps to the eligible section, in the middle, columns 4 to 6 of 12, row 9 of 10, inside block 15 (Content: Run Controls)
  26. Card (a box holding one thing): Deleted (or Would delete): jumps to the deletions section, in the middle, columns 7 to 9 of 12, row 9 of 10, inside block 15 (Content: Run Controls)
  27. Card (a box holding one thing): Freed (or Would free): jumps to the summary, on the right, columns 10 to 12 of 12, row 9 of 10, inside block 15 (Content: Run Controls)
  28. List (rows of like things): issues by category, shown only when a run had any, on the left, columns 1 to 9 of 12, row 10 of 10, inside block 15 (Content: Run Controls)
  29. Button (an action to press): ⤢ Show detailed log: opens the log window, on the right, columns 10 to 12 of 12, row 10 of 10, inside block 15 (Content: Run Controls)
The same blocks on a phone frame (6 columns by 20 rows: the frame shows 12 of them, and the page scrolls):
  1. Header (the band at the top): the shared header: name, three tabs, running badge, ?, theme toggle, across the top, row 1 of 20
  2. Text (a block of prose): title Dashboard, then page notes when there are any (the database-reset note), across the middle, row 2 of 20
  3. Card (a box holding one thing): Storage, across the middle, rows 3 to 5 of 20
  4. Text (a block of prose): STORAGE, the GB free figure, used / total (% USED), and ↻ at the corner, across the middle, row 3 of 20, inside block 3 (Card: Storage)
  5. Text (a block of prose): Media library: its size in GB, across the middle, row 4 of 20, inside block 3 (Card: Storage)
  6. Chart (a chart or a meter): the disk bar: used, the library share, and marks for cap, headroom and redline, with a legend, across the middle, row 5 of 20, inside block 3 (Card: Storage)
  7. Card (a box holding one thing): Space Thresholds, with ⚙ at the corner linking to Space Thresholds settings, across the middle, rows 6 to 8 of 20
  8. Text (a block of prose): Headroom target: the GB figure, or Not set, across the middle, row 6 of 20, inside block 7 (Card: Space Thresholds)
  9. Text (a block of prose): Redline floor: the GB figure, or Off, or Redline only, across the middle, row 7 of 20, inside block 7 (Card: Space Thresholds)
  10. Text (a block of prose): Library cap: the GB figure, or Not set; a breach note under the rows only when a limit is crossed, across the middle, row 8 of 20, inside block 7 (Card: Space Thresholds)
  11. Card (a box holding one thing): Last Run, across the middle, rows 9 to 11 of 20
  12. Text (a block of prose): LAST RUN with the scheduler-mode pill (Paused, Monitor Only, Automatic Cleanup in red); when it ran; next run, across the middle, rows 9 to 10 of 20, inside block 11 (Card: Last Run)
  13. Button (an action to press): n MARKED · n ELIGIBLE: opens the history popup as Marked & Eligible Deletions, on the left, columns 1 to 3 of 6, row 11 of 20, inside block 11 (Card: Last Run)
  14. Button (an action to press): n FILES · n GB, Lifetime deletions & space freed: opens Deletion History, on the right, columns 4 to 6 of 6, row 11 of 20, inside block 11 (Card: Last Run)
  15. Content (the main reading or working area): Run Controls, across the bottom, rows 12 to 20 of 20
  16. Text (a block of prose): Run Controls, the card header, across the middle, row 12 of 20, inside block 15 (Content: Run Controls)
  17. Button (an action to press): Simulate (quiet outline), on the left, columns 1 to 2 of 6, row 13 of 20, inside block 15 (Content: Run Controls)
  18. Button (an action to press): Cleanup (red), or a clay Debug Cleanup (Dry Run) in debug mode, in the middle, columns 3 to 4 of 6, row 13 of 20, inside block 15 (Content: Run Controls)
  19. Button (an action to press): Stop, lit only while a run is live, in the middle, column 5 of 6, row 13 of 20, inside block 15 (Content: Run Controls)
  20. Button (an action to press): i: shows the run help (Simulate previews, Cleanup deletes, ↻ refreshes) under the header, on the right, column 6 of 6, row 13 of 20, inside block 15 (Content: Run Controls)
  21. Text (a block of prose): the state pill (Idle, Running, Cleaning, Debugging, Done, Done · errors, Stopped, Failed), who, and the message, across the middle, row 14 of 20, inside block 15 (Content: Run Controls)
  22. Tabs (a strip of tabs switching one area): the five steps: Checking, Reading library, Scoring, Cleanup, Done, each a numbered dot, across the middle, row 15 of 20, inside block 15 (Content: Run Controls)
  23. Chart (a chart or a meter): the progress bar with its label, percentage and the current item, across the middle, row 16 of 20, inside block 15 (Content: Run Controls)
  24. Card (a box holding one thing): Scanned: jumps to the scan section of the log, on the left, columns 1 to 3 of 6, row 17 of 20, inside block 15 (Content: Run Controls)
  25. Card (a box holding one thing): Eligible: jumps to the eligible section, on the right, columns 4 to 6 of 6, row 17 of 20, inside block 15 (Content: Run Controls)
  26. Card (a box holding one thing): Deleted (or Would delete): jumps to the deletions section, on the left, columns 1 to 3 of 6, row 18 of 20, inside block 15 (Content: Run Controls)
  27. Card (a box holding one thing): Freed (or Would free): jumps to the summary, on the right, columns 4 to 6 of 6, row 18 of 20, inside block 15 (Content: Run Controls)
  28. List (rows of like things): issues by category, shown only when a run had any, across the middle, row 19 of 20, inside block 15 (Content: Run Controls)
  29. Button (an action to press): ⤢ Show detailed log: opens the log window, across the bottom, row 20 of 20, inside block 15 (Content: Run Controls)
Notes:
  The status of the library and the runs, at a glance, with the run buttons. Polls /api/status every 3 s while the tab is visible.
  The three cards share a row; Storage has ↻ and Space Thresholds ⚙ at the top right. When a limit is crossed the crossed row turns red and a breach note under the rows says by how much and each has three parts: a label with the headline figure, a middle line, and a bottom band. The Last Run card's pill is the scheduler mode and links to Scheduler Mode; its two bottom buttons open Deletion History. In Run Controls the header row holds the buttons, then the state line, the five steps, the progress bar, the four stat tiles, the issues list (hidden when empty) and the log button.
  Measured on the dev instance: at 1280px the three cards sit side by side (400px each, 16px apart, 272px tall) over the run panel (374px), and the page is about 850px tall. At 390px the cards stack full width in the same order, the header takes two rows (87px), the stat tiles go two by two, the Run Controls buttons stay in one row, and the page is about 1500px tall with no sideways scroll. The i button opens a line of run help between the header and the state line. The mode pill links to Scheduler Mode, or to Connections while connecting. Opened from the marked count, the history popup is titled Marked & Eligible Deletions and its date column reads Deletes. While a run is live the fourth step reads Simulating, Deleting, Debugging or Summary.

### Detailed log (Web app)

Platform: a responsive web app: the layout holds at phone and desktop widths, and every tap target is at least 44px on a coarse pointer.
Layout of Detailed log on a desktop frame (12 columns by 8 rows), from the Blank template, numbered in drawing order (a later block draws over an earlier one where they overlap):
  1. Content (the main reading or working area): the Dashboard beneath, still usable: the window is not modal, filling the frame
  2. Overlay (a dialog, sheet, drawer, popover or toast over the page): the log window, floating and draggable by its header, in the middle, columns 2 to 11 of 12, rows 2 to 8 of 8
  3. Text (a block of prose): Detailed log, and which view is shown (the run, or the full log), in the middle, columns 2 to 6 of 12, row 2 of 8, inside block 2 (Overlay: the log window)
  4. Button (an action to press): Download, in the middle, columns 7 to 8 of 12, row 2 of 8, inside block 2 (Overlay: the log window)
  5. Button (an action to press): Show full log (appears when a run log is shown), in the middle, columns 9 to 10 of 12, row 2 of 8, inside block 2 (Overlay: the log window)
  6. Button (an action to press): ✕ close, in the middle, column 11 of 12, row 2 of 8, inside block 2 (Overlay: the log window)
  7. Content (the main reading or working area): the log terminal: monospace on term-bg, one line per entry, with ====== section banners the run tiles jump to, in the middle, columns 2 to 11 of 12, rows 3 to 8 of 8, inside block 2 (Overlay: the log window)
  8. Button (an action to press): ↓ Jump to latest, floating at the foot while scrolled up, in the middle, columns 10 to 11 of 12, row 8 of 8, inside block 7 (Content: the log terminal)
The same blocks on a phone frame (6 columns by 12 rows):
  1. Content (the main reading or working area): the Dashboard beneath, still usable: the window is not modal, filling the frame
  2. Overlay (a dialog, sheet, drawer, popover or toast over the page): the log window, floating and draggable by its header, filling the frame
  3. Text (a block of prose): Detailed log, and which view is shown (the run, or the full log), on the left, columns 1 to 3 of 6, row 1 of 12, inside block 2 (Overlay: the log window)
  4. Button (an action to press): Download, in the middle, column 4 of 6, row 1 of 12, inside block 2 (Overlay: the log window)
  5. Button (an action to press): Show full log (appears when a run log is shown), in the middle, column 5 of 6, row 1 of 12, inside block 2 (Overlay: the log window)
  6. Button (an action to press): ✕ close, on the right, column 6 of 6, row 1 of 12, inside block 2 (Overlay: the log window)
  7. Content (the main reading or working area): the log terminal: monospace on term-bg, one line per entry, with ====== section banners the run tiles jump to, across the bottom, rows 2 to 12 of 12, inside block 2 (Overlay: the log window)
  8. Button (an action to press): ↓ Jump to latest, floating at the foot while scrolled up, on the right, columns 5 to 6 of 6, row 12 of 12, inside block 7 (Content: the log terminal)
Notes:
  A floating, non-modal window over the Dashboard, opened from Show detailed log. The header row holds the title, Download, Show full log and the close x; the body is the terminal. Jump to latest appears over the terminal's foot when scrolled up.
  Measured: at 1280px it is 1100px by 688px, centred, with the page visible around it. At 390px it fills the screen. Before any run the terminal says: Pick an action above to run MediaReducer. Live output will stream here.

### Configuration (Web app)

Platform: a responsive web app: the layout holds at phone and desktop widths, and every tap target is at least 44px on a coarse pointer.
Layout of Configuration on a desktop frame (12 columns by 14 rows: the frame shows 8 of them, and the page scrolls), from the Settings template, numbered in drawing order (a later block draws over an earlier one where they overlap):
  1. Header (the band at the top): the shared header, across the top, row 1 of 14
  2. Text (a block of prose): Configuration, on the left, columns 1 to 8 of 12, row 2 of 14
  3. Button (an action to press): Revert (lit once a field changes), in the middle, columns 9 to 10 of 12, row 2 of 14
  4. Button (an action to press): Save (lit once a field changes; asks first when the save would start deleting), on the right, columns 11 to 12 of 12, row 2 of 14
  5. Text (a block of prose): page notes: the red ⚠ Invalid config file card first, then a run in progress and a switch to Monitor Only, across the middle, row 3 of 14
  6. Form (fields a person fills in): Scheduler Mode, open on arrival, across the middle, rows 4 to 9 of 14
  7. Text (a block of prose): Scheduler Mode, the section header, across the middle, row 4 of 14, inside block 6 (Form: Scheduler Mode)
  8. Form (fields a person fills in): Paused, Monitor Only or Automatic Cleanup, one radio each with what it does; Set to Monitor Only at startup, across the middle, rows 5 to 7 of 14, inside block 6 (Form: Scheduler Mode)
  9. Form (fields a person fills in): Time: Daily run time, Time zone and Time format, three dropdowns, across the middle, rows 8 to 9 of 14, inside block 6 (Form: Scheduler Mode)
  10. Form (fields a person fills in): Connections: Connection status and Check for Errors, server software, appdata mounts, Auto Detect API Keys, URLs, keys, across the middle, row 10 of 14
  11. Form (fields a person fills in): Media Library Paths: monitored directories, always-protect collections, optional Radarr and Sonarr cleanup, across the middle, row 11 of 14
  12. Form (fields a person fills in): Space Thresholds: the disk bar, Headroom target, Redline floor, Library Size Cap, Deletion delay, across the middle, row 12 of 14
  13. Form (fields a person fills in): Notifications: what to send, the services (Discord to Apprise), Send test notification, across the middle, row 13 of 14
  14. Form (fields a person fills in): Advanced: IMDb ratings data, logging, appearance, troubleshooting; Cache and three red-edged cards, across the bottom, row 14 of 14
The same blocks on a phone frame (6 columns by 23 rows: the frame shows 12 of them, and the page scrolls):
  1. Header (the band at the top): the shared header, across the top, row 1 of 23
  2. Text (a block of prose): Configuration, on the left, columns 1 to 4 of 6, row 2 of 23
  3. Button (an action to press): Revert (lit once a field changes), in the middle, column 5 of 6, row 2 of 23
  4. Button (an action to press): Save (lit once a field changes; asks first when the save would start deleting), on the right, column 6 of 6, row 2 of 23
  5. Text (a block of prose): page notes: the red ⚠ Invalid config file card first, then a run in progress and a switch to Monitor Only, across the middle, row 3 of 23
  6. Form (fields a person fills in): Scheduler Mode, open on arrival, across the middle, rows 4 to 18 of 23
  7. Text (a block of prose): Scheduler Mode, the section header, across the middle, row 4 of 23, inside block 6 (Form: Scheduler Mode)
  8. Form (fields a person fills in): Paused, Monitor Only or Automatic Cleanup, one radio each with what it does; Set to Monitor Only at startup, across the middle, rows 5 to 13 of 23, inside block 6 (Form: Scheduler Mode)
  9. Form (fields a person fills in): Time: Daily run time, Time zone and Time format, three dropdowns, across the middle, rows 14 to 18 of 23, inside block 6 (Form: Scheduler Mode)
  10. Form (fields a person fills in): Connections: Connection status and Check for Errors, server software, appdata mounts, Auto Detect API Keys, URLs, keys, across the middle, row 19 of 23
  11. Form (fields a person fills in): Media Library Paths: monitored directories, always-protect collections, optional Radarr and Sonarr cleanup, across the middle, row 20 of 23
  12. Form (fields a person fills in): Space Thresholds: the disk bar, Headroom target, Redline floor, Library Size Cap, Deletion delay, across the middle, row 21 of 23
  13. Form (fields a person fills in): Notifications: what to send, the services (Discord to Apprise), Send test notification, across the middle, row 22 of 23
  14. Form (fields a person fills in): Advanced: IMDb ratings data, logging, appearance, troubleshooting; Cache and three red-edged cards, across the bottom, row 23 of 23
Notes:
  One column of accordion sections, not a side nav. Revert and Save sit at the top right beside the title, and a save that would start deleting asks first. An invalid config.json shows as a red card before the form; the page notes (a run in progress, an automatic switch to Monitor Only) follow, between the title and the sections. Space Thresholds, Notifications and Advanced each carry Reset to defaults in their header row. Media Library Paths and Space Thresholds say Connect or uncheck the selected media server first while the chosen server is not connected, and the threshold fields also wait for a saved monitored directory (Save a monitored directory first).
  Scheduler Mode is open on arrival (700px at 1280px, 1085px at 390px) and the other five are closed, 53px each; Connections opens by itself when a connection has a problem. A closed section is about half a row; the layout gives each a full row, the smallest it can show, so the page reads a little longer here than it measures (1151px at 1280px). The phone layout is the same column, narrower: Revert and Save stay at the top right. Details by section. Scheduler Mode opens with How the scheduler runs on its own, and the Automatic Cleanup radio shows the Headroom, Redline and Library cap values. Connections adds API debug buttons in debug mode. Media Library Paths: each directory has Browse… and ✕, then + Add directory; Always protect — Plex collections and — Jellyfin collections each have Scan; then Optional Radarr cleanup and Optional Sonarr cleanup. Space Thresholds' Deletion delay has Reset marked delays. Notifications covers Discord, Telegram, Slack, Pushover, ntfy, Gotify and Apprise. Advanced's right column is Cache (Clear cache), ⚠ Safety percentage, ⚠ Reset MediaReducer and ⚠ Force stop a run; the invalid-config card offers Reset invalid values to defaults and Reset MediaReducer….

### Filtering & Scoring (Web app)

Platform: a responsive web app: the layout holds at phone and desktop widths, and every tap target is at least 44px on a coarse pointer.
Layout of Filtering & Scoring on a desktop frame (12 columns by 25 rows: the frame shows 8 of them, and the page scrolls), from the Blank template, numbered in drawing order (a later block draws over an earlier one where they overlap):
  1. Header (the band at the top): the shared header, across the top, row 1 of 25
  2. Text (a block of prose): Filtering & Scoring, then the intro line (What can be deleted, and in what order…) and, during a run, the run-lock note, on the left, columns 1 to 8 of 12, row 2 of 25
  3. Button (an action to press): Revert, in the middle, columns 9 to 10 of 12, row 2 of 25
  4. Button (an action to press): Save, on the right, columns 11 to 12 of 12, row 2 of 25
  5. Form (fields a person fills in): Cleanup Scope, open on arrival, across the middle, rows 3 to 5 of 25
  6. Text (a block of prose): Cleanup Scope, the section header (a section with an invalid value is flagged here even while closed), across the middle, row 3 of 25, inside block 5 (Form: Cleanup Scope)
  7. Form (fields a person fills in): Movies: Allow movie cleanup, with what that means, on the left, columns 1 to 6 of 12, rows 4 to 5 of 25, inside block 5 (Form: Cleanup Scope)
  8. Form (fields a person fills in): TV shows: Allow TV show cleanup, with what that means, on the right, columns 7 to 12 of 12, rows 4 to 5 of 25, inside block 5 (Form: Cleanup Scope)
  9. Form (fields a person fills in): Scoring & Ordering: four even cards: score balance, max staleness, file size optimization, quality bias, across the middle, row 6 of 25
  10. Form (fields a person fills in): Eligibility Filters: Minimum age (grace period), Unplayed, Maximum IMDb rating, Jellyfin favorites, across the middle, row 7 of 25
  11. Form (fields a person fills in): TV Show Scoring: Season eligibility, Season episode cap, TV show watch weight, All-season watch boost, across the middle, row 8 of 25
  12. Card (a box holding one thing): Single movie explorer, across the middle, rows 9 to 14 of 25
  13. Text (a block of prose): Single movie explorer: adjust a hypothetical movie and watch its retention score respond, across the middle, row 9 of 25, inside block 12 (Card: Single movie explorer)
  14. Card (a box holding one thing): step 1, Movie facts, on the left, columns 1 to 6 of 12, rows 10 to 14 of 25, inside block 12 (Card: Single movie explorer)
  15. Form (fields a person fills in): sliders for plays, last watched, users, IMDb rating and votes, each with its value, on the left, columns 1 to 6 of 12, rows 11 to 14 of 25, inside block 14 (Card: step 1)
  16. Card (a box holding one thing): step 2, Retention score breakdown, on the right, columns 7 to 12 of 12, rows 10 to 14 of 25, inside block 12 (Card: Single movie explorer)
  17. Chart (a chart or a meter): the pie: watch history (teal) against IMDb (amber), the rest unearned, in the middle, columns 7 to 9 of 12, rows 11 to 13 of 25, inside block 16 (Card: step 2)
  18. Text (a block of prose): the legend: Watch history, IMDb, Unearned, each with its weight and points, on the right, columns 10 to 12 of 12, rows 11 to 13 of 25, inside block 16 (Card: step 2)
  19. Text (a block of prose): Retention score: the figure, history + IMDb, its verdict pill, and the footnote on how ties are broken, on the right, columns 7 to 12 of 12, row 14 of 25, inside block 16 (Card: step 2)
  20. Card (a box holding one thing): Library, across the bottom, rows 15 to 25 of 25
  21. Text (a block of prose): Library, and what it is: the whole monitored library as of the last run, scored live, on the left, columns 1 to 2 of 12, row 15 of 25, inside block 20 (Card: Library)
  22. Form (fields a person fills in): Preview freeing n GB, and what that would delete, on the right, columns 3 to 12 of 12, row 15 of 25, inside block 20 (Card: Library)
  23. Form (fields a person fills in): Eligible first, the type filter (All types, Movies, TV shows) and Debug in debug mode, on the left, columns 1 to 6 of 12, row 16 of 25, inside block 20 (Card: Library)
  24. Text (a block of prose): the count of rows shown, on the right, columns 7 to 12 of 12, row 16 of 25, inside block 20 (Card: Library)
  25. Table (columns of data): the deletion order: # ↑, Title, Type, Year, IMDb, Votes, Plays, Users, Last watched, Added, Size, Retention, Eligibility, across the middle, rows 17 to 24 of 25, inside block 20 (Card: Library)
  26. Button (an action to press): ‹ Prev, on the left, columns 1 to 2 of 12, row 25 of 25, inside block 20 (Card: Library)
  27. Text (a block of prose): page n of m, in the middle, columns 3 to 4 of 12, row 25 of 25, inside block 20 (Card: Library)
  28. Button (an action to press): Next ›, in the middle, columns 5 to 6 of 12, row 25 of 25, inside block 20 (Card: Library)
  29. Form (fields a person fills in): rows per page: 10, 25, 50 or 100, in the middle, columns 7 to 8 of 12, row 25 of 25, inside block 20 (Card: Library)
The same blocks on a phone frame (6 columns by 50 rows: the frame shows 12 of them, and the page scrolls):
  1. Header (the band at the top): the shared header, across the top, row 1 of 50
  2. Text (a block of prose): Filtering & Scoring, then the intro line (What can be deleted, and in what order…) and, during a run, the run-lock note, on the left, columns 1 to 4 of 6, row 2 of 50
  3. Button (an action to press): Revert, in the middle, column 5 of 6, row 2 of 50
  4. Button (an action to press): Save, on the right, column 6 of 6, row 2 of 50
  5. Form (fields a person fills in): Cleanup Scope, open on arrival, across the middle, rows 3 to 9 of 50
  6. Text (a block of prose): Cleanup Scope, the section header (a section with an invalid value is flagged here even while closed), across the middle, row 3 of 50, inside block 5 (Form: Cleanup Scope)
  7. Form (fields a person fills in): Movies: Allow movie cleanup, with what that means, across the middle, rows 4 to 6 of 50, inside block 5 (Form: Cleanup Scope)
  8. Form (fields a person fills in): TV shows: Allow TV show cleanup, with what that means, across the middle, rows 7 to 9 of 50, inside block 5 (Form: Cleanup Scope)
  9. Form (fields a person fills in): Scoring & Ordering: four even cards: score balance, max staleness, file size optimization, quality bias, across the middle, row 10 of 50
  10. Form (fields a person fills in): Eligibility Filters: Minimum age (grace period), Unplayed, Maximum IMDb rating, Jellyfin favorites, across the middle, row 11 of 50
  11. Form (fields a person fills in): TV Show Scoring: Season eligibility, Season episode cap, TV show watch weight, All-season watch boost, across the middle, row 12 of 50
  12. Card (a box holding one thing): Single movie explorer, across the middle, rows 13 to 31 of 50
  13. Text (a block of prose): Single movie explorer: adjust a hypothetical movie and watch its retention score respond, across the middle, row 13 of 50, inside block 12 (Card: Single movie explorer)
  14. Card (a box holding one thing): step 1, Movie facts, across the middle, rows 14 to 22 of 50, inside block 12 (Card: Single movie explorer)
  15. Form (fields a person fills in): sliders for plays, last watched, users, IMDb rating and votes, each with its value, across the middle, rows 15 to 22 of 50, inside block 14 (Card: step 1)
  16. Card (a box holding one thing): step 2, Retention score breakdown, across the middle, rows 23 to 31 of 50, inside block 12 (Card: Single movie explorer)
  17. Chart (a chart or a meter): the pie: watch history (teal) against IMDb (amber), the rest unearned, on the left, columns 1 to 3 of 6, rows 24 to 27 of 50, inside block 16 (Card: step 2)
  18. Text (a block of prose): the legend: Watch history, IMDb, Unearned, each with its weight and points, on the right, columns 4 to 6 of 6, rows 24 to 27 of 50, inside block 16 (Card: step 2)
  19. Text (a block of prose): Retention score: the figure, history + IMDb, its verdict pill, and the footnote on how ties are broken, across the middle, rows 28 to 31 of 50, inside block 16 (Card: step 2)
  20. Card (a box holding one thing): Library, across the bottom, rows 32 to 50 of 50
  21. Text (a block of prose): Library, and what it is: the whole monitored library as of the last run, scored live, on the left, columns 1 to 2 of 6, row 32 of 50, inside block 20 (Card: Library)
  22. Form (fields a person fills in): Preview freeing n GB, and what that would delete, on the right, columns 3 to 6 of 6, row 32 of 50, inside block 20 (Card: Library)
  23. Form (fields a person fills in): Eligible first, the type filter (All types, Movies, TV shows) and Debug in debug mode, across the middle, row 33 of 50, inside block 20 (Card: Library)
  24. Text (a block of prose): the count of rows shown, across the middle, row 34 of 50, inside block 20 (Card: Library)
  25. Table (columns of data): the deletion order: # ↑, Title, Type, Year, IMDb, Votes, Plays, Users, Last watched, Added, Size, Retention, Eligibility, across the middle, rows 35 to 49 of 50, inside block 20 (Card: Library)
  26. Button (an action to press): ‹ Prev, on the left, columns 1 to 2 of 6, row 50 of 50, inside block 20 (Card: Library)
  27. Text (a block of prose): page n of m, in the middle, columns 3 to 4 of 6, row 50 of 50, inside block 20 (Card: Library)
  28. Button (an action to press): Next ›, on the right, columns 5 to 6 of 6, row 50 of 50, inside block 20 (Card: Library)
  29. Form (fields a person fills in): rows per page: 10, 25, 50 or 100, on the right, columns 5 to 6 of 6, row 50 of 50, inside block 20 (Card: Library)
Notes:
  What can be deleted and in what order. Changes preview instantly and Save applies them. A section with an invalid value is flagged on its header even while collapsed. The explorer card holds two sub-panels, step 1 and step 2, side by side; the Library card holds a two-row toolbar, the table in deletion order (# first, Retention and Eligibility last) and its paging.
  Measured: at 1280px Movie facts and the score breakdown sit side by side (558px and 616px wide, 516px tall); at 390px the breakdown drops under Movie facts and the table scrolls sideways inside its own card, never the page. The page is long: about 2350px at desktop and 3540px on a phone, most of it the library table at 25 rows a page. Scoring & Ordering is four equal cards to a row like Eligibility Filters (2 at tablet width, 1 on a phone); the balance slider no longer spans two. Quality bias depends on File size optimization: while that is unchecked its card stays visible but ghosted (connection-ghost) with the note 'Turn on File size optimization to unlock this.' The pager sits at the left (‹ Prev, page n of m, Next ›, rows per page) and is hidden when there is one page. Jellyfin favorites is ghosted with Connect Jellyfin to unlock this until Jellyfin connects. Season eligibility is a dropdown and the two TV weights are sliders. The IMDb note, when ratings are missing, is its own line between the toolbar and the table, and a footnote under the table explains # and the bracket.
This page's own rules:
  filtering-scoring/chart-colours: static/css/explorer.css, static/js/explorer.js, templates/deletion_score_explorer.html; chart, pie, slider (`bb design show filtering-scoring/chart-colours` reads it)

#### Rules of Filtering & Scoring's own

##### filtering-scoring/chart-colours

Applies to: static/css/explorer.css, static/js/explorer.js, templates/deletion_score_explorer.html; chart, pie, slider

Charts use their own pair, teal for watch history and amber for IMDb: a warm and cool pair that stays distinct under common colour-vision deficiencies, deepened in the light theme. The pie, its legend swatches and the matching sliders all read the same two tokens (score-history, score-imdb). Figures that change are set in tabular numerals.

### Popups (Web app)

Platform: a responsive web app: the layout holds at phone and desktop widths, and every tap target is at least 44px on a coarse pointer.
Layout of Popups on a desktop frame (12 columns by 8 rows), from the Blank template, numbered in drawing order (a later block draws over an earlier one where they overlap):
  1. Content (the main reading or working area): the page beneath, dimmed, filling the frame
  2. Overlay (a dialog, sheet, drawer, popover or toast over the page): a popup of the .pr-popup family, centred, in the middle, columns 3 to 10 of 12, rows 2 to 7 of 8
  3. Text (a block of prose): the title, in the middle, columns 3 to 9 of 12, row 2 of 8, inside block 2 (Overlay: a popup of the .pr-popup family)
  4. Button (an action to press): × close, in the middle, column 10 of 12, row 2 of 8, inside block 2 (Overlay: a popup of the .pr-popup family)
  5. Text (a block of prose): the body: what happened or what will happen, in plain words, with steps as a numbered list; or a table, or a folder list, in the middle, columns 3 to 10 of 12, rows 3 to 6 of 8, inside block 2 (Overlay: a popup of the .pr-popup family)
  6. Button (an action to press): the foot: Close or Cancel as a quiet outline button, in the middle, columns 7 to 8 of 12, row 7 of 8, inside block 2 (Overlay: a popup of the .pr-popup family)
  7. Button (an action to press): the verb beside it, red when it deletes (Confirm unless named), in the middle, columns 9 to 10 of 12, row 7 of 8, inside block 2 (Overlay: a popup of the .pr-popup family)
  8. Overlay (a dialog, sheet, drawer, popover or toast over the page): toasts, stacked at the bottom right, tinted by meaning, on the right, columns 9 to 12 of 12, row 8 of 8
The same blocks on a phone frame (6 columns by 12 rows):
  1. Content (the main reading or working area): the page beneath, dimmed, filling the frame
  2. Overlay (a dialog, sheet, drawer, popover or toast over the page): a popup of the .pr-popup family, centred, across the middle, rows 2 to 11 of 12
  3. Text (a block of prose): the title, on the left, columns 1 to 5 of 6, row 2 of 12, inside block 2 (Overlay: a popup of the .pr-popup family)
  4. Button (an action to press): × close, on the right, column 6 of 6, row 2 of 12, inside block 2 (Overlay: a popup of the .pr-popup family)
  5. Text (a block of prose): the body: what happened or what will happen, in plain words, with steps as a numbered list; or a table, or a folder list, across the middle, rows 3 to 9 of 12, inside block 2 (Overlay: a popup of the .pr-popup family)
  6. Button (an action to press): the foot: Close or Cancel as a quiet outline button, on the left, columns 1 to 3 of 6, row 10 of 12, inside block 2 (Overlay: a popup of the .pr-popup family)
  7. Button (an action to press): the verb beside it, red when it deletes (Confirm unless named), on the right, columns 4 to 6 of 6, row 10 of 12, inside block 2 (Overlay: a popup of the .pr-popup family)
  8. Overlay (a dialog, sheet, drawer, popover or toast over the page): toasts, stacked at the bottom right, tinted by meaning, across the bottom, row 12 of 12
Notes:
  The .pr-popup family, centred over a dimmed page, 14px radius: a header with the title and a close x, the body, and a foot with the buttons at the right. Welcome to MediaReducer (opens once on a fresh install and from ?; shows the version and build), the confirm dialog, IMDb ratings needed, Deletion History (a table, --fill --table, opened from the Last Run card; titled Marked & Eligible Deletions when opened on the marked list) and Browse Library, the folder browser (--fill). Toasts are not popups: they stack at the bottom right, 24px in, and stretch across the bottom on a phone.
  Measured: 860px wide at 1280px, the confirm dialog 520px and Deletion History 1180px. At 390px each keeps 8px from every edge, except Deletion History, which fills the screen. Debug mode adds one outside the family: the debug output box (Library snapshot state, Cache contents…), a plain dialog with Copy, Download and Close in its header. Exceptions at the foot: Deletion History has Download and Erase log and closes only by its ×; Browse Library has no foot; the confirm dialog can carry a third button; the welcome guide adds Get started in Configuration.
This page's own rules:
  popups/one-family: static/css, static/js, templates; modal, popup, dialog (`bb design show popups/one-family` reads it)
  popups/confirm-deletes: static/css, static/js, templates; confirm, delete (`bb design show popups/confirm-deletes` reads it)
  popups/toasts: static/css, static/js, templates; toast (`bb design show popups/toasts` reads it)

#### Rules of Popups's own

##### popups/one-family

Applies to: static/css, static/js, templates; modal, popup, dialog

For Popups. Popups are one family: a Bootstrap modal with .pr-popup, plus --fill for a popup that fills the viewport and --table for one holding a table. They are the welcome guide, the confirm dialog, the IMDb help, Deletion History and the library folder browser. Each has a close x at the top right. The foot holds a quiet outline Close (Cancel on the confirm dialog), except Deletion History, whose foot is Download and Erase log, and the folder browser, which has none. Debug mode's output box is the one dialog outside the family.

##### popups/confirm-deletes

Applies to: static/css, static/js, templates; confirm, delete

A confirmation before anything is deleted names what will be deleted and when, and puts the destructive verb on a red button.

##### popups/toasts

Applies to: static/css, static/js, templates; toast

For Popups. Toasts are tinted from popup-bg toward their meaning by color-mix (info toward text-accent, success toward the steel-blue accent, warning toward text-warning, danger toward text-danger), so they sit in the palette in both themes.
