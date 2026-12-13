#!/usr/bin/env python3
"""Regression tests for B4, B5, B8, B11, B12 (UI/CSS/Dashboard polish)."""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

TMP = Path(tempfile.mkdtemp(prefix="mr_b5c3_"))
os.environ["MEDIAREDUCER_LIBRARY_PATH"] = str(TMP / "lib")
os.environ["MEDIAREDUCER_CONFIG_DIR"] = str(TMP / "cfg")
os.environ["MEDIAREDUCER_CONFIG"] = str(TMP / "cfg" / "config.json")
(TMP / "out").mkdir(parents=True, exist_ok=True)
(TMP / "cfg").mkdir(parents=True, exist_ok=True)
(TMP / "lib").mkdir(parents=True, exist_ok=True)

import app as A  # noqa: E402

fails = []


def check(name, cond, detail=""):
    if cond:
        print(f"PASS  {name}")
    else:
        print(f"FAIL  {name}" + (f" ({detail})" if detail else ""))
        fails.append(name)


base_css = (ROOT / "static/css/base.css").read_text(encoding="utf-8")
config_css = (ROOT / "static/css/config.css").read_text(encoding="utf-8")
dashboard_css = (ROOT / "static/css/dashboard.css").read_text(encoding="utf-8")
explorer_css = (ROOT / "static/css/explorer.css").read_text(encoding="utf-8")
base_html = (ROOT / "templates/base.html").read_text(encoding="utf-8")
base_js = (ROOT / "static/js/base.js").read_text(encoding="utf-8")
dashboard_js = (ROOT / "static/js/dashboard.js").read_text(encoding="utf-8")

# ── B12: File paths use var(--font-mono) ──
check("B12: .dh-path uses var(--font-mono)",
      bool(re.search(r"\.dh-path\s*\{[^}]*font-family:\s*var\(--font-mono\)", dashboard_css)))
check("B12: #library-browser-current uses var(--font-mono)",
      bool(re.search(r"#library-browser-current\s*\{[^}]*font-family:\s*var\(--font-mono\)", config_css)))

# ── B5: Tokens-only colors and matching light theme-color ──
check("B5: no raw #fff7f7 outside :root token definition",
      "#fff7f7" not in dashboard_css and base_css.count("#fff7f7") == 1)
check("B5: --rp-fail uses var(--border-danger)",
      "--rp-fail:var(--border-danger)" in dashboard_css and "#b3696e" not in dashboard_css)
check("B5: no hex fallbacks in config.css or dashboard.css",
      "#b3696e" not in config_css and "#c9a227" not in dashboard_css)
check("B5: base.html light theme-color matches light --page-bg (#d8d4ca)",
      'content="#d8d4ca" media="(prefers-color-scheme: light)"' in base_html
      and "#e7e4de" not in base_html)
check("B5: prSetTheme updates meta[name=theme-color] from --page-bg",
      'meta[name="theme-color"]' in base_js and "--page-bg" in base_js)

# ── B11: Corner radii scale (16px cards, 12px sub-panels) ──
check("B11: explorer.css .card uses 16px and drops 14px mobile override",
      bool(re.search(r"\.card\{[^}]*border-radius:16px", explorer_css))
      and "border-radius:14px" not in explorer_css)
check("B11: .filter-score-card, .scoreblock, .config-card all use 12px",
      bool(re.search(r"\.filter-score-card\s*\{[^}]*border-radius:\s*12px", base_css))
      and bool(re.search(r"\.scoreblock\{[^}]*border-radius:12px", explorer_css))
      and bool(re.search(r"\.config-card\s*\{[^}]*border-radius:\s*12px", config_css)))

# ── B4: Desktop 34px uniformity and >=44px coarse/phone tap targets ──
check("B4: desktop controls align at 34px (buttons, inline selects, filter-score fields)",
      bool(re.search(r"\.btn-sm:not\(\.btn-close\)\s*\{[^}]*min-height:\s*34px", base_css))
      and bool(re.search(r"\.app-select-inline\s*\{[^}]*min-height:\s*34px", base_css))
      and "min-height: 42px;" not in base_css)
check("B4: mobile/coarse-pointer controls stay >=44px (no 26px/28px shrink)",
      "min-height: 26px" not in base_css
      and "min-height: 28px" not in base_css
      and "min-height: 44px" in base_css)

# ── B8: Dashboard SSR renders last run state, formatted timestamp, and no bar sweep ──
cfg = json.loads((ROOT / "default_config.json").read_text(encoding="utf-8"))
cfg["DISPLAY_TIME_FORMAT"] = "12h"
cfg["OUTPUT_DIR"] = str(TMP / "out")
A.save_config(cfg)

# Write a finished progress.json + log file so dashboard() renders real last run state.
progress_payload = {
    "schema": 1,
    "status": "done",
    "phase": "done",
    "mode": "debug_sim",
    "started_at": "2026-09-30T00:00:00Z",
    "message": "Simulated removing 3 movies (~12.4 GB)\nMarked: ~12.4 GB",
    "scanned": 142,
    "eligible": 37,
    "deleted": 3,
    "bytes_freed": 12_400_000_000,
    "issues": [],
}
A.progress_path().write_text(json.dumps(progress_payload), encoding="utf-8")
A.log_path().write_text("2026-09-30 00:00:04 - done\n", encoding="utf-8")

# Verify 12h and 24h last_run_time() match browser prFormatEpoch(ts, false) format (MM/DD/YYYY, H:MM AM/PM or HH:MM)
lr_12 = A._format_epoch_for_last_run(1785767820, fmt="12h")
lr_24 = A._format_epoch_for_last_run(1785767820, fmt="24h")
check("B8: 12h last_run format matches prFormatEpoch(ts, false)",
      bool(re.match(r"^\d{2}/\d{2}/\d{4}, \d{1,2}:\d{2} (AM|PM)$", lr_12 or "")), lr_12)
check("B8: 24h last_run format matches prFormatEpoch(ts, false)",
      bool(re.match(r"^\d{2}/\d{2}/\d{4}, \d{2}:\d{2}$", lr_24 or "")), lr_24)

client = A.app.test_client()
resp = client.get("/")
html = resp.get_data(as_text=True)
check("B8: Dashboard GET / returns 200", resp.status_code == 200, resp.status_code)
check("B8: SSR renders Done pill instead of Idle",
      'id="rp-pill" onclick="jumpToLogSection(\'errors\')">Done</span>' in html)
check("B8: SSR renders lead message and real stat figures",
      "Simulated removing 3 movies (~12.4 GB)" in html
      and 'id="rp-stat-scanned">142<' in html
      and 'id="rp-stat-eligible">37<' in html
      and 'id="rp-stat-deleted-label">Would delete<' in html
      and 'id="rp-stat-deleted">3<' in html
      and 'id="rp-stat-freed-label">Would free<' in html
      and 'id="rp-stat-freed">12.4 GB<' in html)
check("B8: SSR renders progress bar at 100% with data-stage=done",
      'id="rp-bar" style="width:100%" data-stage="done"' in html)
check("B8: SSR wraps last-run colon and seeds _bootProgress",
      '<span class="last-run-colon">:</span>' in html
      and "const _bootProgress =" in html)
check("B8: dashboard.js hydrates _bootProgress with instant: true",
      "renderProgress(_bootProgress, { instant: true })" in dashboard_js)

# Verify idle fallback when progress.json is absent
A.progress_path().unlink()
resp_idle = client.get("/")
html_idle = resp_idle.get_data(as_text=True)
check("B8: SSR still renders Idle cleanly when no progress.json exists",
      'id="rp-pill" onclick="jumpToLogSection(\'errors\')">Idle</span>' in html_idle
      and 'id="rp-bar" style="width:0%">' in html_idle)

if fails:
    print(f"\nFAILED ({len(fails)}): {', '.join(fails)}")
    sys.exit(1)
print("\nALL PASS")
