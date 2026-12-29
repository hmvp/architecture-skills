---
name: module-dependency-review
description: >-
  Module dependency review: extract which module of a codebase imports which,
  compare that with the layers the team intends, and judge every cycle,
  upward dependency and module everything depends on. Use when asked for the
  dependency graph or layering of a codebase, for cycles between modules,
  whether a dependency points the wrong way, or for a rule that keeps a
  layering in place.
metadata:
  status: experimental
---

# Module dependency review

A **dependency** is an import: code in one file names code in another. The
script collects them and folds them into a graph of **groups**; you compare
that graph with the **layers** the team intends and read the imports behind
every row that goes against them.

A row is a place to read, never a fault by itself. The layers may be what is
wrong. And a cycle alone costs nothing that has been measured: large cycles
are the norm in real code, and code inside one was not found to change more
[Oyetoyan15]. What is measured to cost is a module many depend on that keeps
changing together with them [Mo21]; the case against cycles is a design
argument, about what can be built, tested and understood alone [Martin96;
Parnas79]. So a row becomes a candidate only with a **shown cost**: the two
sides change in the same commits, or one cannot be tested without the other.

`<skill>` below is the directory this file is in, wherever the skill is
installed. The script needs Python 3 and git, reads the files git tracks and
writes only the file `--json` names. Output goes to the directory the request
names. When it names none, use `module-dependencies/<scope's name>/` inside a
directory the repository keeps out of git (`target/`, `build/`, `out/`) and
say where it is.

    python3 <skill>/scripts/deps.py scan [options] --json <scan>.json [path ...]
    python3 <skill>/scripts/deps.py edges --from <scan>.json A [B]
    python3 <skill>/scripts/deps.py cycle --from <scan>.json A

`scan` prints the tables and writes every dependency. `edges` lists the
imports behind one row of that scan with `file:line`; A and B are files,
directories or groups. `cycle` lists every dependency inside the cycle that
a group or a file is in. `--help` lists every option. Run it in the
repository, or give `--repo`; every path is relative to the repository's
root.

The script reads Rust, Python, TypeScript, JavaScript and Vue, from the
text: it sees what is written as an import or a path, and nothing a compiler
would have to work out. [`references/tools.md`](references/tools.md) names
the language's own tool for each, how to feed its graph in, and how each can
enforce a rule. Read it for a Rust crate (the scan and `cargo-modules` each
see what the other misses), for a language the script does not read, and at
step 7.

## Words

- **Group**: what the review treats as one module, the thing the team would
  name when asked for the parts: a crate, a package, a layer's directory. By
  default a file's directory; `--depth N` cuts it to the first N path
  components, and a `--groups` file names groups by glob.
- **out** and **in**: the groups a group depends on, and the groups that
  depend on it.
- **Cycle**: groups that each reach the others by following dependencies.
- **Layers**: the groups in the order the team intends, top first. A group
  may depend on groups below it.
- **Upward**: a dependency from a lower layer to a higher one. **Between
  peers**: one between two parts of a layer that the layers keep apart.
- **Type-only** and **deferred**: a dependency used only for type checking,
  or imported inside a function or lazily. The code runs without loading it
  at import time; `--strict` leaves both out.
- **Level**: 0 for a group that depends on no other group in scope, else one
  more than the highest level it depends on.

## Steps

### 1. Scope, groups and a scan you can trust

Run `scan` on the scope and set `--depth`, or write a `--groups` file, until
the **Groups** table lists the parts the team would name. Inside one crate
or package whose parts are files, `--depth 0` makes every file a group. Then check the
scan before you read anything into it:

- Every `CAUTION` under **Scanned**: an import that names this repository's
  code and was not found is a dependency the graph lacks. Find out why (an
  alias the script does not know, a generated file that is not checked in)
  and say so in the report.
- Take three rows of **Dependencies between groups** and open the cited
  line: is it an import of that group?
- Name two dependencies you know exist from reading the code and look them
  up with `edges`. One that is missing means the scan cannot be trusted for
  that language: get the graph from the language's own tool
  (`references/tools.md`).
- A `NOTE` about imports by a name worked out at run time: open each, and
  say in the report what they load.

Run with `--no-tests` for everything that follows, unless the tests are what
is asked about: a test may reach into any layer. The scan says how many test
files it left out and where: check that no directory of production code is
among them, and `--exclude` the tests by glob instead when one is.

Done when the groups are parts the team would name, the three rows and the
two known dependencies check out, and every `CAUTION` is explained.

### 2. Find the intended layers

The layers are the team's, not the code's. Look for them, in this order:

1. a rule already enforced: an import linter's contract, a lint rule on
   paths, the dependencies each crate or package declares;
2. what the team wrote: an architecture section in the README or the docs,
   an ADR, a diagram, a glossary that says what each part is for;
3. what the team did: commits that removed or moved a dependency name a
   rule it already acts on (`git log --oneline -i --grep='import\|depend\|cycl'`);
4. the user: ask which part may know which.

Write them as `layers.txt` in the output directory, top first, one layer per
line; a name may be a glob. Groups separated by spaces may depend on each
other. Where the team says two parts of a layer are to stay independent,
put a `|` between them: a dependency across it is reported as between
peers.

Where none of the four gives layers, take the scan's **Draft layers** as a
proposal and show it to the user. A draft comes from the dependencies as
they are, so nothing goes against it, and it puts every member of a cycle
on one level. With a draft, only the cycles and the user's corrections to
the draft are findings, and the report says the layers are unconfirmed.

Done when `layers.txt` exists and the report can say where each line of it
comes from.

### 3. Scan against the layers

    python3 <skill>/scripts/deps.py scan --no-tests --layers <dir>/layers.txt --json <dir>/deps.json ...

The history is what gives a row its cost. When a change-coupling review of
the same scope exists, add `--cochange <its JSON>`, from a run with the same
`--depth` or `--groups`: the scan then also shows which pairs that change
together have no dependency, and how often the files many depend on change.
Without one, the cost is read from `git log` per row, in step 5.

Done when the scan is written and every group is in a layer, or listed in
the report as left out with the reason.

### 4. List the rows to judge

- every cycle between groups;
- every row of **Against the layers**;
- the three largest cycles between files inside one group;
- the five groups with the highest `in`;
- with `--cochange`: the first ten files many depend on.

One row each, in `rows.md` in the output directory. No row leaves the list
without a verdict.

With `--cochange` the scan also lists pairs that change together without a
dependency. They are not rows of this review: copy the first ten into the
report as ties the imports do not show, for a change-coupling review to
judge.

### 5. Judge each cycle and each dependency against the layers

Where to cut a cycle: `cycle --from <scan>.json <member>` lists every
dependency inside it, fewest imports first, and says whether one member
holds it together.

- **A member holds it together** (without it, half the cycle or less is
  left): judge the dependencies between that member and the others, both
  ways, fewest imports first. It is usually what everything passes through:
  a main, a registry, a file of shared types.
- **One dependency has clearly fewer imports than the one back**: judge
  that one.
- **Neither**: at this grain the members are one unit, and the cycle is no
  row of its own. Report that it stays, and judge in step 6 the three
  members that most others in it depend on: what they hold that the others
  come for is where such a cycle loosens.

To see what a cut would leave, write the dependency into an `--accept`
file (`<from> <to>`, globs allowed) and scan again: the cycle that is left
is what the cut does not reach.

For each dependency so chosen, and for each upward one:

1. **Read the imports.** `edges --from <scan>.json A B`, then open every
   cited line, up to ten: what is imported, and what does the importing
   code do with it?
2. **Say what the lower side needs from the upper**, in one sentence: "a
   type to name in a signature", "a constant", "to be told when a mode
   changes", "to build one of them".
3. **Show the cost.** Count the commits that changed what is imported
   together with its importer (the history's tables, or the commits
   `git log --follow --format=%h -- <path>` lists for both; for one item of
   a file, `git log --format=%h -S<its name> -- <path>`), leaving out
   sweeps: formatting, lint fixes, renames, a commit that touches most of
   the files. Three or more is a cost; say whether
   the change you would propose ends them. The other cost: the lower side's
   tests have to build or fake the upper side. Write down what you found,
   also when it is nothing.
4. **What tells you?** Only where item 3 found commits: take the kind of
   change most of them made to what is imported, and suppose the importing
   code had been left as it was. Name what reports it, from the code and
   the checks the project runs (its build, what its CI runs, its tests).
   You run nothing. Give the first answer that holds:

   | Answer | It is this when | Name |
   |---|---|---|
   | `none needed` | the importing code stays right without an edit | |
   | `compiler` | the build fails, or a type checker the project runs | the tool |
   | `check` | another check the project runs fails: a generated file or a schema compared with the code, a snapshot, a lint rule | the check |
   | `test` | a test runs the importing code | the test; it was not seen to fail |
   | `run time` | the import or the first call fails | where |
   | `nothing` | the code runs on with a changed meaning: a value, an order, a format | where you looked |
   | `not looked` | you did not look | |

5. **Give the verdict** from the table.

| Verdict | It is this when | What follows |
|---|---|---|
| `layers wrong` | the dependency is right by what the two parts are for, and the layers put them the wrong way round or too far apart | change `layers.txt`, scan again; no finding |
| `scan wrong` | the cited line is no dependency on that group: a comment, a name resolved to the wrong file | leave it out, name it in the report as a limit of the scan |
| `wiring` | the importing file sets the others up (a main, a command line, a registry) and sits in a low group, or holds shared types beside the wiring | candidate, cheap: move the file to the top, or name it as its own top group; shared types in it are `misplaced` |
| `misplaced` | what is imported is small and used from both sides: a type, a constant, a helper | candidate: move it to the lower group, or to a group below both |
| `inversion` | the lower side calls up to start something or to be told something | candidate: the lower side states what it needs (a trait, a protocol, a callback, an event) and the upper side provides it |
| `one module` | the two groups import each other in many places, and neither is used without the other | candidate: merge them, or cut along another line |
| `facade` | the cycle runs through a file that only re-exports (an index file, a `lib.rs`, an `__init__.py`): members import their siblings through it | candidate, cheap: inside the group, import the sibling itself; the facade stays for outsiders |
| `weak` | every import of the dependency is type-only or deferred | no change needed for the code to run. Say so; a deferred import marks a cycle someone met before, so judge what it would be without the deferral |

A change of a few lines (one small item moved to its only user, a sibling
imported directly) is a candidate without a shown cost: mark it cheap.
Any other candidate stays one only when none of these holds; a row that is
left names which:

- no cost is shown: fewer than three commits changed both, and each side
  is tested without the other;
- what is imported is stable: that item, not its file, changes seldom, and
  not with its users;
- the two are one unit of change that the team keeps apart only to read
  them, and says so;
- the dependency is a recorded exception: the team wrote down why.

Where the change you propose puts something else in the place of an
import (a trait, a protocol, a callback, an event, a name in a string),
answer "What tells you?" once more, for the code as it would be; a move
leaves the answer as it is. What comes in the import's place must still
tell. An `inversion` through a trait or a typed protocol is checked like
the import was; one through a name in a string (a topic, a key in a
registry) is the same dependency where neither the scan nor the compiler
sees it, so say which you propose. This is an argument, not a shown cost:
interface checking by a compiler lowered interface defects in new code, and
failures went with files that change together more than with files that
import each other [PrecheltTichy98; Cataldo09], but no study compares a
dependency the tools report with a silent one.

Done when every cycle and every row against the layers has a verdict, its
one sentence, the lines you opened and the cost you found, and every
candidate for which item 3 found commits has its answer to "What tells
you?".

### 6. Judge what everything depends on

For each of the five groups with the highest `in`, and for the files many
depend on:

| Verdict | It is this when | What follows |
|---|---|---|
| `base` | it depends on nothing above it and changes seldom, or changes without its users changing | no finding |
| `catalogue` | it changes often, by additions: each commit adds a type, a constant, an entry, and its earlier users stay as they are | no finding; say what it is a list of |
| `unstable interface` | it changes often and its users change with it: three or more commits that are not sweeps touch it and a user | candidate: narrow what it offers, or split what changes from what stays |
| `grab bag` | its users each take a different, unrelated part (`edges` from several users shows it) | candidate: split by what is used together |
| `depends back` | it is in a cycle with what depends on it | judged in step 5; name the row |

Without `--cochange`, how often a file changes is not known: say `base` or
`unstable interface` only with the history (`git log --oneline -- <file>`)
read for the five.

Done when each of the five groups, and each file listed, has a verdict.

### 7. Propose what keeps it so

For each layer the team confirmed and each cycle that is absent or will be
removed, name the check that fails when it comes back, from
`references/tools.md`: the language's own tool where the project already
uses one, else this script in CI:

    python3 <skill>/scripts/deps.py scan --no-tests --check --layers layers.txt <the --depth or --groups of the review> ...

`--check` exits with status 1 on a cycle between groups, a dependency
against the layers, or a name in the layers file that matches no group. Where dependencies exist that the team accepts for now,
the check has to let those pass and stop new ones: with this script an
`--accept` file, one `<from group> <to group>  # why` per line; with
another tool its own way to record them. `--no-tests` leaves out whatever
looks like a test by its path, so give the check the same `--exclude` or
`--no-tests` that step 1 settled on. Propose the check; add it only when
asked.

Done when every confirmed layer and every cycle has its check named, or the
report says why none fits.

### 8. Report

As `report.md` in the output directory:

1. The scope, the commit, the commands as run, what was scanned, the
   `CAUTION` lines that stand and what the scan cannot see here.
2. The layers, with where each line comes from, or that they are a draft.
3. The candidates, cheapest and most certain first:

   | Row | Imports | The lower side needs | Shown cost | Verdict | What tells you, now and after | What would move or change | Lines read |
   |---|---|---|---|---|---|---|---|

   "What tells you" stays empty for a row of step 6 and for a candidate
   without commits to go by.
4. The rows with no finding, in the same table without that column.
5. The checks of step 7.

Say for each candidate what it rests on: the scan, lines you read, or the
history. "What tells you" is what you found by reading: nothing was run.
Propose no patch: the review ends at candidates.

## What a scan of imports cannot see

A dependency without an import: a name in a string, a message on a topic, a
table two services both read, a call through a registry or reflection, an
import by a name worked out at run time (a glob of files, `importlib`), a
macro's expansion, a re-export the script could not follow. Two groups with
no dependency between them here may still be tied; a change-coupling review
shows those by what changes together.

## Sources

- **Martin96**: Martin, *Granularity*, C++ Report 1996 (the Acyclic
  Dependencies Principle).
  <https://web.archive.org/web/2012id_/http://www.objectmentor.com/resources/articles/granularity.pdf>
- **Parnas79**: Parnas, *Designing Software for Ease of Extension and
  Contraction*, TSE 1979. <https://doi.org/10.1109/TSE.1979.234169>
- **Oyetoyan15**: Oyetoyan, Falleri, Dietrich, Jezek, *Circular dependencies
  and change-proneness*, SANER 2015.
  <https://doi.org/10.1109/SANER.2015.7081834>
- **Mo21**: Mo, Cai, Kazman, Xiao, Feng, *Architecture Anti-Patterns:
  Automatically Detectable Violations of Design Principles*, TSE 2021.
  <https://doi.org/10.1109/TSE.2019.2910856>
- **PrecheltTichy98**: Prechelt, Tichy, *A Controlled Experiment to Assess
  the Benefits of Procedure Argument Type Checking*, TSE 1998.
  <https://doi.org/10.1109/32.677186>
- **Cataldo09**: Cataldo, Mockus, Roberts, Herbsleb, *Software Dependencies,
  Work Dependencies, and Their Impact on Failures*, TSE 2009.
  <https://doi.org/10.1109/TSE.2009.42>
