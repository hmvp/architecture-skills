#!/usr/bin/env python3
"""Which module depends on which: the graph of imports between groups of files.

    deps.py scan  [options] [path ...]   the tables to start a review from
    deps.py edges --from SCAN.json A [B] the imports behind one row, with file:line
    deps.py cycle --from SCAN.json A     every dependency inside the cycle that A is in

Reads the files git tracks under the paths and finds what each imports from
the others: Rust (`use`, `crate::` and workspace-crate paths), Python
(`import`, read with `ast`) and TypeScript, JavaScript and Vue (`import`,
`export from`, `require`). Edges from another tool come in with `--edges`.
A *group* is what the review treats as one module: a file's directory, cut to
`--depth` path components, or the name a `--groups` file gives it. Writes
nothing but what `--json` names. Needs Python 3 and git.
"""

from __future__ import annotations

import argparse
import ast
import bisect
import fnmatch
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

TEST_DIRS = {"test", "tests", "__tests__", "e2e", "benches", "examples"}
FACADES = {"index", "__init__", "mod", "lib"}
JS_SUFFIXES = (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs", ".vue")
JS_RESOLVE = (".ts", ".tsx", ".mts", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".json", ".d.ts")


def git(repo: str, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", repo, "-c", "core.quotePath=false", *args],
        capture_output=True, text=True, errors="replace", check=False,
    )
    if result.returncode != 0:
        sys.exit(f"git {' '.join(args[:3])} failed: {result.stderr.strip()}")
    return result.stdout


def is_test(path: str) -> bool:
    parts = path.lower().split("/")
    name = parts[-1]
    stem = name.split(".")[0]
    return bool(
        TEST_DIRS & set(parts[:-1])
        or stem.startswith("test_") or stem.endswith(("_test", "_tests")) or stem == "conftest"
        or ".test." in name or ".spec." in name
    )


class Grouping:
    """Which group a file belongs to."""

    def __init__(self, depth: int | None, rules_file: str | None):
        self.depth = depth
        self.rules: list[tuple[str, str]] = []
        if rules_file:
            with open(rules_file, encoding="utf-8") as handle:
                for number, line in enumerate(handle, 1):
                    line = line.split("#", 1)[0].strip()
                    if not line:
                        continue
                    fields = line.split(None, 1)
                    if len(fields) != 2:
                        sys.exit(f"{rules_file}:{number}: expected `<glob> <group name>`")
                    self.rules.append((fields[0], fields[1].strip()))

    def of(self, path: str) -> str:
        if self.depth == 0:
            return path
        for pattern, name in self.rules:
            if fnmatch.fnmatch(path, pattern) or path.startswith(pattern.rstrip("/") + "/"):
                return name
        parts = path.split("/")[:-1]
        if self.depth is not None:
            parts = parts[: self.depth]
        return "/".join(parts) or "."


class Source:
    """The files in scope and their text."""

    def __init__(self, repo: str, files: list[str]):
        self.repo = repo
        self.files = files
        self.set = set(files)
        self._text: dict[str, str] = {}
        self.dirs: dict[str, set[str]] = defaultdict(set)
        for path in files:
            self.dirs[os.path.dirname(path)].add(os.path.basename(path))

    def text(self, path: str) -> str:
        if path not in self._text:
            try:
                with open(os.path.join(self.repo, path), encoding="utf-8", errors="replace") as handle:
                    self._text[path] = handle.read()
            except OSError:
                self._text[path] = ""
        return self._text[path]


class Edges:
    """File-to-file imports, each with where it is written."""

    def __init__(self):
        self.found: dict[tuple[str, str], list[dict]] = defaultdict(list)
        self.unresolved: list[tuple[str, int, str]] = []
        self.computed: list[tuple[str, int, str]] = []  # imports by a name worked out at run time
        self.unparsed: list[str] = []

    def add(self, source: str, target: str, line: int, text: str, kind: str = "") -> None:
        if source == target:
            return
        text = " ".join(text.split())[:140]
        for place in self.found.get((source, target), ()):
            if place["line"] == line:
                # One statement that imports several names: keep them all.
                if text not in place["text"] and len(place["text"]) < 300:
                    place["text"] += "; " + text
                return
        self.found[(source, target)].append({"line": line, "text": text, "kind": kind})


def line_of(offsets: list[int], position: int) -> int:
    return bisect.bisect_right(offsets, position)


def line_offsets(text: str) -> list[int]:
    return [0] + [match.end() for match in re.finditer("\n", text)]


# ---------------------------------------------------------------- Rust

RUST_COMMENT = re.compile(r"//[^\n]*|/\*.*?\*/|\"(?:\\.|[^\"\\])*\"", re.DOTALL)  # and string literals
RUST_INLINE_MOD = re.compile(r"\bmod\s+([A-Za-z_]\w*)\s*\{")
RUST_TEST_ITEM = re.compile(r"#\[cfg\(test\)\]\s*(?:#\[[^\]]*\]\s*)*(?:pub(?:\s*\([^)]*\))?\s+)?(mod\s+([A-Za-z_]\w*)\s*([;{])|use\b[^;]*;|fn\b|impl\b)")
RUST_USE = re.compile(r"\b(pub(?:\s*\([^)]*\))?\s+)?use\s+([^;{}]*(?:\{[^;]*\})?[^;]*);")
RUST_PATH = re.compile(r"(?<![\w:])([A-Za-z_]\w*(?:::[A-Za-z_]\w*)+)")
DOT_USES = re.compile(r'^\s*"([^"]+)"\s*->\s*"([^"]+)"\s*\[label="uses"', re.MULTILINE)
RUST_ITEM = r"\b(?:fn|struct|enum|trait|type|const|static|union|mod)\s+{name}\b|macro_rules!\s+{name}\b"


def blank(match: re.Match) -> str:
    return re.sub(r"[^\n]", " ", match.group(0))


def expand_use(tree: str) -> list[list[str]]:
    """Every path a `use` tree names, as lists of segments; a glob ends in `*`."""
    tree = tree.strip()
    if "{" not in tree:
        path = re.split(r"\s+as\s+", tree)[0].strip()
        return [[segment.strip() for segment in path.split("::") if segment.strip()]] if path else []
    start = tree.index("{")
    depth = 0
    end = start
    for end in range(start, len(tree)):
        depth += tree[end] == "{"
        depth -= tree[end] == "}"
        if depth == 0:
            break
    prefix = [segment.strip() for segment in tree[:start].split("::") if segment.strip()]
    parts, depth, current = [], 0, ""
    for char in tree[start + 1 : end]:
        depth += char == "{"
        depth -= char == "}"
        if char == "," and depth == 0:
            parts.append(current)
            current = ""
        else:
            current += char
    parts.append(current)
    out = []
    for part in parts:
        for path in expand_use(part):
            out.append(prefix + [segment for segment in path if segment != "self"])
    return out


class Rust:
    def __init__(self, source: Source, edges: Edges):
        self.source = source
        self.edges = edges
        self.packages: dict[str, str] = {}  # directory -> crate identifier
        for path in source.files:
            if os.path.basename(path) == "Cargo.toml":
                section = re.search(r"^\[package\](.*?)(?=^\[|\Z)", source.text(path), re.DOTALL | re.MULTILINE)
                name = re.search(r'^\s*name\s*=\s*"([^"]+)"', section.group(1), re.MULTILINE) if section else None
                if name:
                    self.packages[os.path.dirname(path)] = name.group(1).replace("-", "_")
        self.by_name = {name: directory for directory, name in self.packages.items()}
        self.modules: dict[tuple[str, tuple], str] = {}
        self.where: dict[str, tuple[str, tuple]] = {}
        for path in source.files:
            if not path.endswith(".rs"):
                continue
            package = self.package_of(path)
            if package is None:
                continue
            relative = path[len(package) + 1 :] if package else path
            if not relative.startswith("src/"):
                self.where[path] = (package, ("<outside src>", relative))
                continue
            segments = relative[4:-3].split("/")
            if segments[-1] == "mod" or relative in ("src/lib.rs", "src/main.rs"):
                segments = segments[:-1]
            key = (package, tuple(segments))
            if key not in self.modules or relative == "src/lib.rs":
                self.modules[key] = path
            self.where[path] = key
        self._clean: dict[str, str] = {}
        self._exports: dict[str, tuple[dict, list]] = {}
        self._inline: dict[str, list[tuple[int, int, str]]] = {}
        self._tests: dict[str, list[tuple[int, int]]] = {}
        self.test_files: set[str] = set()

    def package_of(self, path: str) -> str | None:
        directory = os.path.dirname(path)
        while True:
            if directory in self.packages:
                return directory
            if not directory:
                return None
            directory = os.path.dirname(directory)

    def clean(self, path: str) -> str:
        if path not in self._clean:
            self._clean[path] = RUST_COMMENT.sub(blank, self.source.text(path))
        return self._clean[path]

    def inline(self, path: str) -> list[tuple[int, int, str]]:
        """The `mod name { ... }` blocks written inside a file, as (start, end, name)."""
        if path not in self._inline:
            text = self.clean(path)
            spans = []
            for match in RUST_INLINE_MOD.finditer(text):
                depth, end = 0, match.end() - 1
                while end < len(text):
                    depth += text[end] == "{"
                    depth -= text[end] == "}"
                    if depth == 0:
                        break
                    end += 1
                spans.append((match.start(), end, match.group(1)))
            self._inline[path] = spans
        return self._inline[path]

    def test_spans(self, path: str) -> list[tuple[int, int]]:
        """The parts of a file that are compiled only for tests: what `#[cfg(test)]` stands on."""
        if path not in self._tests:
            text = self.clean(path)
            spans = []
            for match in RUST_TEST_ITEM.finditer(text):
                if match.group(3) == ";":  # `#[cfg(test)] mod name;`: the file it loads is test code
                    package, here = self.where[path]
                    target = self.modules.get((package, here + (match.group(2),)))
                    if target:
                        self.test_files.add(target)
                    continue
                end = match.end()
                if not match.group(0).rstrip().endswith(";"):
                    start = text.find("{", match.end() - 1)
                    depth, end = 0, max(start, 0)
                    while start >= 0 and end < len(text):
                        depth += text[end] == "{"
                        depth -= text[end] == "}"
                        if depth == 0:
                            break
                        end += 1
                spans.append((match.start(), end))
            self._tests[path] = spans
        return self._tests[path]

    def absolute(self, path: str, segments: list[str], position: int = -1) -> tuple[str, list[str]] | None:
        """A path as written at `position` in `path`, as (package, segments from the crate root)."""
        package, here = self.where[path]
        if position >= 0:
            here = here + tuple(name for start, end, name in self.inline(path) if start < position <= end)
        inside = here[0:1] != ("<outside src>",)
        first = segments[0]
        if first == "crate" and inside:
            return package, segments[1:]
        if first in ("self", "super") and inside:
            base = list(here)
            rest = segments
            while rest and rest[0] in ("self", "super"):
                if rest[0] == "super":
                    base = base[:-1]
                rest = rest[1:]
            return package, base + rest
        if first in self.by_name:
            return self.by_name[first], segments[1:]
        if inside and (package, here + (first,)) in self.modules:
            return package, list(here) + segments
        return None

    def exports(self, path: str) -> tuple[dict, list]:
        """What a module file brings into its scope with `use`: names to paths, and the modules it takes whole."""
        if path not in self._exports:
            named, globs = {}, []
            # Also a `use` without `pub`: a module's descendants can name what it imports.
            for match in RUST_USE.finditer(self.clean(path)):
                for segments in expand_use(match.group(2)):
                    if not segments:
                        continue
                    if segments[-1] == "*":
                        globs.append(segments[:-1])
                    else:
                        named[segments[-1]] = segments
            self._exports[path] = (named, globs)
        return self._exports[path]

    def resolve(self, package: str, segments: list[str], depth: int = 0) -> str | None:
        for cut in range(len(segments), -1, -1):
            target = self.modules.get((package, tuple(segments[:cut])))
            if target is None:
                continue
            rest = segments[cut:]
            if not rest or rest[0] == "*" or depth > 4:
                return target
            named, globs = self.exports(target)
            if rest[0] in named and named[rest[0]] != segments:
                place = self.absolute(target, named[rest[0]])
                if place:
                    return self.resolve(place[0], place[1] + rest[1:], depth + 1) or target
            for glob in globs:
                place = self.absolute(target, glob)
                if not place:
                    continue
                module = self.resolve(place[0], place[1], depth + 1)
                if module and module != target and re.search(
                    RUST_ITEM.format(name=re.escape(rest[0])), self.clean(module)
                ):
                    return self.resolve(place[0], place[1] + rest, depth + 1) or module
            return target
        return None

    def read_dot(self, name: str) -> int:
        """Add the "uses" edges of a graph that `cargo modules dependencies` wrote; returns how many it placed."""
        placed = 0
        with open(name, encoding="utf-8") as handle:
            for match in DOT_USES.finditer(handle.read()):
                ends = []
                for node in match.groups():
                    segments = node.split("::")
                    package = self.by_name.get(segments[0])
                    ends.append(self.resolve(package, segments[1:]) if package is not None else None)
                if ends[0] and ends[1] and ends[0] != ends[1]:
                    self.edges.add(ends[0], ends[1], 0, f"cargo-modules: {match.group(1)} uses {match.group(2)}")
                    placed += 1
        return placed

    def scan(self) -> None:
        for path in self.where:
            self.test_spans(path)  # finds the files that `#[cfg(test)] mod name;` loads
        for path in self.where:
            text = self.clean(path)
            offsets = line_offsets(text)
            seen = []
            for match in RUST_USE.finditer(text):
                kind = "re-export" if match.group(1) else ""
                for segments in expand_use(match.group(2)):
                    seen.append((match.start(), segments, "use " + "::".join(segments), kind))
            for match in RUST_PATH.finditer(text):
                seen.append((match.start(), match.group(1).split("::"), match.group(1), ""))
            for position, segments, written, kind in seen:
                if not segments:
                    continue
                place = self.absolute(path, segments, position)
                if place is None:
                    continue
                target = self.resolve(place[0], place[1])
                if target:
                    if path in self.test_files or any(start <= position <= end for start, end in self.test_spans(path)):
                        kind = "test-only"
                    self.edges.add(path, target, line_of(offsets, position), written, kind)


# ---------------------------------------------------------------- Python


PY_LAZY = re.compile(r"(?m)^([ \t]*)lazy[ \t]+(?=(?:import|from)\b)")


class Python:
    def __init__(self, source: Source, edges: Edges):
        self.source = source
        self.edges = edges
        self.names: dict[str, list[str]] = defaultdict(list)
        self.module: dict[str, str] = {}
        for path in source.files:
            if not path.endswith(".py"):
                continue
            directory, name = os.path.split(path)
            parts = [] if name == "__init__.py" else [name[:-3]]
            while "__init__.py" in source.dirs.get(directory, ()):
                directory, package = os.path.split(directory)
                parts.insert(0, package)
            dotted = ".".join(parts)
            if dotted:
                self.names[dotted].append(path)
                self.module[path] = dotted
        self.tops = {name.split(".")[0] for name in self.names}
        self.projects = {
            os.path.dirname(path) for path in source.files
            if os.path.basename(path) in ("pyproject.toml", "setup.py", "setup.cfg")
        }

    def project_of(self, path: str) -> str:
        directory = os.path.dirname(path)
        while directory and directory not in self.projects:
            directory = os.path.dirname(directory)
        return directory

    def pick(self, parts: list[str], importer: str) -> str | None:
        project = self.project_of(importer)
        # As Python would find it from the importer's own project, with or without `__init__.py`.
        for root in (project, os.path.join(project, "src"), os.path.dirname(importer)):
            base = os.path.normpath(os.path.join(root, *parts))
            for candidate in (base + ".py", os.path.join(base, "__init__.py")):
                if candidate in self.source.set:
                    return candidate
        found = self.names.get(".".join(parts), [])
        # A test package is importable only inside its own project.
        if parts[0] in TEST_DIRS or parts[0] == "conftest":
            found = [path for path in found if self.project_of(path) == project]
        if not found:
            return None
        return max(found, key=lambda path: len(os.path.commonprefix([path, importer])))

    def resolve(self, dotted: str, importer: str, names: int = 0) -> str | None:
        """The file a dotted name is; its last `names` parts may be names inside a module."""
        parts = dotted.split(".")
        if parts[0] in sys.stdlib_module_names and len(parts) == 1:
            return None
        for cut in range(len(parts), max(len(parts) - names, 1) - 1, -1):
            target = self.pick(parts[:cut], importer)
            if target:
                return target
        return None

    def scan(self) -> None:
        for path, dotted in self.module.items():
            # `lazy import` (Python 3.15) is read as an import, also by an older Python.
            self.lazy = {
                text.count("\n", 0, match.start()) + 1
                for text in [self.source.text(path)]
                for match in PY_LAZY.finditer(text)
            }
            text = PY_LAZY.sub(r"\1", self.source.text(path))
            try:
                tree = ast.parse(text)
            except (SyntaxError, ValueError):
                self.edges.unparsed.append(path)
                continue
            package = dotted.split(".")
            if not path.endswith("/__init__.py") and path != "__init__.py":
                package = package[:-1]
            self.walk(tree, "", path, package)

    def walk(self, node: ast.AST, kind: str, path: str, package: list[str]) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.Import):
                for alias in child.names:
                    self.record(alias.name, child, kind, path, names=0)
            elif isinstance(child, ast.ImportFrom):
                if child.level:
                    base = package[: len(package) - (child.level - 1)] if child.level > 1 else package
                    prefix = ".".join(base + ([child.module] if child.module else []))
                else:
                    prefix = child.module or ""
                for alias in child.names:
                    self.record(f"{prefix}.{alias.name}" if prefix else alias.name, child, kind, path, bool(child.level))
                self.dynamic(child, path)
            elif isinstance(child, ast.Call):
                self.dynamic(child, path)
                self.walk(child, kind, path, package)
            elif isinstance(child, ast.If) and "TYPE_CHECKING" in ast.unparse(child.test):
                for part in child.body:
                    self.walk(ast.Module(body=[part], type_ignores=[]), "type-only", path, package)
                for part in child.orelse:
                    self.walk(ast.Module(body=[part], type_ignores=[]), kind, path, package)
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.walk(child, kind or "deferred", path, package)
            else:
                self.walk(child, kind, path, package)

    def dynamic(self, node: ast.AST, path: str) -> None:
        if isinstance(node, ast.Call):
            name = ast.unparse(node.func)
            if name in ("importlib.import_module", "import_module", "__import__"):
                self.edges.computed.append((path, node.lineno, ast.unparse(node)[:100]))

    def record(self, dotted: str, node: ast.AST, kind: str, path: str, relative: bool = False, names: int = 1) -> None:
        target = self.resolve(dotted, path, names)
        written = ast.unparse(node)
        if node.lineno in self.lazy:
            kind = kind or "deferred"
        if target:
            self.edges.add(path, target, node.lineno, written, kind)
        elif relative or dotted.split(".")[0] in self.tops:
            self.edges.unresolved.append((path, node.lineno, written))


# ---------------------------------------------------------------- TypeScript, JavaScript, Vue

JS_IMPORT = re.compile(
    r"""(?m)^[ \t]*(?:import|export)\s+(type\s+)?[^'";]*?\bfrom\s*['"]([^'"]+)['"]"""
    r"""|^[ \t]*import\s*['"]([^'"]+)['"]"""
    r"""|\bimport\(\s*['"]([^'"]+)['"]\s*\)"""
    r"""|\brequire\(\s*['"]([^'"]+)['"]\s*\)"""
)


JS_COMPUTED = re.compile(r"import\.meta\.glob(?:Eager)?\([^)]*\)|\brequire\.context\([^)]*\)|\bimport\(\s*[^'\")\s]")


class JavaScript:
    def __init__(self, source: Source, edges: Edges):
        self.source = source
        self.edges = edges
        self.mine = [path for path in source.files if path.endswith(JS_SUFFIXES) and not path.endswith(".d.ts")]
        self.packages: dict[str, str] = {}
        for path in source.files:
            if os.path.basename(path) == "package.json":
                try:
                    name = json.loads(source.text(path)).get("name")
                except (ValueError, AttributeError):
                    name = None
                if name:
                    self.packages[name] = os.path.dirname(path)
        self._aliases: dict[str, list[tuple[str, str]]] = {}

    def aliases(self, directory: str) -> list[tuple[str, str]]:
        """The `paths` of the nearest tsconfig or jsconfig, as (prefix, directory) pairs."""
        if directory in self._aliases:
            return self._aliases[directory]
        found: list[tuple[str, str]] = []
        for name in ("tsconfig.json", "tsconfig.app.json", "jsconfig.json"):
            if name not in self.source.dirs.get(directory, ()):
                continue
            raw = self.source.text(os.path.join(directory, name))
            raw = re.sub(r"^\s*//[^\n]*|/\*.*?\*/", "", raw, flags=re.DOTALL | re.MULTILINE)
            raw = re.sub(r",(\s*[}\]])", r"\1", raw)
            try:
                options = json.loads(raw).get("compilerOptions", {})
            except (ValueError, AttributeError):
                continue
            base = os.path.normpath(os.path.join(directory, options.get("baseUrl", ".")))
            for pattern, targets in (options.get("paths") or {}).items():
                if targets:
                    found.append((pattern.rstrip("*"), os.path.normpath(os.path.join(base, targets[0].rstrip("*")))))
        if not found and directory:
            found = self.aliases(os.path.dirname(directory))
        self._aliases[directory] = found
        return found

    def file_at(self, base: str) -> str | None:
        base = os.path.normpath(base)
        if base.startswith(".."):
            return None
        directory, name = os.path.split(base)
        names = self.source.dirs.get(directory, ())
        if name in names:
            return base
        for suffix in JS_RESOLVE:
            if name + suffix in names:
                return base + suffix
        stem = re.sub(r"\.(js|mjs|cjs|jsx)$", "", name)
        if stem != name:
            for suffix in (".ts", ".tsx", ".mts"):
                if stem + suffix in names:
                    return os.path.join(directory, stem + suffix)
        inside = self.source.dirs.get(base, ())
        for suffix in JS_RESOLVE:
            if "index" + suffix in inside:
                return os.path.join(base, "index" + suffix)
        return None

    def resolve(self, spec: str, importer: str) -> tuple[str | None, bool]:
        """The file an import names, and whether it names something of this repository."""
        spec = spec.split("?")[0]
        directory = os.path.dirname(importer)
        if spec.startswith("."):
            return self.file_at(os.path.join(directory, spec)), True
        for prefix, target in sorted(self.aliases(directory), key=lambda pair: -len(pair[0])):
            if prefix and spec.startswith(prefix):
                return self.file_at(os.path.join(target, spec[len(prefix) :])), True
        if spec.startswith(("@/", "~/")):
            here = directory
            while True:
                if "src" in {os.path.basename(d) for d in self.source.dirs if os.path.dirname(d) == here}:
                    return self.file_at(os.path.join(here, "src", spec[2:])), True
                if not here:
                    return None, True
                here = os.path.dirname(here)
        for name, target in self.packages.items():
            if spec == name or spec.startswith(name + "/"):
                rest = spec[len(name) + 1 :]
                found = self.file_at(os.path.join(target, rest)) or self.file_at(os.path.join(target, "src", rest))
                return found, True
        return None, False

    def scan(self) -> None:
        for path in self.mine:
            text = self.source.text(path)
            offsets = line_offsets(text)
            for match in JS_COMPUTED.finditer(text):
                self.edges.computed.append((path, line_of(offsets, match.start()), " ".join(match.group(0).split())[:100]))
            for match in JS_IMPORT.finditer(text):
                type_only, from_spec, bare, dynamic, required = match.groups()
                spec = from_spec or bare or dynamic or required
                kind = "type-only" if type_only else "deferred" if dynamic else ""
                target, internal = self.resolve(spec, path)
                line = line_of(offsets, match.start() + len(match.group(0)) - len(match.group(0).lstrip()))
                if target:
                    self.edges.add(path, target, line, match.group(0), kind)
                elif internal:
                    self.edges.unresolved.append((path, line, " ".join(match.group(0).split())[:140]))


# ---------------------------------------------------------------- the graph


def read_edges_file(name: str, source: Source, edges: Edges) -> None:
    """`from to` per line, both paths from the repository root; `#` starts a comment."""
    with open(name, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            fields = line.split("#", 1)[0].split()
            if not fields:
                continue
            if len(fields) != 2:
                sys.exit(f"{name}:{number}: expected `<from> <to>`")
            if fields[0] in source.set and fields[1] in source.set:
                edges.add(fields[0], fields[1], 0, f"{name}:{number}")
            else:
                edges.unresolved.append((name, number, line.strip()))


def components(nodes: list[str], out: dict[str, set[str]]) -> list[list[str]]:
    """Strongly connected components of more than one node (Tarjan, without recursion)."""
    index: dict[str, int] = {}
    low: dict[str, int] = {}
    on_stack: set[str] = set()
    stack: list[str] = []
    found = []
    counter = 0
    for root in nodes:
        if root in index:
            continue
        work = [(root, iter(sorted(out.get(root, ()))))]
        index[root] = low[root] = counter
        counter += 1
        stack.append(root)
        on_stack.add(root)
        while work:
            node, successors = work[-1]
            advanced = False
            for successor in successors:
                if successor not in index:
                    index[successor] = low[successor] = counter
                    counter += 1
                    stack.append(successor)
                    on_stack.add(successor)
                    work.append((successor, iter(sorted(out.get(successor, ())))))
                    advanced = True
                    break
                if successor in on_stack:
                    low[node] = min(low[node], index[successor])
            if advanced:
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[node])
            if low[node] == index[node]:
                component = []
                while True:
                    member = stack.pop()
                    on_stack.discard(member)
                    component.append(member)
                    if member == node:
                        break
                if len(component) > 1:
                    found.append(sorted(component))
    return sorted(found, key=lambda c: (-len(c), c))


def breakers(cycle: list[str], out: dict[str, set[str]], limit: int = 15) -> list[dict]:
    """For the members with most dependencies inside a cycle: how large a cycle is left without each."""
    inside = set(cycle)
    degree = Counter()
    for node in cycle:
        for target in out.get(node, ()):
            if target in inside:
                degree[node] += 1
                degree[target] += 1
    found = []
    for member, _ in degree.most_common(limit):
        rest = [node for node in cycle if node != member]
        pruned = {node: {t for t in out.get(node, ()) if t in inside and t != member} for node in rest}
        left = components(rest, pruned)
        found.append({"without": member, "largest_left": len(left[0]) if left else 0})
    return sorted(found, key=lambda row: (row["largest_left"], row["without"]))


def levels(nodes: list[str], out: dict[str, set[str]], cycles: list[list[str]]) -> list[list[str]]:
    """Levels from the bottom: level 0 depends on nothing in scope. A cycle stands on one level."""
    home = {node: node for node in nodes}
    for cycle in cycles:
        for member in cycle:
            home[member] = cycle[0]
    below: dict[str, set[str]] = defaultdict(set)
    for node in nodes:
        for target in out.get(node, ()):
            if home[target] != home[node]:
                below[home[node]].add(home[target])
    height: dict[str, int] = {}

    def measure(start: str) -> None:
        work = [start]
        while work:
            node = work[-1]
            waiting = [target for target in below[node] if target not in height]
            if waiting:
                work.extend(waiting)
                continue
            height[node] = 1 + max((height[target] for target in below[node]), default=-1)
            work.pop()

    for node in set(home.values()):
        if node not in height:
            measure(node)
    result: dict[int, list[str]] = defaultdict(list)
    for node in nodes:
        result[height[home[node]]].append(node)
    return [sorted(result[level]) for level in sorted(result)]


def read_layers(name: str) -> list[list[list[str]]]:
    """Layers from the top down, one per line. Groups separated by spaces may depend on
    each other; a `|` separates parts of the layer that may not."""
    layers = []
    with open(name, encoding="utf-8") as handle:
        for line in handle:
            parts = [part.split() for part in line.split("#", 1)[0].split("|")]
            if any(parts):
                layers.append([part for part in parts if part])
    return layers


def layer_of(group: str, layers: list[list[list[str]]]) -> tuple[int, int] | None:
    """The layer a group is in, and which part of that layer."""
    for number, parts in enumerate(layers):
        for part, names in enumerate(parts):
            if any(fnmatch.fnmatch(group, pattern) for pattern in names):
                return number, part
    return None


def analyse(args: argparse.Namespace) -> dict:
    # Every tracked file is read, so that a manifest outside the paths is still found;
    # the paths limit which files, and so which dependencies, are reported.
    prefixes = [path.rstrip("/") for path in args.paths if path.rstrip("/") not in ("", ".")]

    def in_scope(path: str) -> bool:
        return not prefixes or any(path == prefix or path.startswith(prefix + "/") for prefix in prefixes)

    wanted = []
    for path in git(args.repo, "ls-files").splitlines():
        name = path.rsplit("/", 1)[-1]
        if any(fnmatch.fnmatch(path, p) or fnmatch.fnmatch(name, p) for p in args.exclude):
            continue
        if args.no_tests and is_test(path):
            continue
        wanted.append(path)
    source = Source(args.repo, wanted)
    edges = Edges()
    scanned = Counter()
    for scanner, label in ((Rust, "Rust"), (Python, "Python"), (JavaScript, "TypeScript, JavaScript, Vue")):
        instance = scanner(source, edges)
        instance.scan()
        if scanner is Rust:
            rust_tests = instance.test_files
            before = set(edges.found)
            for name in args.cargo_modules:
                if not instance.read_dot(name):
                    sys.exit(f"{name}: no \"uses\" edge between modules of this repository's crates")
            from_dot = {pair for pair in edges.found if pair not in before and in_scope(pair[0]) and in_scope(pair[1])}
        seen = getattr(instance, "where", None) or getattr(instance, "module", None) or getattr(instance, "mine", [])
        count = sum(1 for path in seen if in_scope(path))
        if count:
            scanned[label] = count
    for name in args.edges:
        read_edges_file(name, source, edges)
    edges.found = {pair: places for pair, places in edges.found.items() if in_scope(pair[0]) and in_scope(pair[1])}
    if args.no_tests:
        kept = {}
        for (a, b), places in edges.found.items():
            places = [place for place in places if place["kind"] != "test-only"]
            if places and a not in rust_tests and b not in rust_tests:
                kept[(a, b)] = places
        edges.found = kept
    edges.unresolved = [entry for entry in edges.unresolved if in_scope(entry[0]) or entry[0] in args.edges]
    edges.unparsed = [path for path in edges.unparsed if in_scope(path)]
    edges.computed = [entry for entry in edges.computed if in_scope(entry[0])]
    left_out_tests = Counter(
        os.path.dirname(path) for path in git(args.repo, "ls-files").splitlines()
        if args.no_tests and in_scope(path) and is_test(path) and path.endswith((".rs", ".py") + JS_SUFFIXES)
    )

    grouping = Grouping(args.depth, args.groups)
    code = [
        path for path in wanted
        if in_scope(path) and path.endswith((".rs", ".py") + JS_SUFFIXES) and not (args.no_tests and path in rust_tests)
    ]
    in_edges = {path for pair in edges.found for path in pair}
    members: dict[str, list[str]] = defaultdict(list)
    for path in sorted(set(code) | in_edges):
        members[grouping.of(path)].append(path)

    kinds = Counter()
    for places in edges.found.values():
        strong = [place for place in places if place["kind"] in ("", "re-export")]
        kinds["plain" if strong else places[0]["kind"]] += 1
    rust_test_only = kinds.pop("test-only", 0)
    kinds["plain"] += rust_test_only  # a dependency of test code is a plain one, for the tests
    if args.strict:
        edges.found = {
            pair: places for pair, places in edges.found.items()
            if any(place["kind"] in ("", "re-export", "test-only") for place in places)
        }
    between: dict[tuple[str, str], dict] = {}
    file_out: dict[str, set[str]] = defaultdict(set)
    for (a, b), places in edges.found.items():
        strong = [place for place in places if place["kind"] in ("", "re-export", "test-only")]
        file_out[a].add(b)
        ga, gb = grouping.of(a), grouping.of(b)
        if ga == gb:
            continue
        row = between.setdefault((ga, gb), {"from": ga, "to": gb, "imports": 0, "files": set(), "weak": 0, "example": None})
        row["imports"] += 1
        row["files"].add(a)
        row["weak"] += not strong
        if row["example"] is None or (strong and row["example"]["kind"]):
            place = (strong or places)[0]
            row["example"] = {"file": a, "line": place["line"], "text": place["text"], "kind": place["kind"]}

    accepted, unused = [], []
    if args.accept:
        with open(args.accept, encoding="utf-8") as handle:
            for line in handle:
                fields = line.split("#", 1)[0].split()
                if len(fields) != 2:
                    continue
                hits = [pair for pair in between if fnmatch.fnmatch(pair[0], fields[0]) and fnmatch.fnmatch(pair[1], fields[1])]
                (accepted if hits else unused).extend(hits or [tuple(fields)])
    checked = {pair: row for pair, row in between.items() if pair not in set(accepted)}

    group_out: dict[str, set[str]] = defaultdict(set)
    group_in: dict[str, set[str]] = defaultdict(set)
    for ga, gb in checked:
        group_out[ga].add(gb)
        group_in[gb].add(ga)
    names = sorted(members)
    cycles = components(names, group_out)
    drafted = levels(names, group_out, cycles)
    level = {name: number for number, layer in enumerate(drafted) for name in layer}
    groups = [
        {
            "group": name, "files": len(members[name]), "out": len(group_out[name]), "in": len(group_in[name]),
            "instability": round(100 * len(group_out[name]) / (len(group_out[name]) + len(group_in[name])))
            if group_out[name] or group_in[name] else None,
            "level": level[name],
        }
        for name in names
    ]
    group_edges = []
    for row in between.values():
        group_edges.append({
            **row, "files": len(row["files"]), "back": (row["to"], row["from"]) in between,
            "accepted": (row["from"], row["to"]) in set(accepted),
        })
    group_edges.sort(key=lambda row: (row["from"], row["to"]))

    cycle_rows = []
    for cycle in cycles:
        inside = [row for row in group_edges if row["from"] in cycle and row["to"] in cycle and not row["accepted"]]
        cycle_rows.append({
            "groups": cycle, "edges": sorted(inside, key=lambda row: (row["imports"], row["from"])),
            "breakers": breakers(cycle, group_out) if len(cycle) > 3 else [],
        })

    file_cycles = [
        {"group": grouping.of(cycle[0]), "files": cycle, "breakers": breakers(cycle, file_out) if len(cycle) > 3 else []}
        for cycle in components(sorted(file_out), file_out)
        if len({grouping.of(path) for path in cycle}) == 1
    ]

    violations, unplaced, layers, unmatched_layers = [], [], None, []
    if args.layers:
        layers = read_layers(args.layers)
        unplaced = [name for name in names if layer_of(name, layers) is None]
        for row in group_edges:
            a, b = layer_of(row["from"], layers), layer_of(row["to"], layers)
            if a is None or b is None or row["accepted"]:
                continue
            if a[0] > b[0]:
                violations.append({**row, "why": "upward"})
            elif a[0] == b[0] and a[1] != b[1]:
                violations.append({**row, "why": "between peers"})
        unmatched_layers = [
            pattern for parts in layers for part in parts for pattern in part
            if not any(fnmatch.fnmatch(name, pattern) for name in names)
        ]

    history = None
    if args.cochange:
        with open(args.cochange, encoding="utf-8") as handle:
            mined = json.load(handle)
        commits = {row["file"]: row["revs"] for row in mined["files"]}

        def direction(a: str, b: str, lookup) -> str:
            forward, backward = lookup(a, b), lookup(b, a)
            return "both ways" if forward and backward else "a>b" if forward else "b>a" if backward else "none"

        def reaches(a: str, b: str) -> bool:
            """a imports b, or imports a file that only passes b on (an index file, a `lib.rs`)."""
            return (a, b) in edges.found or any(
                (via, b) in edges.found for via in file_out.get(a, ())
                if os.path.basename(via).split(".")[0] in FACADES
            )

        file_rows = [
            {**row, "dependency": direction(row["a"], row["b"], reaches)}
            for row in mined["file_pairs"]
            if row["a"] in source.set and row["b"] in source.set
        ]
        group_rows = [
            {**row, "dependency": direction(row["a"], row["b"], lambda x, y: (x, y) in between)}
            for row in mined["group_pairs"]
            if row["a"] in members and row["b"] in members
        ]
        used: Counter = Counter()
        for a, b in edges.found:
            used[b] += 1
        relied = [
            {"file": path, "used_by": count, "commits": commits.get(path, 0)}
            for path, count in used.items()
            if count >= 3 and commits.get(path, 0) and os.path.basename(path).split(".")[0] not in FACADES
        ]
        relied.sort(key=lambda row: -(row["used_by"] * row["commits"]))
        read = mined["history"]
        history = {
            "source": args.cochange, "file_pairs": file_rows, "group_pairs": group_rows, "relied_on": relied,
            "commits_kept": read["commits_kept"], "from": read["from"], "to": read["to"], "paths": read["paths"],
            "files_counted": read["files_changed"],
            "files_in_both": sum(1 for path in commits if path in source.set and in_scope(path)),
        }

    return {
        "scan": {
            "repo": os.path.abspath(args.repo), "paths": args.paths,
            "head": git(args.repo, "rev-parse", "--short", "HEAD").strip(),
            "files": dict(scanned), "file_edges": len(edges.found), "edge_kinds": dict(kinds),
            "only_from_cargo_modules": sorted(f"{a} -> {b}" for a, b in from_dot),
            "unresolved": [{"file": f, "line": n, "text": t} for f, n, t in edges.unresolved],
            "unparsed": edges.unparsed,
            "computed": [{"file": f, "line": n, "text": t} for f, n, t in edges.computed],
            "tests_left_out": dict(left_out_tests.most_common()),
            "options": {
                "depth": args.depth, "groups": args.groups, "layers": args.layers, "strict": args.strict,
                "no_tests": args.no_tests, "exclude": args.exclude, "edges": args.edges, "cochange": args.cochange,
                "cargo_modules": args.cargo_modules, "accept": args.accept,
            },
        },
        "groups": groups,
        "group_edges": group_edges,
        "cycles": cycle_rows,
        "file_cycles": file_cycles,
        "draft_layers": list(reversed(drafted)),
        "layers": layers,
        "layer_violations": violations,
        "not_in_a_layer": unplaced,
        "layer_names_without_a_group": unmatched_layers,
        "accepted": [f"{a} -> {b}" for a, b in accepted],
        "accepted_but_absent": [f"{a} -> {b}" for a, b in unused],
        "history": history,
        "file_edges": [
            {"from": a, "to": b, "places": places} for (a, b), places in sorted(edges.found.items())
        ],
    }


def table(rows: list[list], header: list[str], right: set[int]) -> str:
    if not rows:
        return "  (none)\n"
    cells = [header] + [[str(cell) for cell in row] for row in rows]
    widths = [max(len(row[i]) for row in cells) for i in range(len(header))]
    out = []
    for row in cells:
        out.append("  " + "  ".join(
            cell.rjust(widths[i]) if i in right else cell.ljust(widths[i]) for i, cell in enumerate(row)
        ).rstrip())
    return "\n".join(out) + "\n"


def breaker_lines(rows: list[dict], size: int, indent: str) -> str:
    if not rows:
        return ""
    holders = [row for row in rows if row["largest_left"] * 2 <= size]
    if not holders:
        least = rows[0]
        return (
            f"{indent}no single member holds it together: without {least['without']}, the one that matters most, "
            f"{least['largest_left']} of {size} stay in a cycle\n"
        )
    out = [f"{indent}what holds it together: the largest cycle left among the others without\n"]
    for row in holders[:5]:
        out.append(f"{indent}  {row['without']}: {row['largest_left'] or 'none'}\n")
    return "".join(out)


def example(row: dict) -> str:
    place = row["example"]
    kind = f" [{place['kind']}]" if place["kind"] else ""
    where = f"{place['file']}:{place['line']}" if place["line"] else place["file"]
    return f"{where}{kind}  {place['text'][:70]}"


def report(result: dict, top: int) -> str:
    scan = result["scan"]
    out = []
    scope = " ".join(scan["paths"]) or "the whole repository"
    out.append(f"# Module dependencies of {scope} at {scan['head']}\n")
    out.append("## Scanned\n")
    out.append("  " + (", ".join(f"{count} {label} files" for label, count in scan["files"].items()) or "no source files") + ".\n")
    kinds = scan["edge_kinds"]
    out.append(
        f"  {scan['file_edges']} file-to-file dependencies: {kinds.get('plain', 0)} plain, "
        f"{kinds.get('type-only', 0)} type-only, {kinds.get('deferred', 0)} deferred (inside a function, or lazy)"
        + (" (both left out: --strict)" if scan["options"]["strict"] else "") + ".\n"
    )
    if scan["options"]["cargo_modules"]:
        extra = scan["only_from_cargo_modules"]
        out.append(f"  {len(extra)} of them only cargo-modules found" + (": " + "; ".join(extra[:4]) if extra else "") + ".\n")
    if scan["unresolved"]:
        out.append(f"  CAUTION: {len(scan['unresolved'])} imports name this repository's code and were not found:\n")
        for entry in scan["unresolved"][:5]:
            out.append(f"    {entry['file']}:{entry['line']}  {entry['text'][:100]}\n")
    if scan["computed"]:
        out.append(f"  NOTE: {len(scan['computed'])} places import by a name worked out at run time; what they load is not in the graph:\n")
        for entry in scan["computed"][:5]:
            out.append(f"    {entry['file']}:{entry['line']}  {entry['text'][:100]}\n")
    if scan["tests_left_out"]:
        left = scan["tests_left_out"]
        shown = ", ".join(f"{name or '.'} ({count})" for name, count in list(left.items())[:6])
        out.append(f"  {sum(left.values())} test files left out (--no-tests), most of them in: {shown}\n")
    if scan["unparsed"]:
        out.append(f"  CAUTION: {len(scan['unparsed'])} Python files did not parse: {', '.join(scan['unparsed'][:5])}\n")

    out.append("\n## Groups\n")
    out.append(
        "  out: the groups it depends on. in: the groups that depend on it.\n"
        "  unstable: out as a share of out and in. level: 0 depends on no other group in scope.\n"
    )
    rows = sorted(result["groups"], key=lambda g: (-g["in"], g["group"]))
    out.append(table(
        [
            [g["group"], g["files"], g["out"], g["in"], "" if g["instability"] is None else f"{g['instability']}%", g["level"]]
            for g in rows[:top]
        ],
        ["group", "files", "out", "in", "unstable", "level"], {1, 2, 3, 4, 5},
    ))

    out.append(f"\n## Cycles between groups ({len(result['cycles'])})\n")
    if not result["cycles"]:
        out.append("  (none)\n")
    for number, cycle in enumerate(result["cycles"], 1):
        out.append(f"  {number}. {len(cycle['groups'])} groups: {', '.join(cycle['groups'])}\n")
        out.append(breaker_lines(cycle["breakers"], len(cycle["groups"]), "     "))
        out.append("     its dependencies, the one with fewest imports first:\n")
        for row in cycle["edges"][:top]:
            weak = f", {row['weak']} of them type-only or deferred" if row["weak"] else ""
            out.append(f"       {row['from']} -> {row['to']}: {row['imports']} file pairs{weak}\n")
            out.append(f"           {example(row)}\n")

    if result["layers"] is not None:
        out.append(f"\n## Against the layers of {scan['options']['layers']} ({len(result['layer_violations'])})\n")
        out.append(table(
            [[row["why"], row["from"], row["to"], row["imports"], example(row)] for row in result["layer_violations"]],
            ["", "from", "to", "file pairs", "for example"], {3},
        ))
        if result["not_in_a_layer"]:
            out.append("  In no layer: " + ", ".join(result["not_in_a_layer"]) + "\n")
        if result["layer_names_without_a_group"]:
            out.append(
                "  CAUTION: these names of the layers file match no group of this scan (other --depth or --groups?): "
                + ", ".join(result["layer_names_without_a_group"]) + "\n"
            )
    else:
        out.append("\n## Draft layers, top first: what the dependencies as they are would allow\n")
        for number, layer in enumerate(result["draft_layers"]):
            out.append(f"  {len(result['draft_layers']) - 1 - number}: {' '.join(layer)}\n")

    if scan["options"]["accept"]:
        out.append(f"\n## Accepted in {scan['options']['accept']}: left out of the cycles and the layers\n")
        for line in result["accepted"]:
            out.append(f"  {line}\n")
        for line in result["accepted_but_absent"]:
            out.append(f"  {line}: no such dependency any more, the line can go\n")
    out.append("\n## Dependencies between groups\n")
    out.append("  both: the other group depends back.\n")
    rows = sorted(result["group_edges"], key=lambda row: (-row["back"], -row["imports"], row["from"]))
    out.append(table(
        [[row["from"], row["to"], row["imports"], "both" if row["back"] else "", example(row)] for row in rows[:top]],
        ["from", "to", "file pairs", "", "for example"], {2},
    ))

    out.append(f"\n## Cycles between files inside one group ({len(result['file_cycles'])})\n")
    for cycle in result["file_cycles"][: max(5, top // 3)]:
        shown = ", ".join(cycle["files"][:6]) + (f" and {len(cycle['files']) - 6} more" if len(cycle["files"]) > 6 else "")
        out.append(f"  {len(cycle['files'])} files in {cycle['group']}: {shown}\n")
        out.append(breaker_lines(cycle["breakers"], len(cycle["files"]), "     "))
    if not result["file_cycles"]:
        out.append("  (none)\n")

    history = result["history"]
    if history:
        legend = "  dependency: which side imports the other. The other columns are the change history's.\n"
        out.append(f"\n## The change history of {history['source']}\n")
        out.append(
            f"  {history['commits_kept']} commits kept, {history['from']} to {history['to']}; "
            f"{history['files_in_both']} of its {history['files_counted']} files are in this scan.\n"
        )
        if history["commits_kept"] < 100:
            out.append("  CAUTION: fewer than 100 commits: every count below is small.\n")
        if history["files_in_both"] < history["files_counted"] / 2:
            out.append("  CAUTION: most of its files are not in this scan: the two runs differ in scope or filters.\n")
        hidden = [row for row in history["group_pairs"] if row["dependency"] == "none"]
        out.append(f"\n## Groups that change together without a dependency ({len(hidden)})\n")
        out.append(table(
            [[row["shared"], f"{row['degree']}%", row["last"], row["a"], row["b"]] for row in hidden[:top]],
            ["shared", "degree", "last", "a", "b"], {0, 1},
        ))
        across = [row for row in history["file_pairs"] if row.get("across")]
        hidden = [row for row in across if row["dependency"] == "none"]
        out.append(f"\n## Files of different groups that change together ({len(across)}; {len(hidden)} without a dependency)\n")
        out.append(legend)
        out.append(table(
            [[row["shared"], f"{row['degree']}%", row["last"], row["dependency"], row["a"], row["b"]] for row in across[:top]],
            ["shared", "degree", "last", "dependency", "a", "b"], {0, 1},
        ))
        out.append("\n## Files many depend on, and how often they change (files that only pass others on are left out)\n")
        out.append(table(
            [[row["used_by"], row["commits"], row["file"]] for row in history["relied_on"][:top]],
            ["used by", "commits", "file"], {0, 1},
        ))
    return "".join(out)


def edges_command(result: dict, grouping: Grouping, a: str, b: str | None) -> str:
    def matches(spec: str):
        spec = spec.rstrip("/")
        return lambda path: path == spec or path.startswith(spec + "/") or grouping.of(path) == spec

    in_a, in_b = matches(a), matches(b) if b else None
    out = []
    count = 0
    for edge in result["file_edges"]:
        if not in_a(edge["from"]):
            continue
        if in_b and not in_b(edge["to"]):
            continue
        if not in_b and in_a(edge["to"]):
            continue
        count += 1
        for place in edge["places"][:3]:
            kind = f" [{place['kind']}]" if place["kind"] else ""
            where = f"{edge['from']}:{place['line']}" if place["line"] else edge["from"]
            out.append(f"{where}{kind} -> {edge['to']}\n    {place['text']}\n")
        if len(edge["places"]) > 3:
            out.append(f"    and {len(edge['places']) - 3} more places\n")
    head = f"{count} file pairs: {a} depends on {b or 'other groups'}\n"
    return head + "".join(out)


def cycle_command(result: dict, grouping: Grouping, member: str) -> str:
    member = member.rstrip("/")
    for cycle in result["cycles"]:
        if member in cycle["groups"]:
            names, of = cycle["groups"], grouping.of
            break
    else:
        for cycle in result["file_cycles"]:
            if member in cycle["files"] or member == cycle["group"]:
                names, of = cycle["files"], (lambda path: path)
                break
        else:
            return f"{member} is in no cycle of this scan\n"
    inside = set(names)
    out = [f"A cycle of {len(names)}: {', '.join(names)}\n", breaker_lines(cycle["breakers"], len(names), "  ")]
    rows: dict[tuple[str, str], list] = defaultdict(list)
    for edge in result["file_edges"]:
        a, b = of(edge["from"]), of(edge["to"])
        if a != b and a in inside and b in inside:
            rows[(a, b)].append(edge)
    out.append(f"{len(rows)} dependencies inside it, the one with fewest imports first:\n")
    for (a, b), found in sorted(rows.items(), key=lambda item: (len(item[1]), item[0])):
        weak = all(place["kind"] in ("type-only", "deferred") for edge in found for place in edge["places"])
        back = " (and back)" if (b, a) in rows else ""
        out.append(f"{a} -> {b}{back}: {len(found)} file pairs{' [all type-only or deferred]' if weak else ''}\n")
        for edge in found[:3]:
            place = edge["places"][0]
            kind = f" [{place['kind']}]" if place["kind"] else ""
            out.append(f"    {edge['from']}:{place['line']}{kind}  {place['text'][:110]}\n")
        if len(found) > 3:
            out.append(f"    and {len(found) - 3} more file pairs\n")
    return "".join(out)


def parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--repo", default=".", help="the repository (default: the current directory)")
    common.add_argument("--depth", type=int, metavar="N",
                        help="a group is the first N components of a file's directory (default: the whole directory); "
                             "0 makes every file a group of its own")
    common.add_argument("--groups", metavar="FILE",
                        help="a file of `<glob or directory> <group name>` lines; first match wins, the rest by --depth")
    common.add_argument("--exclude", action="append", default=[], metavar="GLOB",
                        help="leave these files out; matched against the path and the file name; repeatable")
    common.add_argument("--no-tests", action="store_true",
                        help="leave out test, bench and example files, and Rust code under `#[cfg(test)]`")
    common.add_argument("--strict", action="store_true",
                        help="leave out dependencies that are type-only or deferred (an import inside a function, a lazy import)")
    common.add_argument("--cargo-modules", action="append", default=[], metavar="FILE",
                        help="add the \"uses\" edges of a DOT file written by `cargo modules dependencies`; repeatable")
    common.add_argument("--edges", action="append", default=[], metavar="FILE",
                        help="add dependencies from another tool: `<from> <to>` per line, paths from the repository root")

    top = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = top.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("scan", parents=[common], help="print the tables")
    scan.add_argument("--layers", metavar="FILE",
                      help="the intended layers, top first, one per line: groups (globs) separated by spaces may depend "
                           "on each other, parts separated by `|` may not")
    scan.add_argument("--cochange", metavar="FILE",
                      help="the JSON of a change-coupling run with the same groups: join it with the dependencies")
    scan.add_argument("--accept", metavar="FILE",
                      help="dependencies the team accepts: `<from group> <to group>` per line, globs allowed, "
                           "`#` for the reason; they are left out of the cycles and of --layers")
    scan.add_argument("--check", action="store_true",
                      help="exit with status 1 when groups form a cycle or a dependency goes against --layers")
    scan.add_argument("--top", type=int, default=30, metavar="N", help="rows per table (default 30)")
    scan.add_argument("--json", metavar="FILE", help="also write every row and every file-to-file dependency as JSON")
    scan.add_argument("paths", nargs="*", help="limit the scan to these paths")
    listing = commands.add_parser("edges", parents=[common], help="list the imports behind a row")
    listing.add_argument("--from", dest="scan", metavar="SCAN.json",
                         help="read the dependencies and the groups from this file, written by `scan --json`")
    listing.add_argument("a", help="a file, a directory or a group")
    listing.add_argument("b", nargs="?", help="a second one: only what a imports from it")
    listing.add_argument("--path", action="append", default=[], dest="paths", metavar="PATH",
                         help="limit the scan to this path, as given to `scan`; repeatable")
    inside = commands.add_parser("cycle", help="every dependency inside one cycle")
    inside.add_argument("--from", dest="scan", metavar="SCAN.json", required=True,
                        help="the file written by `scan --json`")
    inside.add_argument("a", help="a group or a file that is in the cycle")
    return top


def main() -> None:
    args = parser().parse_args()
    if args.command == "cycle":
        with open(args.scan, encoding="utf-8") as handle:
            result = json.load(handle)
        options = result["scan"]["options"]
        sys.stdout.write(cycle_command(result, Grouping(options["depth"], options["groups"]), args.a))
        return
    if args.command == "edges":
        args.layers = args.cochange = args.accept = None
        if args.scan:
            with open(args.scan, encoding="utf-8") as handle:
                result = json.load(handle)
            options = result["scan"]["options"]
            sys.stdout.write(edges_command(result, Grouping(options["depth"], options["groups"]), args.a, args.b))
            return
    result = analyse(args)
    if args.command == "edges":
        sys.stdout.write(edges_command(result, Grouping(args.depth, args.groups), args.a, args.b))
        return
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=1)
            handle.write("\n")
    sys.stdout.write(report(result, args.top))
    if args.check and (result["cycles"] or result["layer_violations"] or result["layer_names_without_a_group"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
