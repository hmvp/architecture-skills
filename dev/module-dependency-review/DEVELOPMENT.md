# Developing module-dependency-review

## Where it came from

The diagram skill compares what a service does with how its code is
organised, and its step 7 has the agent list, by hand, what each function's
unit imports from the others. This skill is that list for a whole codebase:
a script that reads the imports, and steps for judging the cycles and the
dependencies that go against the layers the team intends.

It was written against two repositories that are not here: a Rust workspace
of ten crates, and a monorepo with Python services, a TypeScript and Vue
frontend and some Rust. The user had a `cargo-modules` graph of one crate
lying in the workspace, which is where the comparison below started.

`research/dependency-structure-evidence.md` has what the literature and the
tools' own documents say, with how much of each was read or run.

### The script against cargo-modules

On one crate of 16 modules the script found all 19 module-to-module edges
that `cargo modules dependencies` reports, and one more: a path written out
in a function body (`crate::sound::SoundPlugin`), which cargo-modules does
not read. The research's probe crate showed the other side: cargo-modules
resolves what a glob import brings in, which a text scan cannot.

Two things went wrong on the way and are now tests:

- `use super::*;` inside `mod tests { ... }` made every file depend on its
  parent. A `super` inside a module written in the file means the file.
- The user's graph file was a day older than the code and had an edge the
  code no longer has. A graph from another commit is not evidence.

`cargo modules dependencies ... --layout none` printed nothing at all here,
with exit status 0.

### Two blind runs

Two fresh agents on a cheaper model followed the first draft: one on the
Rust workspace (its crates, then the modules of two crates), one on a Python
service and a TypeScript and Vue frontend of the monorepo. The second
checked the scan independently: a walk with Python's `ast` matched 365 of
365 file pairs, and the TypeScript compiler 6,109 of 6,109. Their
candidates were of the kind the skill is for: a room's file that sixteen
others use for its paints and sizes, shared types that live in `main.rs`, a
file of app definitions in the wrong package, sibling files that import each
other through their index file. What they ran into:

- **`--no-tests` dropped production code.** A package named `spec` was taken
  for tests, three files and eight dependencies went, and an import of it
  was then resolved to the package above. Nothing said so.
- **`--no-tests` kept Rust test code.** Code under `#[cfg(test)]`, and a
  file loaded by `#[cfg(test)] mod testing;`, made two crates depend on a
  dev-dependency and made a false cycle of four files.
- **A private `use` was not followed.** `crate::Textures` is what `main.rs`
  imports from `photographs`, without `pub`; the script pointed at
  `main.rs` and missed 17 dependencies that cargo-modules had.
- **"Judge a cycle by its weakest dependency" failed on every large cycle.**
  With a file per group every dependency weighs one, and with five groups
  several tie; removing one breaks nothing.
- **A row with no way to judge it**: every pair that changes together
  without a dependency, 61 in one crate.
- **"Shown cost" was loose**: no count, sweeps not left out, no check that
  the proposed move would end the shared commits, and at odds with the
  verdicts called cheap.
- **A history run with a path lost the commits before a directory move**
  (7 commits for a file that has 20), and the join passed none of that
  run's cautions on.
- **`--check` had no way to accept what exists**, so it could not be turned
  on where a cycle stays.
- **Files many depend on were mostly index files**, whose commits say
  nothing, and a pair tied through an index file was listed as having no
  dependency.
- **The draft layers say nothing about a cycle**, and the one source of
  intended layers that existed, commits that removed imports, was not
  among those the skill names.

### The third blind run

A fresh agent followed the second draft inside one Rust crate (a file per
group) and on the Python service. It found no dependency wrong or missing.
On the service, three moves it proposed leave no cycle between the
packages, which it showed with an `--accept` file and `--check`. What was
still wrong, and is changed since:

- **Peers on one line were all reported.** The draft puts a cycle's members
  on one line, and `--layers` then gave 219 rows "between peers" in the
  crate.
- **`edges` kept one name per line**, so `use crate::{Gfx, LIB}` showed as
  `Gfx`, and "what is imported" could not be read from it.
- **"What holds it together" printed a member without which 33 of 35 stay
  in a cycle**, and the fallback (the two members with most dependencies
  are `one module`) named two files that plainly are not.
- **The cost recipe lost history at a file move** (`git log` without
  `--follow`) and had no way to count for one item of a file.
- **The check line had no `--depth` or `--groups`**, so the layer names
  matched nothing and the check passed.
- **No option for one file per group**: the agent wrote 38 lines of groups
  by hand.

### A trial of "What tells you?"

A fresh agent answered the new question for the four candidates of the
third run's review of the Python service, from the first wording. Three
came out `compiler` (a type checker in CI), now and after, since each
proposal was a move: the column said no more than the language does. One
row gained something: the format of a message is guarded by a check that
compares a committed spec, not by the import. What the wording got wrong,
and is changed since: it invented a change where the history had none; it
had no answer for a check that is neither a build nor a test, nor for an
importer that needs no edit; it gave no order for answers that hold
together; it asked "after" of a move; and it did not fit a row of step 6.

## Testing a change

1. `just check` runs `tests/test_deps.py`: a small tree of Rust, Python and
   TypeScript files written into a temporary repository, with the cases
   that went wrong so far (re-exports, an inline module, a `lazy` import,
   two projects with a `tests` package each, an alias from `tsconfig`). Add
   a case there for every import the script got wrong.
2. **A change to a scanner**: run `scan` on a real codebase of that language
   and compare with the language's own tool (`references/tools.md`). For
   Rust: `--cargo-modules <file>`, and the scan says what only cargo-modules
   found. Set `CARGO_TARGET_DIR` outside the repository under review.
3. **A change to the steps**: have a fresh agent, on a cheaper model than
   you would use yourself, follow the skill on a codebase it has not seen,
   read-only, with the output elsewhere. Ask for every dependency the
   script got wrong or missed, and for where the skill was unclear or made
   it do work that gained nothing. Run it at most twice for one change.

## Decisions so far

- **The script reads text, not what a compiler knows.** It needs Python and
  git only, runs in a second on 3,000 files, and works on a codebase that
  does not build. The price is in "What a scan of imports cannot see", and
  the first step has the agent check the scan before reading anything into
  it.
- **Files are the nodes, groups the review's unit.** A dependency is from
  file to file with the line it is written on, so that a row can be opened;
  the tables fold files into groups, the same groups as the change-coupling
  script takes (`--depth`, `--groups`), so that the two can be joined.
- **Python is read with `ast`**, which tells an import under
  `TYPE_CHECKING` or inside a function from one at the top. `lazy import`
  (Python 3.15) is read as an import, also by an older Python.
- **What a test is, is decided by path, and the scan says what it left
  out.** `spec` is no longer a test directory; a `.spec.` in a file name
  still is. Rust code under `#[cfg(test)]` is test code.
- **A Python name is shortened by one part at most.** `from a.b import c`
  may mean the name `c` in `a/b.py`; it never means `a/__init__.py`.
- **A cycle is cut where it is held together.** For a large cycle the
  script says which member leaves no cycle, or a much smaller one, without
  it; `cycle` lists every dependency inside. The weakest dependency is used
  only where one is clearly weaker than the one back.
- **A shown cost is three commits that are not sweeps**, and a change of a
  few lines needs none.
- **Pairs without a dependency are passed on**, not judged here.
- **Peers of a layer may depend on each other; a `|` parts those that may
  not.** The convention is import-linter's. A draft, or a layer the team
  never split, then gives no rows.
- **A member holds a cycle together when half or less is left without
  it.** Where none does and no dependency is clearly the weakest, the cycle
  is not a row: the members are one unit at that grain, and the review
  goes to what the others come to its hubs for. Both blind runs' best
  findings inside a crate were of that kind (a file used for its constants,
  shared types in `main.rs`).
- **A what-if is an `--accept` file and a second scan.**
- **A layers file whose names match no group fails the check.**
- **`--accept` records what stays**, so that `--check` can stop what is
  new. A line that matches nothing any more is reported.
- **A test package is importable only inside its own project.** With ten
  services that each have `tests/conftest.py`, the first draft made one
  service depend on another's tests.
- **A Rust `use` in the named module is followed to the defining file**,
  with or without `pub`, one named or glob step at a time. Without that,
  every `use crate::Thing` pointed at `lib.rs` and every crate was one
  cycle through its root.
- **Type-only and deferred imports are marked, and counted by default.**
  `--strict` leaves them out. A deferred import is usually the trace of a
  cycle someone met before.
- **A cycle is a component, listed with its dependencies from the one with
  fewest imports.** "Seven cycles" says nothing; the weakest dependency is
  where to read [MT07; grimp's cycle breakers].
- **A cycle alone is not a finding.** Large cycles are the norm, and classes
  inside one were not found to change more [Oyetoyan15]; package cycles
  rank last of six patterns [Mo21]. Hence "shown cost" before a row becomes
  a candidate, and the join with the change history.
- **A module everything depends on is fine unless it changes with its
  users** [Martin97; Mo21]. The script prints `in`, `out` and their ratio
  as numbers to rank by; the skill gives no threshold for any of them.
- **The layers are the team's.** A draft from the dependencies as they are
  cannot be gone against, and a layering recovered from eroded code
  inherits the erosion [Ali18]. The skill asks, and marks a draft as a
  draft.
- **`--check` for CI.** Inside a Rust crate nothing else can order sibling
  modules, and `cargo modules --acyclic` both passes two modules that use
  each other and fails a type whose method returns it.
- **The evidence for a check is thin**, and `references/tools.md` says so:
  one experiment, two observational studies, none of a failing build.
- **The other tools are named, not wrapped.** Only the cargo commands were
  run when `references/tools.md` was written; the file says which.
- **"What tells you?" is asked where commits show what kind of change
  to suppose, and once more where the proposal puts something else in an
  import's place.** An import is a dependency the tools see. A change
  that removes it can leave the same dependency in a string (a topic, a
  key in a registry), where nothing reports it: more structure is not more
  locality. For a move the answer stays, and in a language with a compiler
  or a type checker it is mostly `compiler`: the trial above. The split is an argument with no direct study;
  `../change-coupling-review/research/locality-evidence.md` has what was
  found.
- **No reach computed from the imports.** How much of the code a change to
  a file could affect (propagation cost) was considered for this script
  and dropped: it had no measured outcome, falls as a system grows, and
  static coupling did not track where changes went (same note, findings 12
  to 15). The change-coupling skill counts locality from commits instead.

## Open work

1. **No blind run of the third draft**, and three runs are spent. The next
   change to the steps should come from a run with a user. The second
   wording of "What tells you?" has not been followed by an agent, and no
   row so far proposed an inversion, which is the case it is for.
2. **No run with a user**, so step 2, asking for the layers, has not been
   tried.
3. **TypeScript resolution is the weakest scanner**: aliases only from
   `tsconfig` `paths` and the `@/` habit, none from a bundler's
   configuration; no `extends` between `tsconfig` files.
4. **Python namespace packages** (a package without `__init__.py`) are
   found only inside the importing file's own project.
5. **Rust**: method calls that name no module, macros, `#[path]`, `cfg`
   variants and a re-export through more than a few steps are not seen.
   Taking in a cargo-modules graph covers glob imports only.
6. **Only three languages.** Others come in through `--edges`, which no run
   has used yet.
7. **What holds a cycle together is tried one member at a time.** A cycle
   that needs two members or several dependencies cut gets "no single
   member holds it together"; a smallest set of dependencies to cut is not
   computed.
8. **No sample codebase in `examples/` with a cycle**; `examples/greenhouse`
   is one flat package. The tests write their own tree.
9. **Long group names.** With groups five directories deep the tables are
   wide; the common prefix could be printed once.
10. **Imports by a computed name are only counted** (`import.meta.glob`,
    `importlib`); what they load is left to the agent.
11. **A file cycle through index files** is real to the scan and often
    harmless at run time; the `facade` verdict covers it, the script does
    not tell such a cycle from another.
12. **A `use` over several lines is cited at its first line**; the names
    are in the listing, the line to open is the statement's start.
