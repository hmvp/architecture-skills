#!/usr/bin/env python3
"""Screenshot figures of a built page with headless Chromium.

Usage: python3 shoot.py <page.html> <outdir> [spec ...]

A spec is <fig> or <fig>#<scenario>, e.g. l1, l1#tick, l0, control, l2-0, or page: the
whole page (details panel, open ends, concepts, tables), top to bottom in parts of one
window each.
Without specs: every figure once, l1#<id> for every scenario and the code view, and page.
Writes <outdir>/<fig>[-<scenario>].png, and for page <outdir>/page-1.png, page-2.png, ...

Browser: $FAD_CHROME, else the newest Playwright chrome-headless-shell in
~/.cache/ms-playwright, else chromium, chromium-browser or google-chrome on PATH.
The browser runs with this process's environment: set what it needs there
(LD_LIBRARY_PATH, FONTCONFIG_FILE) when its libraries or fonts are not installed
system-wide.
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PART = 1300  # height of the window, and of the part of the page in one page-<n>.png


def browser():
    if os.environ.get("FAD_CHROME"):
        chrome = shutil.which(os.environ["FAD_CHROME"])
        if not chrome:
            sys.exit(f"shoot: FAD_CHROME={os.environ['FAD_CHROME']} is not an executable file.")
        return chrome
    shells = sorted(
        Path.home().glob(".cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell"),
        key=lambda p: int(re.sub(r"\D", "", p.parent.parent.name.split("-")[-1]) or 0),
    )
    if shells:
        return str(shells[-1])
    for name in ("chromium", "chromium-browser", "google-chrome"):
        if shutil.which(name):
            return shutil.which(name)
    sys.exit(
        "shoot: no headless Chromium found. Set FAD_CHROME to a Chromium binary, or install one "
        "(for example: npx playwright install chromium-headless-shell)."
    )


def default_specs(page):
    """Every figure, plus level 1 with each scenario, read from the MODEL in the page."""
    text = page.read_text(encoding="utf8")
    m = re.search(r"const MODEL = (.*?);\n", text)
    model = json.loads(m.group(1)) if m and m.group(1) != "/*MODEL*/null" else {}
    specs = ["l0"] + (["control"] if model.get("control") else []) + ["l1"]
    specs += [f"l2-{n}" for n in range(len(model.get("level2") or []))]
    specs += [f"l1#{s['id']}" for s in model.get("scenarios") or []]
    return specs + (["l1#code"] if model.get("code") else []) + ["page"]


def shot(chrome, url, png, spec):
    """Screenshot one URL in a window 1800 wide and PART high; 1 when it failed."""
    cmd = [chrome, "--headless", "--no-sandbox", "--hide-scrollbars", f"--window-size=1800,{PART}",
           "--virtual-time-budget=3000", f"--screenshot={png}", url]
    png.unlink(missing_ok=True)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if r.returncode or not png.exists():
        print(f"shoot: {spec} failed:\n{r.stderr.strip()[-2000:]}", file=sys.stderr)
        return 1
    print(png)
    return 0


def page_parts(chrome, page, outdir):
    """The whole page as page-1.png, page-2.png, ...: PART high each, read top to bottom."""
    for old in outdir.glob("page*.png"):
        old.unlink()
    cmd = [chrome, "--headless", "--no-sandbox", f"--window-size=1800,{PART}", "--virtual-time-budget=3000", "--dump-dom", f"file://{page}"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    m = re.search(r'data-height="(\d+)"', r.stdout)
    if not m:
        print(f"shoot: page failed: the page did not report its height\n{r.stderr.strip()[-2000:]}", file=sys.stderr)
        return 1
    tops = range(0, int(m.group(1)), PART)
    return sum(shot(chrome, f"file://{page}?top={top}", (outdir / f"page-{n}.png").resolve(), f"page-{n}") for n, top in enumerate(tops, 1))


def main(argv):
    if len(argv) < 3:
        print((__doc__ or "").strip(), file=sys.stderr)
        return 2
    page, outdir = Path(argv[1]).resolve(), Path(argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    specs = argv[3:] or default_specs(page)
    chrome = browser()
    failed = 0
    for spec in specs:
        fig, _, scenario = spec.partition("#")
        png = (outdir / (fig + (f"-{scenario}" if scenario else "") + ".png")).resolve()
        if fig == "page":
            failed += page_parts(chrome, page, outdir)
            continue
        url = f"file://{page}?fig={fig}" + (f"#{scenario}" if scenario else "")
        failed += shot(chrome, url, png, spec)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
