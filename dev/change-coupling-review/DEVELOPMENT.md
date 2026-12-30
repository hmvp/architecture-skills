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
it too. `research/restructuring-evidence.md` has it for commits that only
move code, for files that were split, and for what is known of co-change
after a restructuring.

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

### After the fix, it finds them again

The user restructured the workspace's largest crate along the candidates,
some thirty commits in a day, and had another session run the review
again (2026-12-29). Their remark: "if you fix them, it still finds them".
With the same options, cut off before that day and after it: 40 file pairs
before and 248 after, no broad commit of 84 before and 62 of 116 after,
and the newest third began on the day of the work. Three causes:

- A commit that moves code out of a file touches every file that used it,
  and counts as those files changing together once more.
- The candidates are ranked by `recent`, and the newest commits were the
  fix.
- Renames are followed, so the old commits stay with the file they were
  made in, whatever is left of it: 58 commits for a file of 129 lines that
  had 2,443.

The only defence was `stale`, which asks for `recent` 0.

The other session's remarks, as the user passed them on. It weighed them
itself: one repository, nine days, one author, and a second run in which
it carried verdicts over and judged rows from subjects.

1. Three hunks misled it: for one pair it named a building kit as the
   remedy, and of the 17 shared commits 7 were about physics and 3 about
   the kit. Now every shared commit of a candidate is sorted.
2. Nothing spoke of an earlier report. It made up a status per old
   candidate, and found that table the most useful part. Now
   `references/rerun.md`.
3. History stays with a file that was split. Now "Moved code".
4. Restructuring commits are neither sweep nor feature; leaving 19 out
   took one long `--skip-subject`. Now `--skip-commits`.
5. A remedy should be held against the past commits, and against what it
   adds. One of its candidates was tried in two ways by yet another
   session, and both added more code than they removed. Now item 6 of step
   5, as an estimate.
6. A rule from the user ("rooms describe, puzzles follow") changed which
   candidates mattered, and no step asked for one. Now the first thing in
   step 1.
7. Findings from reading the code had no place. Now "Seen while reading".
8. Bookkeeping: the same pairs in several runs, the broad mark on more
   than half the commits, and a locality step that took room and changed
   no decision. Now one listing for all runs, no mark where it says
   little, and locality rows on request.

It asked to keep "What tells you?", which found the one tie nothing
guards, the `CAUTION` lines, and the end at candidates.

Items 3, 4 and 8 the blind runs had shown too; 1, 5, 6 and 7 were new. The
mark is this session's addition.

The research note found no study that takes restructuring commits out of
co-change counts, no measured effect of a split on hotspots or file pairs,
and nothing on how long to wait. So the filter, the mark and "too early"
are argued, and said to be.

### The seventh blind run: a rerun

A fresh agent followed the new steps on the workspace as a rerun, with the
sixth run's report as the earlier one: 76 rows listed, 21 marked by the
listing as one row with another, 12 read in hunks, 12 verdicts carried,
20 commits left out as restructuring, about 48 tool calls. Of the four
earlier candidates it found two solved, one partly and one open, from the
code; the open one is its only candidate. Nobody who knows the code has
read that report.

- **The mark was the newest restructuring commit, which was the head.**
  Every `since` was `0 (0, 0)`, every line on the history "too early", and
  the ordinary commits made after the earlier report counted as before. On
  a rerun the mark is now the earlier head: tried by hand on the same
  repository, 13 commits are kept since it.
- **Carrying by the date of `last` carried nothing**: the report, its head
  and the restructuring were of one day. A row is now carried when it has
  no shared commit since the mark.
- **The earlier `--groups` file named paths that were gone.** The steps
  now say to write it anew with the same names, and which figures still
  compare.
- **No rule settled a row about a file whose code had moved**, though
  "Moved code" answered it: such rows went to the second pass. Now
  `stale`, with the report listing them apart, since the tie may have
  moved with the code.
- **Reasons were sorted for candidates the code showed as dealt with**,
  some 130 commit lines for nothing. Now only for `partly` and `open`.
- **A pair of groups of one file each** was not seen as the pair of files
  another run lists. Now it is.
- In the script's output: two counts of files that did not match, lists
  cut at eight with no "and more", reasons cut mid-word. Changed.
- Still open: items 32 to 35 below. Its shortcuts, by its own account:
  restructuring commits sorted by their subjects, reasons sorted from
  subjects and function names, hunks read as their headers.

These corrections have not been followed by an agent.

## Testing a change

1. `just check` runs `tests/test_cochange.py`: it builds a small history in
   a temporary directory (a rename, a sweep, a bot, three files that always
   change together), and a second one in which a file is split, and checks
   the counts. Add a case there for every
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

- **Restructuring commits are left out by name, each with its reason.** A
  pattern over subjects was long and unsafe, and a hash cannot match the
  wrong commit. The file reads as `.git-blame-ignore-revs` does, so a
  repository's own list of sweeps serves. A named commit still passes its
  renames on. No study tests the filter [research note, question 1].
- **A mark, and counts since it.** `since` is printed as the shared commits
  and each side's commits, `0 (12, 9)`: whether nought means "gone" or
  "nothing yet" is in the two numbers, and no threshold says which. The
  one note the script gives uses a number it has already: fewer commits
  kept since the mark than `--min-shared`. On a rerun the mark is the
  earlier report's head, not the end of the restructuring: the end may be
  the newest commit, and then nothing is since.
- **A status rests on the code, the history stands beside it.** A pair
  that is no longer listed may have new files, renamed files or untouched
  ones; one case found low co-change after a refactoring and others found
  the reach of changes go up [Ratzinger05; Kim14; Geppert05].
- **A file's size over time is added up from each commit's lines**, read
  with renames as a delete and an add and joined by the rename the main log
  found. "Lost more than half, and a hundred lines" was chosen on one
  repository. `as it is` counts the commits after the file was last twice
  as long, which says more than a date: a file that was split long ago has
  most of its history as it is.
- **New files are named whether or not a commit of theirs was kept**: after
  a restructuring whose commits are left out, the new files have none.
- **Every shared commit of a candidate is sorted by reason**, after the
  verdict, forty at most. Three hunks stay the way to a verdict: sorting
  all commits of every open row was the cost the third blind run could not
  pay.
- **A remedy is held against the sorted commits**, as a count and as what
  it adds. Both are estimates, since the review writes no patch.
- **The rule of the code is asked first**, and each candidate says how its
  remedy stands to it. It ranks nothing.
- **Findings from the code alone have a section, five at most**, after the
  candidates and said to rest on no count.
- **One listing for all runs.** A row is marked as one with an earlier row
  when it names the same two files, the same hotspot, a cluster inside
  another, or when a pair of files holds half or more of the commits its
  two groups share. The half replaces "a pair of files that the pair of
  groups lists as touched most often", which a pair with 14 of 34 passed.
- **Where more than a fifth of the commits are broad, the listing leaves
  the mark out.**
- **Locality rows are judged on request.** Four runs judged them and none
  gained a finding. The figures stay, and with a mark they are printed
  before and since.
- **The rerun and the locality rows are files of their own**, since only
  some reviews reach them.

## Open work

1. **No run with a user in the session.** The user had another session
   run it twice and passed its remarks on; see above. Still not built: a
   last step that asks what the candidates have in common. The line that
   says whether a candidate is worth a change of its own is now two
   estimates (commits saved, what the remedy adds), and nobody has said
   whether those answer it.
2. **Counts with and without the restructuring commits.** The research
   note asks for both to be printed. The script prints what it left out;
   the other count takes a second run.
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
   members**; `commits` still takes two sides, so a cluster's reasons are
   sorted for its two members with most commits.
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
26. **Did the restructuring do what it was for?** The research note's
    measure: take the later commits that make the kind of change it was
    meant to keep in one place, and count what they touch. The rerun gives
    a status from the code and prints `since`; it does not pick those
    commits out.
27. **Sizes over time are an estimate.** The log is read by date, so on a
    history with branches the sum of lines can be off, and "small since"
    with it.
28. **An ordinary commit made between two restructuring commits** counts
    as since the mark on a rerun, on code that was half moved. The steps
    ask the agent to read its date against theirs.
29. **`recent` after a restructuring.** With the restructuring commits
    left out the newest third reaches further back, and still ranks ties
    that the restructuring ended. Only `since` tells, and only later.
30. **Chosen numbers with one repository behind them**: forty commits
    sorted per candidate, half of a pair of groups for one row, a hundred
    lines and a half for a shrunk file, five findings from reading.
31. **A hotspot is in the top by lines too**, so a file that was split
    drops out of the hotspots while its pairs stay listed.
32. **`follows others` settles a hotspot too easily.** Almost every file's
    subjects name things it follows, and in the seventh run every hotspot
    but the earlier candidate was settled so with nothing read. Against
    it stands item 21: hunks read for hotspots whose subjects had said it.
33. **Rows of a rerun are matched to the earlier rows by hand**, from the
    files they name. The script could take the earlier run and do it,
    following renames.
34. **Whether a commit only moves code rests on its subject** unless the
    agent reads the diff. The script has each commit's lines added and
    deleted per file and could say which commits moved about as much as
    they added.
35. **Smaller, from the seventh run**: the everything run gave no row and
    nothing reads it then; the note on files that match no rule of a
    `--groups` file reads like an error where `--depth` is meant to take
    the rest; "reaches" is the same number for almost every file of a run
    with one group.
