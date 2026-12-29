#!/usr/bin/env python3
"""Find the commits that can say why something in the code is as it is.

    origin.py profile [path ...]               what this history can give: messages, issues named, records
    origin.py lines   <file>:<start>[-<end>]   every commit that changed these lines, oldest first
    origin.py text    <string> [path ...]      every commit that added or removed the string
                                               (--regex: every commit that added or removed a matching line)
    origin.py removed <glob> [path ...]        files of that name that were deleted, and by which commit
    origin.py message <words> [path ...]       every commit whose message contains the words
    origin.py commit  <commit>                 one commit in full: message, issues named, files beside it

Each commit is printed with its whole message, the issues and pull requests
it names, and the other files it touched: the message says what was wanted,
the files beside it say what the change belonged to. Reads the repository
with git and writes nothing. Needs Python 3 and git.
"""

from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
from collections import Counter

ISSUE = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b|#\d+|\bhttps?://\S+")
FORMAT = "%x01%h%x09%ad%x09%an%x09%s%x02%b%x03"
CO_AUTHOR = re.compile(r"^Co-authored-by:", re.IGNORECASE)
TRAILER = re.compile(r"^(Co-authored-by|Signed-off-by|Reviewed-by|Change-Id):", re.IGNORECASE)


def git(repo: str, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", "-C", repo, "-c", "core.quotePath=false", *args],
        capture_output=True, text=True, errors="replace", check=False,
    )
    if check and result.returncode != 0:
        sys.exit(f"git {' '.join(args[:3])} failed: {result.stderr.strip()}")
    return result.stdout


def parse(log: str) -> list[dict]:
    commits = []
    for chunk in log.split("\x01")[1:]:
        header, _, rest = chunk.partition("\x02")
        body, _, tail = rest.partition("\x03")
        commit, date, author, subject = (header.split("\t", 3) + ["", "", ""])[:4]
        rows = body.strip().splitlines()
        lines = [line for line in rows if not TRAILER.match(line) and not line.startswith("#")]
        with_ = []
        for line in rows:
            name = re.sub(r"\s*<[^>]*>", "", line.split(":", 1)[1]).strip() if CO_AUTHOR.match(line) else ""
            if name and name != author and name not in with_:
                with_.append(name)
        commits.append({
            "commit": commit, "date": date, "author": author, "with": with_,
            "subject": subject, "body": "\n".join(lines).strip(), "tail": tail,
        })
    return commits


BRIEF = False


def describe(repo: str, entry: dict, beside: str | None = None, note: str = "") -> str:
    """One commit as evidence: what it says, what it names, what it touched."""
    author = entry["author"] + (" with " + ", ".join(entry["with"]) if entry["with"] else "")
    out = [f"{entry['commit']}  {entry['date']}  {author}  {note}".rstrip(), f"    {entry['subject']}"]
    if BRIEF:
        return "\n".join(out) + "\n"
    for line in entry["body"].splitlines():
        out.append(f"    | {line}")
    if not entry["body"]:
        out.append("    (no message beyond the subject)")
    named = sorted(set(ISSUE.findall(entry["subject"] + "\n" + entry["body"])))
    if named:
        out.append("    names: " + " ".join(named))
    files = git(repo, "show", "--format=", "--name-status", "-M", entry["commit"]).splitlines()
    paths = [row.split("\t")[-1] for row in files if row.strip()]
    others = [path for path in paths if path != beside]
    documents = [path for path in others if path.lower().endswith((".md", ".rst", ".adoc")) or "/adr" in path.lower()]
    shown = ", ".join(others[:8]) + (f" and {len(others) - 8} more" if len(others) > 8 else "")
    out.append(f"    {len(paths)} files" + (f"; beside it: {shown}" if others else ""))
    if documents:
        out.append("    documents in the same commit: " + ", ".join(documents[:6]))
    return "\n".join(out) + "\n"


def lines_command(repo: str, spec: str, at: str) -> str:
    match = re.fullmatch(r"(.+):(\d+)(?:-(\d+))?", spec)
    if not match:
        sys.exit("expected <file>:<start>[-<end>]")
    path, start, end = match.group(1), int(match.group(2)), int(match.group(3) or match.group(2))
    log = git(repo, "log", "--date=short", f"--format={FORMAT}", f"-L{start},{end}:{path}", at)
    commits = list(reversed(parse(log)))
    where = f"{path}:{start}-{end}" + (f" as of {at}" if at != "HEAD" else "")
    out = [
        f"{len(commits)} commits changed {where}, oldest first\n"
        "The oldest changed the lines these grew from: what it wrote there may be something else. See `wrote:`.\n"
    ]
    for entry in commits:
        # What the commit put on these lines, so that a reader sees whether it wrote this text.
        added = [row[1:].strip() for row in entry["tail"].splitlines() if row.startswith("+") and not row.startswith("+++")]
        added = [row for row in added if row][:3]
        block = describe(repo, entry, path)
        if added:
            block += "".join(f"    wrote: {row[:110]}\n" for row in added)
        out.append(block)
    # Lines that came from another file: `git log -L` stops where the file got them.
    blame = git(repo, "blame", "-w", "-M", "-C", "-C", "-C", "--line-porcelain", f"-L{start},{end}", at, "--", path)
    origins = set()
    current = ""
    for row in blame.splitlines():
        if re.match(r"^[0-9a-f]{40} ", row):
            current = row[:40]
        elif row.startswith("filename ") and row[9:] != path:
            origins.add((current, row[9:]))
    listed = [entry["commit"] for entry in commits]
    for commit, origin in sorted(origins):
        if not any(commit.startswith(short) for short in listed):
            out.append(
                f"Some of these lines were first written in {origin}, by commit {commit[:9]}, which is not listed above: "
                f"`commit {commit[:9]}` shows it; `text` on a distinctive string finds what came before.\n"
            )
    return "".join(out)


def message_command(repo: str, words: str, paths: list[str]) -> str:
    log = git(repo, "log", "--date=short", f"--format={FORMAT}", "-i", "-F", f"--grep={words}", "--", *paths)
    commits = parse(log)
    out = [f"{len(commits)} commits have {words!r} in their message, newest first\n"]
    out.extend(describe(repo, entry) for entry in commits[:25])
    if len(commits) > 25:
        out.append(f"and {len(commits) - 25} more: narrow the words or give a path\n")
    return "".join(out)


def shallow(repo: str) -> str:
    if git(repo, "rev-parse", "--is-shallow-repository", check=False).strip() == "true":
        return (
            "CAUTION: this clone is shallow. Its oldest commit looks like the origin of everything older; "
            "`git fetch --unshallow` gets the rest.\n"
        )
    return ""


RECORD = re.compile(r"(^|/)(adr|adrs|decisions|rfcs?|design)(/|$)|(^|/)(ADR|DECISIONS|ARCHITECTURE|DESIGN)[^/]*\.(md|rst|adoc)$")
COMMENT_ISSUE = (
    r"(#|//|/\*|--|<!--).*(\b[A-Z][A-Z0-9]+-[0-9]+\b|[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#[0-9]+"
    r"|(issue|issues|bug|ticket|pull|PR|see|fix|fixes|fixed|workaround for) *:? *#[0-9]+|https?://[^ ]*/(issues|pull|browse)/)"
)
NOT_CODE = [":(exclude)*.md", ":(exclude)*.rst", ":(exclude)*.json", ":(exclude)*.svg", ":(exclude)*.lock", ":(exclude)*.css"]


def profile_command(repo: str, paths: list[str]) -> str:
    """What this history can give a reader who looks for reasons."""
    log = git(repo, "log", "--date=short", f"--format={FORMAT}%P", "--", *paths)
    commits = parse(log)
    if not commits:
        return "no commits\n"
    merges = [entry for entry in commits if len(entry["tail"].split()) > 1]
    plain = [entry for entry in commits if len(entry["tail"].split()) <= 1]
    with_body = [entry for entry in plain if len(entry["body"]) >= 40]
    naming = [entry for entry in plain if ISSUE.search(entry["subject"] + "\n" + entry["body"])]
    squash = [entry for entry in plain if re.search(r"\(#\d+\)\s*$", entry["subject"])]
    authors = Counter(entry["author"] for entry in plain)

    def share(part: list) -> str:
        return f"{len(part)} of {len(plain)} ({100 * len(part) // max(len(plain), 1)}%)"

    dates = [entry["date"] for entry in commits]
    head = git(repo, "rev-parse", "--short", "HEAD").strip()
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    out = [
        f"{len(commits)} commits, {min(dates)} to {max(dates)}, {len(authors)} authors; "
        f"{len(merges)} are merges. At {head} on {branch}.\n",
        f"  a message beyond the subject (40 characters or more): {share(with_body)}\n",
        f"  names an issue, a pull request or a link: {share(naming)}\n",
        f"  subject ends in a pull request number, as a squash merge writes it: {share(squash)}\n",
        "  most commits by: " + ", ".join(f"{name} ({count})" for name, count in authors.most_common(5)) + "\n",
        f"  names a co-author: {share([entry for entry in plain if entry['with']])}\n",
    ]
    tracked = git(repo, "ls-files", "--", *paths).splitlines()
    tracked_set = set(tracked)
    documents = [path for path in tracked if path.lower().endswith((".md", ".rst", ".adoc"))]
    records = [path for path in documents if RECORD.search(path)]
    out.append(f"  documents that record decisions by their name or place: {len(records)}\n")
    out.extend(f"    {path}\n" for path in records[:20])
    if len(records) > 20:
        out.append(f"    and {len(records) - 20} more\n")
    if paths:
        outside = [
            path for path in git(repo, "ls-files").splitlines()
            if path not in tracked_set and RECORD.search(path) and path.lower().endswith((".md", ".rst", ".adoc"))
        ]
        if outside:
            out.append(f"  and outside these paths, which may hold for them too: {len(outside)}\n")
            out.extend(f"    {path}\n" for path in outside[:12])
    others = sorted((path for path in documents if path not in records), key=lambda path: (path.count("/"), path))
    out.append(f"  other documents, where rules and reasons may be written: {len(others)}\n")
    out.extend(f"    {path}\n" for path in others[:20])
    if len(others) > 20:
        out.append(f"    and {len(others) - 20} more, deeper in the tree\n")
    pointers = git(repo, "grep", "-I", "-n", "-E", "-e", COMMENT_ISSUE, "--", *(paths or ["."]), *NOT_CODE, check=False).splitlines()
    pointers = [row for row in pointers if len(row) < 300]  # a longer line is minified or generated
    out.append(f"  comments in code that name an issue or a pull request: {len(pointers)}\n")
    out.extend(f"    {row[:150]}\n" for row in pointers[:10])
    if len(pointers) > 10:
        out.append(f"    and {len(pointers) - 10} more\n")
    if len(with_body) * 3 < len(plain):
        out.append("NOTE: most commits say what changed in a subject only. Expect few recorded reasons.\n")
    return "".join(out)


def text_command(repo: str, text: str, paths: list[str], regex: bool = False) -> str:
    log = git(repo, "log", "--date=short", f"--format={FORMAT}", "--reverse", "-G" if regex else "-S", text, "--", *paths)
    commits = parse(log)
    what = f"added or removed a line matching {text!r}" if regex else f"changed how often {text!r} occurs"
    out = [f"{len(commits)} commits {what}, oldest first\n"]
    if not commits and not regex:
        out.append(
            "None: the string may have been edited in place or written otherwise. Try a shorter string, or --regex; "
            "for words of a commit message, `message`.\n"
        )

    if paths:
        out.append(
            "Only commits that touched these paths are searched: code that was moved in from elsewhere has its "
            "earlier commits outside them. Search without a path to get behind a move.\n"
        )

    def count(commit: str, files: list[str]) -> int:
        found = git(repo, "grep", "-c", "-E" if regex else "-F", "-e", text, commit, "--", *files, check=False)
        return sum(int(row.rsplit(":", 1)[1]) for row in found.splitlines() if row.rsplit(":", 1)[-1].isdigit())

    for entry in commits[:25]:
        # Counted in the files the commit changed, under their old and their new names: the rest did not change.
        status = git(repo, "show", "--format=", "--name-status", "-M", entry["commit"]).splitlines()
        files = sorted({name for row in status for name in row.split("\t")[1:]})
        after = count(entry["commit"], files)
        parent = git(repo, "rev-parse", "--verify", "-q", entry["commit"] + "^", check=False)
        before = count(entry["commit"] + "^", files) if parent else 0
        note = f"({before} -> {after} occurrences)"
        out.append(describe(repo, entry, None, note))
    if len(commits) > 25:
        out.append(f"and {len(commits) - 25} more: narrow the string or give a path\n")
    return "".join(out)


def removed_command(repo: str, pattern: str, paths: list[str]) -> str:
    log = git(repo, "log", "--date=short", f"--format={FORMAT}", "--diff-filter=D", "--name-only", "--", *paths)
    out = []
    for entry in parse(log):
        gone = [
            path for path in entry["tail"].split()
            if fnmatch.fnmatch(path, pattern) or fnmatch.fnmatch(path.rsplit("/", 1)[-1], pattern)
        ]
        if gone:
            shown = ", ".join(gone[:5]) + (f" and {len(gone) - 5} more" if len(gone) > 5 else "")
            out.append(describe(repo, entry, None, f"(deleted {shown})"))
    more = f"and {len(out) - 40} more: narrow the glob or give a path\n" if len(out) > 40 else ""
    return f"{len(out)} commits deleted a file matching {pattern}, newest first\n" + "".join(out[:40]) + more


def main() -> None:
    top = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    top.add_argument("--repo", default=".", help="the repository (default: the current directory)")
    top.add_argument("--brief", action="store_true", help="one line and the subject per commit, to choose which to read in full")
    commands = top.add_subparsers(dest="command", required=True)
    lines = commands.add_parser("lines", help="the commits that changed a range of lines")
    lines.add_argument("spec", metavar="<file>:<start>[-<end>]")
    lines.add_argument("--at", default="HEAD", metavar="COMMIT",
                       help="the file and its line numbers as of this commit (default: HEAD)")
    message = commands.add_parser("message", help="the commits whose message contains some words")
    message.add_argument("words")
    message.add_argument("paths", nargs="*")
    text = commands.add_parser("text", help="the commits that added or removed a string")
    text.add_argument("text")
    text.add_argument("--regex", action="store_true",
                      help="take the text as a regular expression and list every commit that added or removed a matching line")
    text.add_argument("paths", nargs="*")
    removed = commands.add_parser("removed", help="deleted files of a name, and the commits that deleted them")
    removed.add_argument("pattern", metavar="<glob>")
    removed.add_argument("paths", nargs="*")
    commit = commands.add_parser("commit", help="one commit in full")
    commit.add_argument("commit")
    profile = commands.add_parser("profile", help="what this history can give")
    profile.add_argument("paths", nargs="*")
    args = top.parse_args()
    global BRIEF
    BRIEF = args.brief
    sys.stdout.write(shallow(args.repo))
    if args.command == "profile":
        sys.stdout.write(profile_command(args.repo, args.paths))
    elif args.command == "lines":
        sys.stdout.write(lines_command(args.repo, args.spec, args.at))
    elif args.command == "message":
        sys.stdout.write(message_command(args.repo, args.words, args.paths))
    elif args.command == "text":
        sys.stdout.write(text_command(args.repo, args.text, args.paths, args.regex))
    elif args.command == "removed":
        sys.stdout.write(removed_command(args.repo, args.pattern, args.paths))
    else:
        log = git(args.repo, "log", "-1", "--date=short", f"--format={FORMAT}", args.commit)
        sys.stdout.write(describe(args.repo, parse(log)[0]))


if __name__ == "__main__":
    main()
