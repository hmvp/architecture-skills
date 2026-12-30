---
name: change-coupling-review
description: >-
  Change coupling review: mine a repository's git history for files and
  modules that keep changing together and for hotspots, read the commits
  behind each, and judge what it says about where the boundaries are. Use
  when asked what changes together, for change coupling or hotspots, how
  local changes have been, whether the history shows a boundary in the wrong
  place, to rank refactoring candidates by what they have cost so far, or to
  see what became of an earlier review's candidates.
metadata:
  status: experimental
---

# Change coupling review

Two files have **change coupling** when commits keep touching both. The
history then shows what the code's structure may hide: a **decision** that
lives in more than one place. The script counts; you read the commits behind
each row and name that decision.

A row is a place to read, never a fault by itself. Files that change
together have more defects, across module boundaries above all, but that is
correlation, and much of it is only that they change often [DAmbros09;
Kouroshfar15; Graves00]. No study shows that acting on a pair lowers
anything. So the numbers rank what to read, and a verdict rests on commits
you read: the method since the first study [Gall98].

`<skill>` below is the directory this file is in, wherever the skill is
installed. The script needs Python 3 and git, reads the repository and writes
only the file `--json` names. Output goes to the directory the request names.
When it names none, use `change-coupling/<scope's name>/` inside a directory
the repository keeps out of git (`target/`, `build/`, `out/`) and say where
it is.

    python3 <skill>/scripts/cochange.py mine [options] --json <run>.json [path ...]
    python3 <skill>/scripts/cochange.py rows [--clusters <run>.json] --from <run>.json [--from ...]
    python3 <skill>/scripts/cochange.py commits --from <run>.json A [B]

`mine` prints the tables of one **run** and writes it. `rows` lists the
rows to judge of the runs it is given, each with the subjects of its newest
commits. `commits` lists every commit behind one row; A and B are files,
directories or groups. `--help` lists every option.

## Words

- **Group**: what the review treats as one module, the thing the team would
  name when asked for the parts: a crate, a package, a service. By default a
  file's directory; `--depth N` cuts it to the first N path components, and a
  `--groups` file names groups by glob.
- **Kept commit**: a commit the script counts. It leaves out merges, commits
  that touch more than `--max-files` counted files, and what you skip.
- **shared**: the kept commits that touch both sides of a pair. **recent**:
  those among the newest third of the kept commits.
- **degree**: shared as a share of the two sides' average number of commits.
- **a>b**: the share of a's commits that also touch b. The table puts the
  side with fewer commits first, as a.
- **alone**: the share of a group's commits that touch no other group.
- **Cluster**: three or more files, or groups, linked by pairs of a high
  degree. The pairs inside it are not listed again.
- **Broad commit**: a commit behind many of the listed pairs: it changed
  something many files share. The script lists them.
- **Hotspot**: a file with many commits and many lines. Where effort goes;
  how often a file changes predicts defects better than its size does
  [Graves00; Nagappan05].
- **Locality**: how far a change reaches, which is what else had to change
  with it. It is counted over **code**: the counted files with no `[test]`,
  `[doc]` or `[generated]` mark.
- **in file**, **in dir**, **in group**: the share of a unit's commits whose
  code is one file, lies in one directory, lies in one group. A unit is a
  file, a group or the whole run.
- **beyond**: a file's commits that also touched code in another group. In a
  run with one group: in another file.
- **Restructuring commit**: a commit that changes where code is and not
  what the program does: it splits a file, renames a module, regroups,
  folds two copies into one. It changes many files that share nothing but
  the move.
- **Mark**: the commit to count anew from: the one that ended a
  restructuring, or on a rerun the head of the earlier report. **since**:
  what a table counts after the mark: `0 (12, 9)` is a pair with no shared
  commit since, of the 12 and 9 commits its sides had.

## Steps

### 1. Scope the review

**Ask what the code is meant to be**: the rule it is organised by, in a
sentence or two: what the parts are and which may know which ("rooms
describe, puzzles follow"). Ask the user; with no one to ask, take it from
the README, the architecture notes or the decision records, and say where
you found it. Write it down, or write that none is stated. Step 9 holds
every candidate against it.

**Look for an earlier report**: one the request names, or a `report.md` in
the output directory. With one this is a **rerun**: follow
`<skill>/references/rerun.md` from here on, beside these steps.

Run `mine` on the scope with no other option; of its output, only **History
read** matters yet. Then decide each of these, and write one line of reason per choice for the
report:

- **Paths.** One service, or the whole repository. Coupling between two
  services shows only when both are in scope. A path counts the files that
  are under it today, with the commits from before they were moved there.
- **Period.** The whole history, unless the code was rebuilt since: then
  `--since` the rebuild. Renames are followed, so a move alone is no reason.
- **What one change is.** The script takes a commit as one change. Where
  most subjects name an issue (`ABC-123`) and one issue takes several
  commits, give `--issue` the pattern of the issue's name: its commits then
  count as one change. A number at the end of a subject (`#123`) is a pull
  request that was merged as one commit: nothing to join. Where the team merges a branch of small commits per change, add
  `--merges` instead: each merge on the main line then counts as one.
- **Commits to leave out.** Read the subjects of the largest commits left
  out. A sweep (formatting, a rename, a licence header, a tool's settings in
  every project) belongs out. A feature that was left out for its size is a
  loss: when several are, raise `--max-files` to the size of the largest
  feature you want in, 100 at most, leave the sweeps under that size out
  with `--skip-subject`, and say so. A sweep that stays in shows in step 5
  as a broad commit. Leave out a bot's commits with
  `--skip-author` and a kind of commit with `--skip-subject`; the script
  lists what it skipped, so check that list.
- **Restructuring commits.** They are neither sweep nor feature. Write each
  in a file, the commit and its reason on one line, and give the file as
  `--skip-commits`; a repository's `.git-blame-ignore-revs` reads the same.
  A commit that also changes what the program does stays in: say which
  did. Where a subject does not tell, `git show --stat <commit>` does.
  That a move says nothing about what must change together is this skill's
  reasoning, and no study tests the filter: report how many you left out.
- **The mark.** Where the code was restructured within the period, give the
  commit that ended it as `--mark`. On a rerun the mark is the earlier
  report's head.
- **Files to leave out.** The line "Counted, by suffix" and the Groups
  table show what is in. Data, notebooks, dashboards, vendored code and
  generated files go out with `--exclude`. A `[test]` or `[generated]` mark
  goes by the file's path and first lines as they are today.

A history of a few weeks, of one author, or of fewer than a hundred commits
shows how the code was built more than what it costs to change. Go on, put
the `CAUTION` line at the top of the report, and call every candidate weak.

Done when the rule of the code is written down or said to be absent, every
`CAUTION` line is either gone or written down for the report, and every
filter has its line of reason.

### 2. Choose the grains

A **grain** is one choice of groups. Set `--depth`, or write a `--groups`
file, until the **Groups** table lists the parts the team would name: that
is the first grain. Add a grain inside each group that a `NOTE` under the
Groups table names, and inside the group the request is most about: give
that group as the path, with groups that are its own parts (its
directories, or its files named in a `--groups` file when it is flat).
Three grains at most; name in the report the groups that got none.

Done when every group of every grain is a name the team uses for a part, and
the script reports no file that matches no rule of a `--groups` file, or
you can say why each such file is left to its directory.

### 3. Mine

1. **Everything, once**, at the first grain: the commit filters of step 1,
   and no `--only` or `--exclude`. This run shows how the repository is
   kept: copies of a build file, a tool's settings in every project.
2. **Code only, once per grain**: the same commit filters, and `--only` the
   code's suffixes or `--exclude` the rest.

Every run gets the same `--skip-commits` file and the same `--mark`. When
the pair tables of a code run show fewer than five rows together, lower
`--min-shared` to 3; below that a pair is an anecdote.

Done when every run is written with `--json`, and no code run has a
`CAUTION` you have not explained.

### 4. List the rows to judge

    rows --clusters <everything>.json --from <code>.json [--from <grain>.json ...] > rows.txt
    the same with --index > rows.md

`rows` prints, for the everything run, its file clusters, and for each code
run its clusters, the first ten of each pair table and the first ten
hotspots. A row has its run's name before its own (`code:P4`) and the
subjects of its newest commits under it.

A row that says "one row with `code:G2`" is that row seen again: the same
files in another run, a cluster inside another, or a pair of files that
holds half or more of what its two groups share. It gets no verdict of its
own; its counts are the narrower ones, which step 9 ranks by. `--index`
prints one table line per row, with the row each is one with: keep it as
`rows.md` and write the verdicts in it. No row leaves it without a verdict
or the row it is one with.

**Read "Moved code"** in each code run's output before you judge. A file in
its first list lost most of its lines: of its commits, only those under `as
it is` are about the code it still holds, and the listing says so again
under every row that names it. Its second list is the files added lately
that have too few commits: no row can name them, whatever they are tied to.

Done when `rows.md` has a line for every row, and you have read each code
run's "Moved code".

### 5. Judge each pair and cluster

**The broad commits first**, once per code run. A broad commit is behind
pairs in three or more groups (in a run with one group: pairs of ten or
more files); the listing marks it `[broad]`. For the first five rows of
"Commits behind many of the file pairs", read the subject and `git show
--stat <commit>`, and write down what each changed that so many files
share, and whether it was a sweep. Where the script notes that more than a
fifth of the kept commits are broad, the groups are so fine that the mark
says little: skip this. The listing of that run leaves the mark out.

**Then a first pass over every row, from the subjects in the listing.**
Finish the sentence "Both change when ...", in the domain's or the
technology's words: "... a new field type is added", "... the base image is
updated". Then sort the row:

- **Settled**: the listing alone gives a verdict without a finding. Every
  shared commit broad, in a run whose listing has the mark: `common cause`,
  or `noise` when those were sweeps. A
  test and what it tests, a generated file and its source or the types it
  is generated against: `kin`. Every subject a different ending,
  and neither side a file everything passes through: `noise`. `recent` 0
  and a subject that says the tie was ended: `stale`. With a mark: no shared
  commit since it, five or more commits on each side since it, and a
  restructuring commit whose reason names the tie: `stale`. A side that
  "Moved code" lists with fewer than five commits `as it is`: `stale` too,
  as "the code moved"; name the file it went to where a restructuring
  commit says so. Whether the tie lives on there the history cannot say
  yet: the report lists these rows apart.
- **Joins**: the sentence is that of an earlier row. One finding, its rows
  listed.
- **Open**: everything else. These go to the second pass.

Go down each table in order. When five rows in a row are settled or join an
earlier one, the rest of that table may be left: say in the report at which
row you stopped.

**Then a second pass over the open rows**, the highest `recent` first, ten
per run at most; an open row beyond ten is reported as not judged. Per row:

1. **Read the hunks** of three shared commits, or of all when there are
   fewer; broad commits and the one that created the files last
   (`commits --from <run>.json A B` lists all;
   `git show <commit> -- <a> <b>`, with the names it gives under "named
   then" where a file was renamed since): a subject says what was wanted,
   the hunks say what the two files had to do about it. Correct the
   sentence "Both change when ..." by what you read.
2. **Is it still so?** Look at `recent` and `last`, and at the code as it is
   now: a later commit may have moved the decision to one place (`stale`).
   With a mark, `since` says whether the tie showed again; `0 (1, 2)` says
   nothing yet, so the code decides.
3. **How are the two tied in the code?** Search each side for the other's
   name (an import, a call, a type, a path) and for a string both contain.
   One uses the other, or neither does: the verdict table asks.
4. **Give the verdict**, with the commits you read.
5. **For a candidate: sort every shared commit by reason.** Three hunks may
   have shown you the smaller reason. `commits --from <run>.json A B` lists
   all shared commits: put each under the decision it took, from its
   subject, and read hunks only where a subject does not say. Of more than
   forty, sort the newest forty. Write the reasons with their counts
   ("physics 7 of 17, paints 3, each its own 7"). The sentence "Both change
   when ..." and the remedy are those of the largest reason; where you
   propose for a smaller one, say so with its count. For a cluster, sort
   the commits of its two members with the most commits.
6. **For a candidate: hold the remedy against those commits.** Count the
   sorted commits that would have been an edit in one place, had the remedy
   been there: "5 of 17". Name what the remedy adds (a type, a module, a
   parameter on eight functions) and what it takes away. You write no
   patch, so both are estimates: say so. A remedy that saves few of the
   commits, or adds more than it takes away, stays in the report with that
   said.
7. **For a candidate: what tells you?** Take the kind of change most of
   the shared commits made, and suppose the next one is made on the side
   where the decision is taken, and the other side is forgotten. Where
   either side may lead, answer for both ways. Name what reports it, from
   the code and the checks the project runs (its build, what its CI or
   its own check command runs, its tests). You run nothing. Give the
   first answer that holds, and one per part where the parts of a tie
   differ:

   | Answer | It is this when | Name |
   |---|---|---|
   | `none needed` | the other side stays right without an edit | |
   | `compiler` | the build fails, or a type checker the project runs | the type or the name both sides use |
   | `check` | another check the project runs fails: a file generated again and compared, a schema, a snapshot, a lint rule | the check |
   | `test` | a test runs both sides or compares them | the test; it was not seen to fail |
   | `run time` | the program stops or reports an error at start-up or at first use | where |
   | `nothing` | the program goes on with a wrong result | where you looked |
   | `not looked` | you did not look | |

| Verdict | It is this when | What follows |
|---|---|---|
| `noise` | the shared commits follow no decision of the code: a sweep, a bot, commits that bundle unrelated work | skip those commits or files, run again; no finding |
| `common cause` | both change because something a third file offers changed, and both use it | no finding for the pair. Judge the third file once, as `unstable interface` |
| `kin` | a test and the code it tests, or a generated file and its source | no finding. A test that changes with code it does not test is not kin: judge that pair again |
| `stale` | the decision has since been moved to one place, one side no longer holds it, or the work that tied them (a migration) is done | no finding; name the commit that ended it |
| `one feature` | the sides are the parts of one feature in different groups (its data and its view, its handler and its schema, a library and its one user), and each commit changes the feature | no finding where the code is cut by layer on purpose. Candidate `misplaced boundary` where the team would rather have a feature in one place |
| `copy` | each shared commit makes the same edit on both sides, or one side repeats by hand what the other defines | candidate: one source for the copies (a template, a shared base, generation). Compare the two files as they are now to say how much is the same |
| `siblings` | the sides are parallel parts of one pattern (a module per device, a handler per message type) and get the same kind of change | candidate when the change is to what the siblings have in common: move that into the shared part. Leave when each change is to what differs per sibling |
| `registry` | `a>b` is high and `b>a` low for many a: adding a thing means adding a line to b | leave when b only lists, and the compiler or a test fails on a missed entry. Candidate when b holds logic per entry, or one addition means editing several lists that nothing checks against each other |
| `hidden dependency` | both follow one decision and neither uses the other: a format, a name, a string, an order | candidate: make the decision explicit (a shared type or constant, generation, a test that fails when the two drift) |
| `unstable interface` | one side is used by the other and by many more, and a change to what it offers forces changes in its users | candidate: narrow what it offers, or split what changes from what stays |
| `misplaced boundary` | two groups change together more than alone, for decisions of one concern | candidate: give the decision one home: move the code, merge the groups, or cut along what changes |

A candidate stays one only when none of these holds; a row that is left
names which:

- the decision is written down in one place already, and the edits on the
  other side are a line each, or a tool makes them;
- the two cannot be understood apart, so a move would leave a reader both
  to read anyway;
- the code is organised another way on purpose (by technology, by team, by
  the rule of step 1) and the team wants that kept.

**What tells you** changes the remedy, not the verdict. Where the answer
is `nothing` and the tie is still live, the cheapest candidate is something
that tells: a shared type or constant, generation, a test that compares the
two. Put that before any move of code. It is an argument: a tie the tools
report reminds whoever changes one side, a silent one does not. Interface
checking by a compiler lowered interface defects in new code, and failures
went with files that change together more than with files that import each
other [PrecheltTichy98; Cataldo09]. No study compares a reported tie with a
silent one, so the report gives the answer as what you found, not as a cost.

Done when every pair and cluster of `rows.md` has its sentence "Both change when ..."
and a verdict, a mark that it joins a row, or a mark that it was left or not
judged; every verdict says whether it rests on subjects or on hunks; and
every candidate names the commits whose hunks you read, and has its reasons
with their counts, the count of commits its remedy would have saved, and
its answer to "What tells you?" with what the table asks to name.

### 6. Judge each hotspot

The listing gives a hotspot's twelve newest commits. Sort their subjects
by reason for the change: the decision each commit took. Subjects that give
one reason, or name what the file follows, settle the row. Where they give
two reasons or more, the row is open. Read on for the five open hotspots
with the highest `recent`, and report the others as not judged:
`commits --from <run>.json <file>` lists every commit and the groups each
also touched; for the two reasons with most commits, find which part of
the file they touch, from the hunks of two commits each
(`git show <commit> -- <file>`). A hotspot that becomes a candidate gets
items 5 and 6 of step 5: its reasons with their counts, over its newest
forty commits at most, and the commits its split would have kept to one
part.

| Verdict | It is this when | What follows |
|---|---|---|
| `one reason` | the commits follow one decision, and the file is where that work happens | no finding; say the reason |
| `several reasons` | the commits fall into reasons that touch different parts of the file | candidate: split along the reasons; name each with its lines |
| `wiring` | the file sets the others up (a main, a router, a module list) and each feature adds its lines | leave when the lines only wire. Candidate when rules or branches sit among them: move those to the feature's own unit |
| `follows others` | most commits change it because something it uses changed | no finding of its own; name what it follows in the report |
| `data` | the file is data or generated | exclude it and run again |
| `stale` | "Moved code" lists the file, and few of its commits are `as it is` | no finding; say where the code went |

A test file is judged like any other, with the code it tests as its reason.

Done when every hotspot of step 4 has a verdict and its reasons, each with
the commits of the listing counted under it, or is reported as not judged.

### 7. Say how local the changes were

Locality belongs to a change, not to code: the measures with a precedent
count what a change touched, or the share of changes that stayed in one
component [EppingLott94; Bouwers11]. So the script counts it over the kept
commits, and **Locality** in a run's output gives the three shares for the
run, per group and per file. They follow what one change is (step 1): with
`--issue` or `--merges` a change is wider.

**Copy the figures**, from the code run of each grain: the line "Of the N
kept commits that touch code ..." and the table by group. Say with each
what its groups are: two grains answer two questions ("60% stayed in one
crate; inside the largest crate, 27% stayed in one of its parts"). With a
mark, copy the lines "Before the mark" and "Since the mark" too, with their
numbers of commits: of all the figures here, these say whether changes
reached less far after a restructuring, and with few commits since they
say nothing yet.

Changes that touch more files or subsystems fail more often, but that is
correlation, and a wide change is also a large one [MockusWeiss00;
Kamei13]. No source gives a share that is good or bad, and experiments on
whether more modular code is cheaper to change disagree [Daly94;
Ramasubbu12; Arisholm01]. So the figures say where past changes reached,
and nothing is a candidate for its share alone.

Where the request asks where one file's changes reach, judge the locality
rows too: `<skill>/references/locality-rows.md`.

Done when the report has the figures of every code run.

### 8. On a rerun: say what became of the earlier candidates

Give each candidate of the earlier report its status, by
`<skill>/references/rerun.md`. Without an earlier report, skip this step.

### 9. Rank and report

Rank the candidates by `recent`: the shared commits of a pair, the commits
of a hotspot, among the newest third. Take the number from the narrowest
row that names the tie: the file pair before the pair of groups. Pairs and
hotspots are two lists. A candidate with none ranks last however high its
degree. With a mark, a candidate that showed since it comes before one that
did not. Of two that are level, the one whose answer to "What tells you?"
is `nothing` comes first.

The report, as `report.md` in the output directory:

1. The scope, the period, every run's command, and every filter with its
   reason. The rule the code is organised by, and where it came from. The
   `CAUTION` lines that stand. On a rerun, the section "Since the earlier
   report" before all of this.
2. The candidates, ranked:

   | Row | Counts | Both change when | Verdict | What tells you | What would move or change | Commits read |
   |---|---|---|---|---|---|---|

   Counts: a pair's shared, recent, since and degree; a cluster's, as its
   line in the listing gives them; a hotspot's commits and recent. "What
   tells you" stays empty for a hotspot. Under the table, three lines per
   candidate:
   - its reasons with their counts;
   - the commits its remedy would have saved, what it adds and what it
     takes away, marked as an estimate;
   - whether the remedy follows the rule of step 1, goes against it, or the
     rule does not speak of it.
3. The rows with no finding, in the same table, verdict and one line each;
   then the rows left or not judged, by name.
4. Seen while reading: what you saw in the code that no row names, five at
   most, each with its file and line and one sentence. These rest on the
   code alone and no count ranks them: say so above the list.
5. How local the changes were: the figures of step 7 per code run, under
   these three sentences: "These shares describe the commits of this
   period, not the code. No level of them is known to be good or bad, and
   they follow what the team puts into one commit. Nothing shows that
   raising them lowers defects or effort."
6. Where the history no longer fits the files, per code run: the files
   that lost most of their lines, the largest twelve of the files added
   lately, the rows settled as `stale` because the code moved, each with
   where it went, and the restructuring commits left out. Under them: "A
   tie may have moved with the code. The history cannot show that yet."
7. What this history cannot show, as far as it applies here: a file that
   was split or written anew has no history before that commit, and renames
   and moves often cut a history in two [Hora18]; a change made in two
   commits, or in two repositories, is not seen as one; code that never
   changes shows no coupling, whatever it depends on; a pair below the
   thresholds is not listed, and one that is no longer listed is not
   thereby untied; a commit that changes two functions of one file counts
   as in file.

Say for each candidate what it rests on: the counts, commits you read, or
the code as it is now. "What tells you" is what you found by reading:
nothing was run. Propose no patch: the review ends at candidates.

## With a functional architecture diagram

When the service has a functional architecture diagram, write a `--groups`
file that names each function's code unit after the function, and mine one
more grain with it. Two functions that change together where the diagram has
no flow between them are a missing flow or a `hidden dependency`; a function
with a low `alone` is evidence for the diagram's reading guide, which asks
what the commits keep changing.

## Sources

- **Gall98**: Gall, Hajek, Jazayeri, *Detection of Logical Coupling Based on
  Product Release History*, ICSM 1998.
  <https://doi.org/10.1109/ICSM.1998.738508>
- **Graves00**: Graves, Karr, Marron, Siy, *Predicting Fault Incidence Using
  Software Change History*, TSE 2000. <https://doi.org/10.1109/32.859533>
- **Nagappan05**: Nagappan, Ball, *Use of Relative Code Churn Measures to
  Predict System Defect Density*, ICSE 2005.
  <https://doi.org/10.1109/ICSE.2005.1553571>
- **DAmbros09**: D'Ambros, Lanza, Robbes, *On the Relationship Between
  Change Coupling and Software Defects*, WCRE 2009.
  <https://doi.org/10.1109/WCRE.2009.19>
- **Kouroshfar15**: Kouroshfar et al., *A Study on the Role of Software
  Architecture in the Evolution and Quality of Software*, MSR 2015.
  <https://doi.org/10.1109/MSR.2015.30>
- **Hora18**: Hora, Silva, Valente, Robbes, *Assessing the Threat of
  Untracked Changes in Software Evolution*, ICSE 2018.
  <https://doi.org/10.1145/3180155.3180212>
- **EppingLott94**: Epping, Lott, *Does Software Design Complexity Affect
  Maintenance Effort?*, 19th Software Engineering Workshop, NASA GSFC, 1994.
  <https://ntrs.nasa.gov/api/citations/19950024830/downloads/19950024830.pdf>
- **Bouwers11**: Bouwers, van Deursen, Visser, *Quantifying the
  Encapsulation of Implemented Software Architectures*, TU Delft report
  TUD-SERG-2011-031-a (ICSME 2014: <https://doi.org/10.1109/ICSME.2014.43>).
- **MockusWeiss00**: Mockus, Weiss, *Predicting Risk of Software Changes*,
  Bell Labs Technical Journal 2000. <https://doi.org/10.1002/bltj.2229>
- **Kamei13**: Kamei et al., *A Large-Scale Empirical Study of Just-in-Time
  Quality Assurance*, TSE 2013. <https://doi.org/10.1109/TSE.2012.70>
- **Daly94**: Daly, Brooks, Miller, Roper, Wood, *An External Replication of
  a Korson Experiment*, ICSM 1994.
  <https://doi.org/10.1109/ICSM.1994.336790>
- **Ramasubbu12**: Ramasubbu, Kemerer, Hong, *Structural Complexity and
  Programmer Team Strategy: An Experimental Test*, TSE 2012.
  <https://doi.org/10.1109/TSE.2011.88>
- **Arisholm01**: Arisholm, Sjøberg, Jørgensen, *Assessing the Changeability
  of two Object-Oriented Design Alternatives*, Empirical Software
  Engineering 2001. <https://doi.org/10.1023/A:1011439416657>
- **PrecheltTichy98**: Prechelt, Tichy, *A Controlled Experiment to Assess
  the Benefits of Procedure Argument Type Checking*, TSE 1998.
  <https://doi.org/10.1109/32.677186>
- **Cataldo09**: Cataldo, Mockus, Roberts, Herbsleb, *Software Dependencies,
  Work Dependencies, and Their Impact on Failures*, TSE 2009.
  <https://doi.org/10.1109/TSE.2009.42>
