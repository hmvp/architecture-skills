#!/usr/bin/env python3
"""Print every `file:line` a model cites next to the code at that line.

Usage: python3 cites.py <model.json>

For each citation: the sentence it stands in, then the cited lines of the file.
Read each pair: the checker knows the line exists, only a reader knows it says
what the sentence claims.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402


def main(argv):
    if len(argv) != 2:
        print((__doc__ or "").strip(), file=sys.stderr)
        return 2
    model = json.loads(Path(argv[1]).read_text(encoding="utf8"))
    root, repo, files = check.service_files(argv[1], str(model.get("meta", {}).get("service", "")))
    if root is None or repo is None:
        print("cites: no repository above the model holds the service directory (meta.service, a path from the repository root). "
              "For a model outside the repository, set FAD_REPO to the repository's directory", file=sys.stderr)
        return 1
    parts = {k: model.get(k) for k in ("details", "code", "scenarios", "openEnds", "tables")}
    count = 0
    for text in check.strings(parts):
        for sentence in re.split(r"(?<=[.;])\s+", text):
            for path, first, last in check.citations(text if sentence not in text else sentence):
                count += 1
                print(f"\n{path}:{first}{'-' + str(last) if last != first else ''}  |  {sentence.strip()[:240]}")
                hits = check.cited_file(root, repo, files, path)
                if not hits:
                    print("    (file not found)")
                    continue
                print(f"    {hits[0].relative_to(repo).as_posix()}" + (f"  (one of {len(hits)} files this path can mean)" if len(hits) > 1 else ""))
                lines = hits[0].read_text(encoding="utf8", errors="replace").splitlines()
                shown = range(first, last + 1) if last - first < 8 else [*range(first, first + 4), None, *range(last - 2, last + 1)]
                for n in shown:
                    if n is None:
                        print("        ...")
                    else:
                        print(f"    {n:>5}  {lines[n - 1] if n <= len(lines) else '(past the end of the file)'}")
    print(f"\ncites: {count} citations")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
