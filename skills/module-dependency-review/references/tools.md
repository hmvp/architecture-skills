# Tools per language

Three uses: to check the script's scan against the language's own tool
(step 1), to get a graph for a language the script does not read, and to
name the check that keeps a rule in place (step 7).

Another tool's graph comes in through `--edges FILE`: one dependency per
line as `<from> <to>`, both as file paths from the repository root, `#` for
a comment. Make it from the same commit as the scan: a graph from an earlier
state adds dependencies that are gone.

Of the tools below, only the cargo commands were run when this file was
written; the others are given from their documentation. Check a command
against the tool's `--help` before you rely on it.

## Rust

**Between crates** the build is the tool: Cargo refuses a cycle of crates
(a cycle through a dev-dependency builds), and a crate can use only what its
`[dependencies]` list. To list them without building:

    cargo metadata --format-version 1 --no-deps --offline

`packages[].dependencies[]` has `name`, `kind` (null, `dev`, `build`) and
`path` for a crate of the workspace.

**Between modules of a crate** nothing is enforced: modules of one crate may
use each other in a cycle. `cargo-modules` (`cargo install cargo-modules
--locked`) prints the graph the compiler's analysis sees:

    CARGO_TARGET_DIR=<a directory outside the repository> \
      cargo modules dependencies -p <package> --lib \
      --no-externs --no-sysroot --no-fns --no-traits --no-types --no-owns \
      > <dir>/<package>.dot

- `-p` is needed in a workspace; `--bin <name>` instead of `--lib` for a
  binary. It runs the project's build scripts: without `CARGO_TARGET_DIR` it
  writes `target/` into the repository.
- Feed the file in with `--cargo-modules <dir>/<package>.dot`; the scan then
  says which dependencies only cargo-modules found.
- The two see different things, so use both. cargo-modules resolves what
  `use` brings into scope, glob imports and re-exports included, and the
  types in signatures and fields; it does not read function bodies. The
  script reads every `crate::`, `super::` and workspace-crate path, also in
  bodies, and follows a `use` in the named module one step at a time.
  Neither sees a method call that names no module, or what a macro expands
  to. Code under `#[cfg(test)]`, and a file that `#[cfg(test)] mod name;`
  loads, is test code to the script: `--no-tests` leaves it out.
- Leave `--acyclic` alone: it tests the graph of items, not of modules, and
  both passes a pair of modules that use each other and fails a type whose
  method returns that type. The script's **Cycles** tables are the check.
- The example in its README adds `--no-uses`, which removes every
  dependency and leaves the tree of what owns what.

**To keep a rule:**

- A layer that must not be reached into: make it a crate. The build then
  enforces it.
- Visibility (`pub(crate)`, `pub(super)`, `pub(in path)`) hides an item
  outside one subtree. It cannot say that one sibling module may not use
  another.
- Inside a crate there is no ready gate: run this skill's script with
  `--check` in CI, and an `--accept` file for what exists and stays.

## Python

- **import-linter** (`lint-imports`): contracts in `pyproject.toml`,
  `setup.cfg` or `.importlinter`. The package must be importable.

      [tool.importlinter]
      root_package = "shop"

      [[tool.importlinter.contracts]]
      name = "Layers"
      type = "layers"
      layers = ["shop.api", "shop.orders", "shop.store"]

  Layers are listed top first; a lower one may not import a higher one,
  directly or through others. Other contract types: `forbidden`,
  `independence`. `ignored_imports` lists the exceptions that exist today,
  so the check stops only new ones.
- **tach** (`tach check`): modules with `depends_on` and layers in
  `tach.toml`; can forbid cycles. Its `tach show --web` sends the graph to a
  server: use `tach show` without it.
- **grimp** is the library under import-linter: from Python,
  `grimp.build_graph("shop")` answers what imports what, with the line. Use
  it to check the script's scan.
- Type-only imports: import-linter and grimp count them unless told not to;
  tach leaves them out. Say which when you compare with the script, which
  marks them `type-only`.

## TypeScript, JavaScript, Vue

- **dependency-cruiser** reads `.vue` files with the project's own Vue
  compiler, and resolves aliases from the `tsconfig` it is given.

      npx dependency-cruiser src --include-only "^src" --output-type json > <dir>/cruise.json

  `modules[].source` and `modules[].dependencies[].resolved` are the two
  ends of each dependency: write them as `<from> <to>` lines, with the path
  from the repository root, for `--edges`. Rules go in
  `.dependency-cruiser.js`:

      forbidden: [
        { name: "no-cycles", severity: "error", from: {}, to: { circular: true } },
        { name: "store-knows-no-views", severity: "error",
          from: { path: "^src/store" }, to: { path: "^src/views" } },
      ]

  `--baseline` records the violations that exist, and `--ignore-known`
  then reports only new ones.
- **eslint-plugin-boundaries**: folders are classified as element types,
  and a policy says which type may import which, default deny. Shows at the
  import in the editor.
- **eslint-plugin-import**: `import/no-cycle` (slow on a large project;
  ignores type-only imports) and `import/no-restricted-paths`.

## Other languages

Java: ArchUnit, rules on packages, layers and cycles written as unit tests.
PHP: deptrac. Go: the compiler refuses import cycles, and code under
`internal/` can be imported only from the tree around it. For any of them,
write the tool's graph as `--edges` lines and use the script for the review.

## What a check is known to do

Little is measured. One experiment found fewer violations when developers
saw them as they typed; two studies of projects found that violations which
were only reported stayed, grew and came back. No study read for this skill
tests a failing build. Propose the check as what keeps a decision visible,
and record with each rule why the team wants it: an exception without a
reason is the first to be copied.
