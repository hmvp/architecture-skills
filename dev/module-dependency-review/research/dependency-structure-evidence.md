# What a module dependency graph shows, and what to do about it

Research notes, round 1, 2026-12-29, for the planned skill `module-dependency-review`. Reflexion models and
Parnas 1972 are covered in `dev/functional-architecture-diagram/research/fad-code-implications.md` and are
not repeated here; tags from that note (Murphy95, Passos10, Xiao16, Kim14, Fowler18, Ousterhout) point there.

Source tags such as [Martin97] are listed in section 5. "FT" means I read the full text, "§" means I read
the sections named, "abstract" means I saw no more than that, "via fetch" means a fetch tool returned short
quotes plus a summary, and "ran" means I ran the tool here (cargo 1.100.1, cargo-modules 0.28.0) on small
probe crates I wrote for the purpose. The probes are not real code bases.

## 1. Summary

1. **"No cycles between packages" is a design argument, not a measured result.** Martin's reasons are about release, test and build: packages in a cycle "have, in effect, become one large package" [Martin96]. Parnas wants the "uses" relation loop free so that subsets of the system can be built and tested [Parnas79].
2. **Cycles are the normal state of real code.** Of 78 Java applications large enough to hold one, about 45% have a cycle of at least 100 classes and about 10% one of at least 1000 [MT07, abstract]. A rule "no cycles at all" at class or file level would flag most code bases.
3. **Measured harm of cycles is mixed.** In 12 Java programs, "We found no evidence that classes in cycles are more change prone. However, classes in and near cycles have an increased change probability" [Oyetoyan15 §VII]. Size was not controlled, and two heuristics for telling harmful from harmless cycles failed. An earlier study reports that defects concentrate in and near cycles [Oyetoyan13, not read].
4. **Cycles that cross module boundaries are the ones tied to defects**, and package cycles weigh least of six patterns: "Unstable Interface and Crossing have the largest impact, and Package Cycle has the smallest impact" [Mo21 §5.4; Mo15 §III].
5. **The strongest measured signal is structure plus history, not structure alone.** A file with many dependents that often changes together with them (Unstable Interface) had 262% to 941% higher bug frequency in 10 projects [Mo15 Table V]. The pattern is defined by co-change, so part of this is by construction (my reading; no size control in the sections I read).
6. **A module everything depends on is fine when it rarely changes.** Martin's stability is "not a measure of the likelihood that a module will change; rather it is a measure of the difficulty in changing a module". A concrete, heavily used package is "harmless ... since they are not likely to be changed" (a string library) and painful when volatile (a database schema) [Martin97].
7. **The hub to worry about has high fan-in and high fan-out.** Sangal calls it a "change propagator" [Sangal05 §3.2]; Mo calls it Crossing when it also changes together with both sides [Mo21 §4]. In Windows Server 2003, central binaries were more defect-prone and network measures found 60% of the binaries developers treat as critical, against 30% for complexity metrics [ZN08]. One system; correlations "positive and moderate".
8. **Martin's I, A and D metrics are a proposal by their author**: "a metric is not a god; it is merely a measurement against an arbitrary standard" [Martin97]. I found no validation of them. Propagation cost [MRB06] describes two systems and is not linked to defects there; it is sensitive to the number of files [Mo16].
9. **An unwritten layering has to be asked for, not only derived.** Sangal's process starts from the code's own namespace, interviews "the architects and senior developers", and records exceptions with a rationale [Sangal05 §4]. A layering recovered from eroded code inherits the erosion [Ali18 §1, citing Rosik 2014].
10. **Evidence that enforcement stops erosion is thin.** One controlled experiment: violations "almost constantly 60% lower" with live feedback, with "a clear need for replication" [Knodel09, reporting Knodel08]. A report without a trigger is not acted on [Rosik11, abstract]. In four open-source systems violations kept growing and came back after removal [Brunet12, abstract]. I read no study of a failing build as the gate.
11. **Every language here has a contract tool, except modules inside one Rust crate.** Python: import-linter, tach. TypeScript and Vue: dependency-cruiser, eslint-plugin-boundaries. Rust: Cargo enforces the crate graph and refuses crate cycles (ran); between modules of one crate nothing in the toolchain orders siblings [RustRef].
12. **`cargo modules dependencies --acyclic` does not answer "is there a module cycle?"** (ran). It passed a crate with two modules that use each other, and it failed a crate whose only "cycle" was `impl S { fn new() -> S }`.
13. **cargo-modules 0.28.0 does not read function bodies** (source and ran). A call `crate::db::query()` without a `use`, a `use` inside a function, and `impl crate::t::Tr for X` produce no edge.
14. **Tools disagree on type-only imports**, so the same code can show a cycle in one tool and none in another [ESLintImport; DC; IL; Tach].
15. **The fixes have named sources**: invert the dependency or extract the shared part into a new lower package [Martin96]; split one module in two ("sandwiching") [Parnas79]; treat the cycle's members as one unit [Sangal05 §2]. Lakos lists more, but I saw only his table of contents [Lakos96].

### 1.1 What was measured

| Study | Systems | Measured | Result | Limits |
|---|---|---|---|---|
| MT07 (abstract) | 78 Java applications | size of class cycles | about 45% have a cycle of 100+ classes | prevalence only, no harm measured |
| Oyetoyan15 (§I, IV, VI, VII) | 12 Java programs, 10+ versions each | change probability of classes in and near cycles | not higher inside cycles; higher in cycle plus direct neighbours | no size control (stated as future work); reflection missed |
| Mo15 (§III, Table V, §VI) | 9 Apache projects, 1 commercial | bug and change frequency and churn per file | higher in all five patterns | thresholds chosen by hand; two patterns need history |
| Mo21 (§1, 4, 5, 6) | 15 Apache, 4 commercial | same four measures | Unstable Interface and Crossing most, Package Cycle least | "retrospective analysis"; proxies for effort |
| ZN08 (§2, 5, 6) | Windows Server 2003 binaries | post-release defects against network measures | recall 10 points above complexity metrics | one system; authors doubt the models transfer |
| MRB06 (abstract, metric, tables) | Linux, Mozilla | propagation cost | Mozilla 17.35%, 2.78% after its redesign, Linux 5 to 6% | descriptive; "exploratory" |
| Knodel08 (via Knodel09) | controlled experiment; six teams per a search summary | architecture violations | about 60% fewer with live feedback | not read directly; replication needed |
| Rosik11 (abstract) | one commercial system, in vivo | removal of detected drift | detection "insufficient to prompt their removal" | "small, informal team" |
| Brunet12 (abstract) | 4 open-source systems, 19 versions each | 3,000+ violations over time | growing; a few entities cause most; some return | exploratory |

## 2. Tools

Versions are the latest on the registries on 2026-12-29. "Install" needs the network once. The one analysis
step I found that sends data out is `tach show --web`, which renders the graph remotely from `tach.toml`.

### Rust

| Tool | Command | Reports | Needs | Enforcing a rule |
|---|---|---|---|---|
| `cargo metadata` (ran) | `cargo metadata --format-version 1 --no-deps --offline` | JSON; `packages[].dependencies[]` with `name`, `kind` (null, `dev`, `build`), `path` for local crates | toolchain only, no network | a script compares the edges with an allowed list |
| `cargo tree` (ran; docs via fetch) | `cargo tree --workspace --depth workspace -e normal --prefix depth --offline`; `cargo tree -i <crate>` for dependents | text tree of workspace members; `(*)` marks a repeat | toolchain; lock file and cache when external crates exist | none of its own |
| Cargo itself (ran) | any build | "cyclic package dependency" error for a cycle of normal dependencies; a cycle through a dev-dependency builds | toolchain | a crate can only use what its `[dependencies]` list |
| cargo-modules 0.28.0 (README FT, source §, ran) | see below | module tree; item and module graph as DOT; orphan files | `cargo install cargo-modules`, Rust 1.98+, network once | `--acyclic` (unreliable, finding 12); `orphans --deny` |
| cargo-depgraph 1.6.0, 2023 (README FT, flags from source) | `cargo depgraph --workspace-only \| dot -Tsvg` | DOT of the crate graph from `cargo metadata` | install; Graphviz to draw | none |
| cargo-deny 0.22.3 (bans §) | `cargo deny check bans` with `deny.toml` | banned crates | install | `deny = [{ crate = "x", wrappers = ["y"] }]`: only `y` may depend on `x` directly. Not checked for workspace members |
| cargo-pup 0.1.9 (README, part) | `cargo pup` with `pup.ron` | modules, traits, rule breaches | a pinned nightly toolchain | `restrict_imports` per module |
| Visibility [RustRef] | `pub(crate)`, `pub(super)`, `pub(in path)` | n/a | toolchain | hides an item outside one subtree: "`path` must be a simple path which resolves to an ancestor module of the item". It cannot say "sibling A may not use sibling B" |
| Clippy [Clippy, headings only] | `disallowed-types`, `-methods`, `-macros` in `clippy.toml` | uses of listed paths | toolchain | per crate, not per module. I found no workspace lint for layering |

**cargo-modules commands I ran** (as `cargo-modules <subcommand>`; `cargo modules <subcommand>` is the same once the binary is on `PATH`):

- `cargo modules structure --lib --no-fns --no-traits --no-types`: the module tree, each line `mod name: visibility`.
- `cargo modules dependencies --lib --no-externs --no-sysroot --no-fns --no-traits --no-types --no-owns --layout dot`: module nodes and "uses" edges only. This is the module dependency graph.
- The README's own example adds `--no-uses`. That removes every dependency and leaves the "owns" tree. Do not copy it.
- `-p <package>` is required at a workspace root ("Multiple packages present in workspace"). `--bin <name>` instead of `--lib` for a binary. `--cfg-test`, `--features`, `--all-features` choose what is analysed.
- `cargo modules dependencies --lib --acyclic --layout none`: exit 1 and a drawing of the first cycle; `--layout none` prints no graph. Conflicts with `--focus-on`. See finding 12.
- `cargo modules orphans --lib --deny`: source files no `mod` loads; exit 1 when any.
- `--no-owns`, `--no-private`, `--no-pub-crate`, `--no-pub-super`, `--no-pub-module(s)`, `--splines` exist in 0.28.0 but are missing from the README's help listing.

**What it reports** (source: `graph/builder.rs`, `command/dependencies/filter.rs`, `printer.rs`):

- **owns**: a module to each item it declares; a type to the items of its `impl` blocks.
- **uses**: a module to every item in its scope that it does not declare (what `use` brings in, globs and re-exports resolved to the defining item); a function to the types in its signature; a struct, enum, union, const, static or alias to the types it mentions. Trait and macro bodies carry `TODO` comments. Function bodies are not walked.
- When a kind is filtered out, its edges move to the owner. That is how `--no-fns --no-types --no-traits` yields module-to-module edges.
- DOT: nodes `"crate::a::b" [label="pub(crate) mod|a::b", fillcolor="#f8c04c"]; // "mod" node`; edges `"x" -> "y" [label="uses", color="#7f7f7f", style="dashed"] [constraint=false]; // "uses" edge` ("owns": solid, `constraint=true`). Fill colour encodes visibility (`#5397c8` crate, `#81c169` pub, `#f8c04c` pub(crate), `#db5367` private). Lines are sorted, so the output can be diffed.
- A use through a re-export points at the defining module (`facade::inner`), not at the facade the code names.
- `--acyclic` runs on the unfiltered item graph with "owns" and "uses" mixed and stops at the first cycle (`command.rs`). Hence finding 12.
- It runs the project's build scripts and writes `target/` and, if missing, `Cargo.lock` in the analysed project (ran). With `CARGO_TARGET_DIR` set elsewhere and a lock file present, the project was left untouched (ran).

### Python

| Tool | Command | Reports | Needs | Enforcing a rule |
|---|---|---|---|---|
| import-linter 2.18 (layers FT, other contracts intro, configure and run §) | `lint-imports` | each contract as kept or broken (output format read only in examples) | `pip install import-linter`; the root package "must be importable" | contracts in `setup.cfg`, `.importlinter`, `pyproject.toml` or `importlinter.toml`: `layers` (ordered high to low, indirect imports count, `\|` for independent siblings, `exhaustive`), `forbidden`, `independence`, `acyclic_siblings`, `protected`, `private_modules`; `ignored_imports` for exceptions |
| grimp 3.21 (README FT, usage §) | `grimp.build_graph('pkg')` in Python | a queryable import graph: `find_modules_directly_imported_by`, `find_shortest_chain`, `get_import_details` (file line), `find_illegal_dependencies_for_layers`, `nominate_cycle_breakers` | install; package importable | a library, no gate of its own (import-linter depends on it) |
| pydeps 3.0.9 (README §) | `pydeps pkg --show-deps --no-output`; `--show-cycles` | JSON of `imports` and `imported_by` per module; picture with Graphviz | install; reads "import-opcodes in python bytecodes", so only modules that are imported and installed | none |
| tach 0.35.3 (README FT, layers and configuration §) | `tach check`; `tach report <path>`; `tach show` | disallowed imports with file and line; DOT | `pip install tach` | `tach.toml`: `[[modules]]` with `depends_on` and `layer`, `layers = [...]`, `forbid_circular_dependencies`, `exact`; exits non-zero |

### TypeScript, JavaScript, Vue

| Tool | Command | Reports | Needs | Enforcing a rule |
|---|---|---|---|---|
| dependency-cruiser 18.9.1 (README §, rules reference §, FAQ §, CLI §) | `npx dependency-cruiser --init`; `npx dependency-cruiser src --include-only "^src" --output-type dot` (also `json`, `err`, `archi`, `mermaid`, `metrics`) | file graph; `metrics` gives Ca, Ce and Instability per folder | `npm install --save-dev dependency-cruiser`; Node 22, 24 or 26+ | `.dependency-cruiser.js`: `forbidden` rules with `from` and `to` path regexes, `circular: true`, `moreUnstable: true` (Martin's SDP), limits on dependents; `--baseline` and `--ignore-known` for existing violations |
| madge 8.0.0, 2024 (README §) | `madge --circular --extensions ts,tsx src/`; `--json`; `--dot` | cycles; graph | install; `tsConfig` for aliases | none beyond the cycle list |
| eslint-plugin-boundaries 7.4.5 (README FT) | ESLint | "There is no policy allowing dependencies from elements of type ..." at the import | ESLint | `boundaries/elements` classifies folders; `boundaries/dependencies` holds `allow` and `disallow` policies with `default: "disallow"` |
| eslint-plugin-import 2.32.0 (both rule pages, part) | ESLint | "Dependency cycle detected." | ESLint | `import/no-cycle` (`maxDepth`, `ignoreExternal`; "comparatively computationally expensive"); `import/no-restricted-paths` with `zones` of `target`, `from`, `except` |

- **Vue**: dependency-cruiser reads `.vue` files with the project's own `vue-template-compiler` (Vue 2) or `@vue/compiler-sfc` (Vue 3) [DC FAQ]. madge's README names JavaScript and CSS preprocessors and not Vue. The two ESLint plugins' pages do not mention Vue.
- **Type-only imports**: `import/no-cycle` "ignores type-only imports". dependency-cruiser sees only post-compilation dependencies unless `tsPreCompilationDeps` is true. grimp and import-linter include `TYPE_CHECKING` imports unless `exclude_type_checking_imports` is set. tach ignores them by default.
- **Dynamic imports**: dependency-cruiser follows them "only with static string arguments"; a variable argument is not resolved [DC FAQ].

### Others, briefly

- **ArchUnit** (README, part): Java; rules on packages, layers, slices and cycles written as unit tests over bytecode.
- **deptrac** (README, part): PHP; layers and a ruleset in `deptrac.yaml`, meant for CI.
- **Go `internal`** (via fetch): code under `internal` "is importable only by code that shares the same import path above the internal directory". The compiler enforces it. Go also rejects import cycles (from memory, unverified).

### Without network, and the zero-dependency fallback

- **Toolchain only**: Rust crate level (`cargo metadata --no-deps`, `cargo tree`). Python with a script on the standard library's `ast`. Nothing for Rust modules or for TypeScript.
- **Rust text scan** (ran on a probe of 12 modules): a scan for `crate::<module>` paths found three edges cargo-modules missed (a qualified call in a body, a `use` inside a function, a qualified trait in an `impl`) and named the facade where cargo-modules named the private module behind it. It misses: `super::` and `self::` paths unless resolved, names used after a glob import, re-exports, uses by method call that name no module, macro-generated code, `cfg` variants, `#[path]`.
- **Python `ast`**: sees every static `import`, also inside functions. Misses `importlib.import_module`, `__import__`, entry points; relative imports and `__init__` re-exports must be resolved by hand.
- **JS and TS regex**: misses path aliases, `index` resolution, `<script>` blocks of `.vue` files unless scanned, imports with a variable.
- All static tools miss reflection: "a common limitation for tools based on static analysis" [Oyetoyan15 §VI.B].

## 3. Rules for a skill

1. **Extract at two levels and keep them apart**: crates or top-level packages first, then modules inside one. A crate boundary is enforced by the build and a module boundary is not. [Cargo, ran; RustRef: "A crate is a unit of compilation and linking". Tool fact.]
2. **Name the extractor and what it cannot see.** For Rust, take the union of cargo-modules' resolved edges and a `crate::` text scan, and say that method calls and macros are still missed. [Findings 13; probe only, weak.]
3. **Compute cycles yourself** as strongly connected components over module-to-module "uses" edges. Never use `--acyclic` as the verdict. [Finding 12; ran.]
4. **Report a cycle as a component**: its members, its size, and the fewest edges that would break it, with `file:line` for each. Do not report "N cycles". [MT07 uses a minimum edge feedback set; grimp `nominate_cycle_breakers`; Mo21's Clique is a component. Method, not evidence.]
5. **Order cycles by how far they reach**: across crates or packages (only possible through dev-dependencies in Rust), across top-level modules, inside one module, child to parent. Use the order to rank, not to dismiss. [Mo15 §III: "not all cyclical dependencies among files are equally harmful"; but Oyetoyan15 found position in the package tree did not predict change. Sources disagree.]
6. **Give each cycle a cost before a verdict**: do its members change in the same commits, and can one be tested without the others? Inside one crate, Martin's release and build arguments do not apply as he states them; test isolation and reading order still do. [Martin96; Oyetoyan15; Mo21; Xiao16. The second sentence is my inference from RustRef.]
7. **For each module give fan-in, fan-out and how often it changes.** High fan-in that rarely changes: leave. High fan-in that changes together with its dependents: candidate (Unstable Interface). High fan-in and high fan-out: candidate when it also changes with both sides (Crossing, change propagator). [Martin97; Mo15; Mo21; Sangal05 §3.2; ZN08. Correlation from one research group plus one system.]
8. **Rank, do not threshold.** Do not print I, A or D as a quality score. [Martin97 "not a god"; Mo21 §6.1: thresholds are "a limitation and a threat to external validity".]
9. **State the intended layering before calling an edge wrong-way.** Take it from an existing contract file or document. Otherwise draft it from the graph (collapse the components; level 0 uses nothing; level i uses something at level i-1 and nothing higher [Parnas79]) and from names, then ask the team which upward edges are meant. Mark a drafted layering as drafted. [Sangal05 §4; Ali18 §1; Murphy95. Experience reports.]
10. **Every finding gets one verdict**: fix (name the fix), accept (record the exception and why), change the stated layering, or tool artefact. [Sangal05 §4 steps 6 and 8: "For each rule, a rationale is recorded"; deviations may be "evolving changes to the architecture which should be accommodated".]
11. **Name the fix from this list**: (a) invert: the using side owns an interface, the other implements it [Martin96]; (b) move what both need into a new, lower module [Martin96]; (c) split one module so one half is used and the other uses ("sandwiching") [Parnas79]; (d) merge modules that only work together [Sangal05 §2; Ousterhout]; (e) move the function [Fowler18]. Say that (b) grows the graph: Martin calls it "jitters".
12. **Leave an edge or cycle when** the target is stable and rarely changes [Martin97]; it is a recorded trade-off [Sangal05 §3.2: "conscious design tradeoffs"]; the members are one unit of change ("there is no correspondence between modules and levels" [Parnas79]); it is test-only; or no cost is shown and the fix risks regressions [Oyetoyan15; Kim14; Ali18 §4.3].
13. **End with a rule a machine checks**, per language: a new crate for the lower layer; an import-linter `layers` or tach contract; a dependency-cruiser `forbidden` rule or a boundaries policy. Baseline what exists (`--baseline`, `ignored_imports`) so the gate only stops new breaches. Say that the case for a gate rests on one experiment and two observational studies. [Knodel09; Rosik11; Brunet12; tool documents.]
14. **Inside a Rust crate, say that no ready gate exists.** Options: promote the layer to a crate; narrow visibility (private module plus a facade, `pub(super)`, `pub(in path)`), which limits who can name an item but cannot order siblings; a test that diffs cargo-modules' sorted DOT against a committed copy; cargo-pup on nightly. [RustRef; CM source; Pup README. The snapshot test is my proposal, untested.]
15. **Do not let extraction write in the repository under review**: set `CARGO_TARGET_DIR` outside it. [Ran.]

## 4. What I could not verify, and where sources disagree

- **Lakos, *Large-Scale C++ Software Design*:** only the publisher's table of contents (ch. 4 "Level Numbers", "Cumulative Component Dependency"; ch. 5 "Levelization": escalation, demotion, opaque pointers, dumb data, redundancy, callbacks, manager class, factoring, escalating encapsulation). I did not read what the techniques are. Do not explain them in the skill from memory.
- **Melton & Tempero 2007:** abstract only, through a fetch tool on an index page. Springer returned 503.
- **Oyetoyan, Cruzes & Conradi 2013:** not read (paywall). Known only from a search summary and one sentence in [Oyetoyan15 §I].
- **Knodel, Muthig & Rost 2008:** not read. The 60% figure comes from Knodel's own two-page summary [Knodel09]. A search summary says six teams; whether they were students I do not know.
- **Knodel & Popescu 2007:** not read. Rosik 2011 and Brunet 2012: abstracts only. Brunet's abstract does not say whether the projects used an automated check.
- **Sources disagree on which pattern matters most:** Mo15 names "Unstable Interface and Cross-Module Cycle"; Mo21, with 19 projects and a new pattern, names Unstable Interface and Crossing. Use Mo21.
- **Sources disagree on cycles:** Martin96 "there must be no cycles"; Sangal05 "does not imply that every software architecture should have a layered, acyclic structure"; Oyetoyan15 finds no extra change inside cycles. Parnas79's loop-free rule is about programs, not modules.
- **MRB06:** I read the HBS working paper 05-016, not the journal text. Its text gives Linux 5.16% and its table 5.82%.
- **Parnas79:** read from a scan with poor character recognition. Quotes are cleaned by me.
- **Martin97:** the publication date (C++ Report, 1997) is from memory. Martin's later books restate these principles; not read.
- **cargo-modules:** tested on 0.28.0 and on probe crates of up to 12 modules, with no dependencies and no proc macros. Behaviour on a real workspace, and without network when dependencies are not cached, is untested. Findings 12 and 13 may change in later versions.
- **Not run:** import-linter, grimp, pydeps, tach, dependency-cruiser, madge, the ESLint plugins, cargo-deny, cargo-depgraph, cargo-pup. Their commands come from their documents on the date above.
- **Unverified, from memory:** that ESLint needs `vue-eslint-parser` to lint `.vue` files; that madge can read `.vue` through its parser options; that Go rejects import cycles; Henry & Kafura's fan-in and fan-out measure (not used).
- **cargo-deny `wrappers` on workspace crates:** the document describes external crates. Not tested on members.
- **God class and "god module" studies** (for example Olbrich et al. 2010): not read, not used.

## 5. Sources

| Tag | Reference | URL / DOI | How read |
|---|---|---|---|
| Martin96 | Martin, *Granularity*, C++ Report, Nov/Dec 1996 | [archived copy](https://web.archive.org/web/2012id_/http://www.objectmentor.com/resources/articles/granularity.pdf) | ADP section to the end, FT |
| Martin97 | Martin, *Stability*, C++ Report, 1997 | [archived copy](https://web.archive.org/web/2012id_/http://www.objectmentor.com/resources/articles/stability.pdf) | FT |
| Parnas79 | Parnas, *Designing Software for Ease of Extension and Contraction*, TSE SE-5(2), 1979 | <https://doi.org/10.1109/TSE.1979.234169>, [copy](https://people.csail.mit.edu/dnj/teaching/6898/papers/parnas-ease.pdf) | sections on "uses" and on modules, subprograms and levels |
| Lakos96 | Lakos, *Large-Scale C++ Software Design*, Addison-Wesley 1996 | [publisher page](https://www.informit.com/store/large-scale-c-plus-plus-software-design-9780201633627) | table of contents, via fetch |
| MT07 | Melton, Tempero, *An empirical study of cycles among classes in Java*, EMSE 12(4), 2007 | <https://doi.org/10.1007/s10664-006-9033-1> | abstract, via fetch |
| Oyetoyan13 | Oyetoyan, Cruzes, Conradi, *A study of cyclic dependencies on defect profile of software components*, JSS 86(12), 2013 | <https://doi.org/10.1016/j.jss.2013.07.039> | not read |
| Oyetoyan15 | Oyetoyan, Falleri, Dietrich, Jezek, *Circular dependencies and change-proneness: An empirical study*, SANER 2015 | <https://doi.org/10.1109/SANER.2015.7081834>, [HAL](https://hal.science/hal-01203525v1/file/main.pdf) | abstract, §I, IV.A, VI (part), VII |
| Mo15 | Mo, Cai, Kazman, Xiao, *Hotspot Patterns: The Formal Definition and Automatic Detection of Architecture Smells*, WICSA 2015 | <https://doi.org/10.1109/WICSA.2015.12>, [archived author copy](https://web.archive.org/web/20220618122429id_/https://www.cs.drexel.edu/~yfcai/papers/2015/wicsa2015.pdf) | abstract, §III, Table V, §VI |
| Mo21 | Mo, Cai, Kazman, Xiao, Feng, *Architecture Anti-Patterns: Automatically Detectable Violations of Design Principles*, TSE 47(5), 2021 | <https://doi.org/10.1109/TSE.2019.2910856>, [archived author copy](https://web.archive.org/web/20260606231536id_/https://www.cs.drexel.edu/~yc349/papers/2019/tse2019.pdf) | abstract, §1, §4 (Crossing, Clique, Package Cycle), §5.2 to 5.5 (part), §6 |
| Mo16 | Mo, Cai, Kazman, Xiao, Feng, *Decoupling Level*, ICSE 2016 | <https://doi.org/10.1145/2884781.2884825> | abstract, two passages on propagation cost |
| MRB06 | MacCormack, Rusnak, Baldwin, *Exploring the Structure of Complex Software Designs*, Management Science 52(7), 2006 | <https://doi.org/10.1287/mnsc.1060.0552>, [working paper](https://www.hbs.edu/ris/Publication%20Files/05-016.pdf) | abstract, metric definition, result tables (working paper) |
| Sangal05 | Sangal, Jordan, Sinha, Jackson, *Using dependency models to manage complex software architecture*, OOPSLA 2005 | <https://doi.org/10.1145/1094811.1094824>, [copy](https://groups.csail.mit.edu/sdg/pubs/2005/oopsla05-dsm.pdf) | abstract, §2 to 4 |
| ZN08 | Zimmermann, Nagappan, *Predicting defects using network analysis on dependency graphs*, ICSE 2008 | <https://doi.org/10.1145/1368088.1368161>, [copy](https://thomas-zimmermann.com/publications/files/zimmermann-icse-2008.pdf) | abstract, §2, §5 (part), §6 |
| Knodel09 | Knodel, *From Architecture to Source Code*, Softwaretechnik-Trends 29(2), 2009 | <https://dl.gi.de/items/e94746dd-2423-45d5-bbcc-eaa55b8847ac> | FT (two pages) |
| Knodel08 | Knodel, Muthig, Rost, *Constructive architecture compliance checking: an experiment on support by live feedback*, ICSM 2008 | <https://doi.org/10.1109/ICSM.2008.4658077> | not read |
| Rosik11 | Rosik et al., SPE 41(1), 2011 | <https://doi.org/10.1002/spe.999> | abstract (Crossref) |
| Brunet12 | Brunet, Bittencourt, Serey, Figueiredo, *On the Evolutionary Nature of Architectural Violations*, WCRE 2012 | <https://doi.org/10.1109/WCRE.2012.35> | abstract (OpenAlex) |
| Ali18 | Ali, Baker, O'Crowley, Herold, Buckley, *Architecture consistency: State of the practice, challenges and requirements*, EMSE 23, 2018 | <https://doi.org/10.1007/s10664-017-9515-3> | abstract, §1 (part), §4.3 |
| CM | cargo-modules 0.28.0 | <https://github.com/regexident/cargo-modules> | README FT; `graph.rs`, `graph/builder.rs`, `command/dependencies/{command,options,filter,printer}.rs`; ran |
| Cargo | cargo 1.100.1; `cargo tree` manual | <https://doc.rust-lang.org/cargo/commands/cargo-tree.html> | ran; manual via fetch |
| RustRef | The Rust Reference, "Visibility and Privacy", "Crates and source files" | <https://doc.rust-lang.org/reference/visibility-and-privacy.html> | the `pub(in path)` section; one sentence of the other |
| Clippy | Clippy lint configuration | <https://doc.rust-lang.org/clippy/lint_configuration.html> | headings only |
| Pup | cargo-pup | <https://github.com/DataDog/cargo-pup> | README, first half |
| IL | import-linter 2.18 documents | <https://import-linter.readthedocs.io/> | `layers` FT; first paragraphs of the other contract types; configure and run pages (part) |
| Grimp | grimp 3.21 | <https://github.com/python-grimp/grimp> | README FT; usage page function list |
| Tach | tach 0.35.3 | <https://github.com/tach-org/tach> | README FT; layers and configuration pages (part) |
| DC | dependency-cruiser 18.9.1 | <https://github.com/sverweij/dependency-cruiser> | README (part); rules reference (`circular`, `moreUnstable`, headings); FAQ (Vue, TypeScript, dynamic imports); CLI (headings, `metrics`, `--baseline`) |
| ESLintImport | eslint-plugin-import 2.32.0 | <https://github.com/import-js/eslint-plugin-import> | `no-cycle` and `no-restricted-paths` pages (part) |
| Others | pydeps, madge, eslint-plugin-boundaries, cargo-depgraph, cargo-deny, ArchUnit, deptrac, Go `cmd/go` | their repositories; <https://pkg.go.dev/cmd/go> | READMEs as marked in the tables; Go via fetch |

DOIs for MT07, Oyetoyan13, Oyetoyan15, Mo15, Mo21, Mo16, MRB06, Sangal05, ZN08, Parnas79, Knodel08, Rosik11,
Brunet12 and Ali18 were checked against the Crossref or Semantic Scholar API and match the titles.
