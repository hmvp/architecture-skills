#!/usr/bin/env python3
"""Build the functional architecture page from a model.

Usage: python3 build.py <model.json> [-o <out.html>]

Resolves the point shorthands, runs check.py's checks (a model with errors still
builds, but the exit code is 1) and writes the page; by default index.html next
to the model.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"
PLACEHOLDER = "/*MODEL*/null"


def page(model):
    # "<" never occurs outside strings in JSON; < keeps </script> and <!-- out of the script.
    data = json.dumps(model, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = TEMPLATE.read_text(encoding="utf8")
    if template.count(PLACEHOLDER) != 1:
        sys.exit(f"build: {TEMPLATE} must hold {PLACEHOLDER} exactly once")
    return template.replace(PLACEHOLDER, data)


def main():
    ap = argparse.ArgumentParser(description="Build the functional architecture page from a model.")
    ap.add_argument("model")
    ap.add_argument("-o", "--out", help="output file (default: index.html next to the model)")
    args = ap.parse_args()
    model, rep = check.run(args.model)
    out = Path(args.out) if args.out else Path(args.model).resolve().parent / "index.html"
    out.write_text(page(model), encoding="utf8")
    print(f"build: wrote {out}")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
