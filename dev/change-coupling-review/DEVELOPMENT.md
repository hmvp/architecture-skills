# Developing change-coupling-review

## Where it came from

The reading guide of the diagram skill asks, as its step 6, what the commits
keep changing, and gives two `git log` commands to find out. This skill is
that question as a review of its own: a script that counts, and steps for
reading the commits behind the counts.

It was written against two repositories that are not here: a Rust workspace
of ten crates with 169 commits in nine days by one author, and a monorepo of
some fifteen services (Python, TypeScript and Vue, some Rust) with 1,559
commits over two years by seventeen authors, a fifth of them by a dependency
bot. The first drafts of the script were run on both by hand; what they
showed is in the decisions below.

`research/change-coupling-evidence.md` has what the literature says, with
how much of each source was read. `research/locality-evidence.md` has the
same for locality and for "What tells you?"; the dependency skill leans on
it too.

### The first two blind runs

Two fresh agents on a cheaper model followed the first draft, one per
repository. Both wrote a usable report: on the Rust workspace a builder used
by three rooms that lives in one of them, and two files that change for
several reasons; on the monorepo three bridge services that repeat their
start-up code, four copied CI workflows and a hand copy of column
descriptions. What both ran into:

- **Far too many rows.** The first draft's list gave about 45 rows on the
  workspace and about 110 on the monorepo, for 13 candidates there. Many
  rows were one decision seen through several pairs.
- **A few commits explained most rows.** On the workspace four commits that
  changed something every room uses were the newest or oldest shared commit
  of dozens of pairs. Nothing pointed at them, and no verdict fitted "both
  changed because a third thing did".
- **`commits` needed every filter again.** One run wrote a wrapper script,
  the other a shell file of options, and one of them listed 27 commits for
  a file the table gave 25.
- **A rule with no procedure.** "Every group with twenty or more commits and
  `alone` under 20%" selected 18 of 26 groups in one service and nothing
  said how to judge a single group.
- **"No group holds more than a third of the files"** contradicted "a group
  is what the team names": one crate, one service held most of the code.
- **Dates were wrong.** The script took the order of the log for the order
  of dates and printed author dates.
- **Renamed files could not be shown.** `commits` gave today's path, and
  `git show <commit> -- <path>` printed nothing for a commit before a move.
- **Ranking had nothing to rank by.** "Shared commits in the last third of
  the period" was not printed, and a hotspot has no shared commits.
- **Generated and vendored files slipped in**: two generated files made
  `kin` rows, and a vendored directory was most of the files at first.

Each of these changed the script or the steps; the tests in `tests/` cover
the script's part.

### The third blind run

A fresh agent followed the second draft on the monorepo. Its candidates
were of the kind the skill is for, though nobody who knows the code has
checked them (variable ids that the frontend repeats by hand from a
registry the Python service derives; health, client id and signal handling
edited app by app in three bridge apps; an app list kept in five places of
which one is type-checked), but the work still did not fit: 128 rows for 10
candidates, about 380 diffs if every row had its three commits read, so
most verdicts rested on subjects after all. What it ran into:

- **Hunks for every row** was the cost, and clusters had no early stop.
- **No command listed a run's rows.** The agent parsed the printed tables,
  and nothing said when two rows are the same.
- **`commits` read the history again on every call**: 65 rows took more
  than two minutes. It did not mark the broad commits the steps set aside.
- **The run on everything kept the bots**, so a cluster of Dockerfiles had
  a `recent` of 16 of which two were people's commits, and the ranking had
  two numbers to choose from.
- **Lists cut short**: ten suffixes (a language with few files was missed),
  eight skipped commits.
- **A directory named `spec` was marked as tests.**
- **A file that used to be generated** is marked by what it is today.

A blind run of the dependency skill found one more: with a path, the
history lost every commit from before a file was moved under that path.

### The fourth blind run

A fresh agent followed the third draft on the monorepo: 88 rows listed, 73
after merging, 20 settled from subjects, 11 joined, 13 open and all 13 read
in hunks, 10 left by the stop rule, 7 candidates. The two passes fitted the
session. What was still wrong, and is changed since:

- **A broad commit was one behind ten listed pairs**, and five files that
  change together make ten pairs: a third of the kept commits were broad,
  and the rule "only broad commits: `common cause`" settled rows that had
  eight focused commits. Broad now means pairs in three or more groups
  (14 of 817 commits on the same run), and the listing shows a broad
  commit with a mark instead of hiding it.
- **`rows` left out the pairs within a group** when a run had several.
- **Hotspots had no cap**: two reasons with two diffs each for all of them.
- **The share of subjects that name an issue** counted the pull request
  number a squash merge adds, which is no reason for `--issue`.
- Smaller: the JSON kept 200 skipped commits and said it had all; the bot
  caution did not name the bot; "read only History read" cannot be done.

### Locality, and what tells you

The user's own measure of good code is locality: "if I change this piece of
code, do I need to account for the rest of the function, module or
package". The research note found that it is an old notion with a name,
that the measures with a precedent count what a change touched and not
what the code looks like, and that static measures of dependency did not
track where changes went. So the view is counted from the kept commits,
here, and not from the imports.

The first draft of the view was run by hand on the two repositories. On
the monorepo's code run, 23% of 838 commits stayed in one file and 82% in
one service; the first files of the table were the frontend's hand copies
of the control service's variables, which the third blind run had found as
pairs. On the workspace 59% of 153 commits stayed in one crate.

"What tells you?" was in the skill already, inside the `registry` verdict
("leave when the compiler or a test fails on a missed entry"). It is now
asked of every candidate.

### The fifth blind run

A fresh agent followed the skill with the first draft of both additions on
the monorepo, at three grains: 192 rows listed, 137 after merging, 5
candidates, about 70 tool calls of which 9 for locality.

- **The locality rows gave no new candidate.** Of 30, 16 joined a row by
  the first draft's rule and 13 were judged: one made a finding sharper (it
  named the file where a pair of groups is tied), two were observations
  that were left.
- **The rule for joining was wrong.** A locality row took the verdict of
  any row that named its file: a hotspot's `follows others` for a file
  whose reach was the one tie a pair of groups had as a candidate, `kin`
  from a pair with its test, a row that was itself not judged. The script
  now names the pair or cluster that holds the file together with where
  most of its reach went, and nothing else joins. On the same three runs
  that ties 19 of 30 rows and leaves 11 to judge.
- **The hotspot verdicts did not fit a reach that is spread.** Step 7 has
  its own short table now, made of verdicts that exist.
- **"What tells you?" took two to nine tool calls a candidate and no
  answer was `not looked`.** For one candidate the looking found that a
  hand copy lacks two names its source gained in a named commit; the names
  are indeed absent from the copy, and whether the copy needs them only
  the team can say. What the wording lacked: an answer for a check that
  generates a file again and compares, which side is forgotten, and a tie
  whose parts differ.
- Not about the additions, and still open: items 17 to 22 below.

### The sixth blind run

A fresh agent followed the corrected additions on the Rust workspace, at
two grains: 99 rows listed, 64 after merging, 4 candidates, about 45 tool
calls of which 3 for locality.

- **Again no locality row gave a new finding.** Nine of ten rows of the
  crate run were tied to a row by the listing; six were judged, four of
  them as `common cause`.
- **Two of the nine ties were wrong.** The listing took a pair of files
  for the tie when the pair shared 14 of the 34 commits that reached the
  other crate, and once when the partner was a test. It now names a pair
  or a cluster of groups only; in a run with one group, of files.
- **More than half the commits were broad** in the run inside one flat
  crate, with its files named into groups (46 of 89). The first pass had
  settled eight pairs by the mark, some of them ties that mattered, and
  step 7's first line gave every locality row the same verdict. The script
  now notes when more than a fifth are broad, and the steps settle
  nothing by the mark in such a run.
- **"What tells you?" changed one proposal**: share two constants before
  moving code. It was answered for one candidate of four, since three were
  hotspots, which have no other side. The agent asked it of every open
  row, as the item's place in the list said; the verdict now comes first.
- **Two grains gave 60% and 27% in group**, and nothing said which answers
  "how local". Each answers for its own groups; step 7 says so.
- Not about the additions, and still open: items 23 to 25 below.

### The first word from someone who knows the code

The user read the reports of the fifth and sixth runs (2026-12-29). The
monorepo's five candidates: all valid, all small, worth changing only when
the code is touched anyway. The workspace's four: more promising, and in
need of more investigation.

Looking further into those four, with the dependency scan beside the
history, showed what the report had not: its three files with "several
reasons" are one pattern. Each holds a thing of the game and something
the others come for (shared state and helpers in the crate's root, a kit
of paints in one room's file), and so do two files the review never
listed, because what they share seldom changes. The review judges row by
row and has no step that asks what the candidates have in common; it also
gives a candidate no size, so a reader cannot tell a change worth making
for itself from one to make in passing.

## Testing a change

1. `just check` runs `tests/test_cochange.py`: it builds a small history in
   a temporary directory (a rename, a sweep, a bot, three files that always
   change together) and checks the counts. Add a case there for every
   change to what the script counts or prints in its JSON.
2. **A change to the script's tables**: run `mine` on a repository with a
   real history and read the output as an agent would. This repository's
   own history is short and mostly one file per commit; a repository with
   several services and some years is a better test.
3. **A change to the steps**: have a fresh agent, on a cheaper model than
   you would use yourself, follow the skill on a repository it has not
   seen, with the repository read-only and the output elsewhere. Ask for
   the number of rows listed and of candidates, and for where the skill was
   unclear or made it do work that gained nothing. Look at whether the
   candidates rest on commits it read, and whether the rows without a
   finding have a verdict from the table. Run it at most twice for one
   change: tuning the steps until an agent finds what you expected proves
   nothing.

## Decisions so far

- **The script counts, the agent reads.** The first study verified every
  coupling against the change reports [Gall98], and no number tells a test
  with its code from a copy. Every verdict needs commits that were read.
- **A row is a place to read.** The evidence is correlation, and much of it
  restates how often a file changes [DAmbros09; Graves00]. The skill says
  so in its first paragraph, and the report says what each candidate rests
  on.
- **Groups, and pairs that cross them.** Co-change across a module boundary
  is the part with evidence, at the level of low packages, not top-level
  ones [Kouroshfar15]. Hence the group as the unit, set by the agent to
  what the team would name, and a table of its own for pairs across groups.
- **code-maat's measure and defaults**: degree as shared commits over the
  two sides' average, five commits each, five shared, 30%, change sets of
  at most 30 files. They are conventions; the script prints the raw counts
  beside the degree and the two shares `a>b` and `b>a`, which tell a file
  that is dragged along from one that everything touches.
- **Renames are followed** by reading the log newest first and mapping
  every old name to today's. code-maat's recommended log drops renames; on
  the workspace one commit moved 171 files and would have cut every
  history in two.
- **Only files that exist at HEAD count**, and only text. The review is of
  the code as it is.
- **Clusters fold pairs.** Eight Dockerfiles that change together are 28
  pairs; listed as pairs they filled the table.
- **Bots are reported, and skipped once the agent says so.** A fifth of the
  monorepo's commits came from a dependency bot. The first drafts kept them
  in the run on everything; that gave every count two meanings, so the
  commit filters are now the same in every run.
- **Two kinds of run**: everything once, then code only per grain. Build
  and configuration files drown the code at the level of services.
- **Two passes.** `rows` prints every row with the subjects of its newest
  commits, broad ones set aside. The first pass gives each row its sentence
  and settles what subjects can settle; hunks are read only for the open
  rows, ten per run at most, the highest `recent` first. The first study
  read every pair's commits [Gall98]; an agent that is asked to and cannot
  reads none and says it did some.
- **`rows` and `commits` read the run's file**, which holds every kept
  commit with its files. Nothing is mined twice, and both answer at once.
- **A broad commit is behind pairs in three or more groups**, or, in a run
  with one group, pairs made of ten or more files. Both numbers were chosen
  on two repositories. Counting pairs alone marked every commit of a set of
  five files that belong together.
- **A broad commit is marked, not hidden**, and no row is settled by a
  count of them: the agent reads what the broad commits were first.
- **Hotspots get two passes too**, with five read in hunks.
- **A path selects files, not commits.** The whole log is read and the
  files under the path today are kept, so a moved file brings its history.
- **A hotspot is in the top share by commits and by lines, both.** A product
  of the two put an 88,000-line dashboard file first. Churn is the part
  with evidence [Graves00; Nagappan05]; the size beside it is a convention
  for where effort goes.
- **Broad commits are listed, and `common cause` is a verdict.** See the
  blind runs above. The pairs a broad commit makes are not dropped: it may
  be the one real change to something many files share.
- **`recent` is the rank.** Shared commits among the newest third of the
  kept commits, printed per pair, cluster and hotspot.
- **A list that can be left early.** Ten rows per table, and a table may be
  left after five rows in a row without a finding of their own.
- **`kin` is a test with its code and a generated file with its source,**
  no more. For an interface with its implementation there is no source
  that calls the coupling expected, and one that calls it costly [Mo19].
- **`hidden dependency` is a verdict reached by reading.** No study tests
  whether co-change without a dependency is worse than with one, and most
  co-changing pairs have none [Ajienka17].
- **The skill assumes nothing about where it is installed.** It names the
  diagram skill only as "when the service has a functional architecture
  diagram".
- **Locality is counted from commits, not from the code.** The measures
  with a precedent are the number of components a change affected and the
  share of changes inside one component [EppingLott94; Bouwers11]. Static
  coupling tracked the effort of finding what to change, not where changes
  went, and most dependencies never showed as a change together
  [EppingLott94; Cataldo09]. A reach computed from imports was considered
  and dropped for that reason.
- **Three shares, cumulative**: in one file, in one directory, in one
  group, for the run, per group and per file. A `--groups` file can name
  groups finer than a directory, so the three are counted apart and need
  not nest.
- **A test, a document and a generated file are no reach.** A team that
  changes a test with every change would otherwise have no commit in one
  file, and with a `tests` directory beside the code none in one group.
  The mark goes by path, as everywhere in the script. `alone` in the
  Groups table still counts every counted file; the locality table says
  what it counts.
- **No level and no caution for a share.** No source gives one that is
  good or bad, wide changes are also large ones [MockusWeiss00; Kamei13],
  and the experiments on whether modular code is cheaper to change
  disagree [Daly94; Ramasubbu12; Arisholm01]. The report carries three
  fixed sentences that say so.
- **The file table is ordered by a count, `beyond`,** not by a share: five
  of five is no more than an anecdote. In a run with one group, beyond
  means beyond the file; else a crate whose files lie in one directory
  would show nothing.
- **A locality row joins the row that names its tie, and only that.** The
  listing says so where a pair or a cluster of groups above holds the
  file's group together with the one place most of its reach went to: a
  place in half or more of the commits that reached beyond, with no other
  place half as often. In a run with one group the same holds for files.
  Such a row is the tie seen from one file, and its commits are not listed
  again. What is left to judge is a reach that is spread, or a tie under
  the pair thresholds. A pair of files does not stand in for a reach to a
  group: it covered 14 of 34 commits where that was tried.
- **The figures are the view; the rows are few.** In two blind runs the
  rows found nothing the pairs had not, and once named the file where a
  pair of groups is tied. Five are judged per run at most.
- **The verdict comes before "What tells you?"**, which is asked of
  candidates. A hotspot has no other side and gets no answer.
- **A run where more than a fifth of the commits are broad settles nothing
  by the mark.** The fifth is a guess between 2% (services of a monorepo)
  and 52% (files of one crate as groups).
- **"What tells you?" is asked of every candidate and settles none.** It
  changes the remedy (something that tells, before a move of code) and
  breaks a tie in the rank. The split between a tie the tools report and a
  silent one is an argument: the nearest studies are of compiler checking
  in new code and of ties outside the code [PrecheltTichy98; Cataldo09],
  and none compares the two for one tie. The answer is read, never run,
  and `test` means a test was found, not that it fails.

## Open work

1. **No run with a user.** Every run so far decided the groups, the filters
   and the period itself. The user has read two reports since; see above.
   Two things follow that are not built: a line per candidate that says
   whether it is worth a change of its own or one to make in passing, and
   a last step that asks what the candidates have in common.
2. **The last corrections have not been followed by an agent**: the tie
   by groups only, the note on broad commits, the verdict before "What
   tells you?". Six runs were spent on this skill, two of them on the
   locality step; the next change to the steps should come from a run with
   a user.
3. **Hotspot reasons are sorted by hand.** `git log -L` does not take the
   run's filters and breaks on renames; a listing of which functions each
   commit changed would do most of step 6.
4. **Grouping by time.** `--issue` joins commits that name the same issue,
   `--merges` takes a merge as one change. Where neither fits (small
   commits with no issue named), studies use a window of time per author;
   the script has none.
5. **`--max-files` is one number.** The sources use anything from 8 to 100
   and say it depends on the project; the script prints the median and the
   commits left out, and leaves the choice to the agent.
6. **Thresholds on a short history.** On 169 commits the defaults still
   gave rows, but every share rests on small counts; whether the verdicts
   on such a history are worth anything has only been tried once.
7. **A cluster is listed with the commits that touch three of its
   members**; `commits` still takes two sides.
8. **No sample history in `examples/`.** `examples/greenhouse` has one
   commit. The script's tests build their own history; a change to the
   steps can only be tried on a repository from elsewhere.
9. **The join with dependencies** lives in the dependency skill's script
   (`--cochange`). This skill's step 5 still asks the agent to search each
   side for the other's name by hand.
10. **A mark follows the file as it is today.** A file that was generated
    for most of its history and is now written by hand looks like a hidden
    dependency of its former source.
11. **Seen through a path, a sweep can pass `--max-files`**: only the files
    under the path are counted.
12. **Verdicts with a gap**: a `follows others` hotspot names something
    that may have no row of its own, and ranking by `recent` is two lists
    (pairs, hotspots) with no rule for putting them in one.
13. **No radius inside a file.** The user's question starts at the
    function. Which functions a commit changed needs the hunks (see 3); a
    commit that changes two functions of one file counts as in file.
14. **Locality of named changes.** The other measure with a precedent takes
    changes that are likely and asks what each would touch [Parnas72]. The
    skill counts only the changes the history has.
15. **The cost of finding out is not counted.** The source that names
    locality kept "isolation effort" beside it: the effort to find what
    must change [EppingLott94]. A history shows what was changed, not how
    long it took to know.
16. **Unread sources.** Rombach 1987, which may hold the earliest
    definition of locality as a measure, was read as an abstract only; the
    research note lists the others.
17. **`recent` is a run's own.** The newest third starts at another date
    in every run, and step 8 ranks across runs by it: one file had 9 in
    one run and 18 in another.
18. **A row whose shared commits are all broad** is settled as `common
    cause` by the first pass. Inside one service, at the grain of its
    modules, that settled pairs of groups with some twenty recent commits.
19. **One verdict per row** does not fit a pair of groups with two ties,
    and no verdict fits two files of one abstraction in one directory:
    `one feature` asks for different groups.
20. **Caps that do not say per run or in all** (five hotspots), and a
    merge rule that does not say whose numbers a merged row keeps.
21. **Work that gained nothing**: the first five broad commits described
    per run, a line in `rows.md` for every merged row, twelve of the
    everything run's clusters that the code runs list again, hunks for
    hotspots whose subjects had said it.
22. **Three grains** left the largest part of the largest group without a
    run of its own, against the script's own `NOTE`; and `mine` lists
    eight skipped commits where step 1 needs the largest features.
23. **What a broad commit is depends on the grain.** With files named into
    groups, half the commits are broad. The note keeps rows from being
    settled by it; a meaning of broad that holds at every grain is not
    found yet.
24. **"In dir" says nothing in a flat directory**, and the table prints it
    all the same.
25. **Smaller, from the sixth run**: `rows` repeats the subject of a broad
    commit under every row; "judge the third file once" (`common cause`)
    has no row, no cap and no place in the report; no verdict fits two
    test files that change together.
