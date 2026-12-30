# A rerun: what became of the earlier candidates

Read this when an earlier report of this review exists, before you mine.

The history counts what past changes cost, so it lags: a fix shows only in
the changes made after it. A rerun straight after a restructuring lists the
old ties again, and can call none of them gone. Nothing says how many
commits or months are enough. One case found low co-change in a module for
fifteen months after a refactoring aimed at it, with no control; elsewhere
the files touched per change rose after refactoring, or the coupling moved
to the new files [Ratzinger05; Kim14; Geppert05]. So a status below rests on
the code you read, and the history is reported beside it as what it shows
so far.

## Before you mine

1. **Take from the earlier report**: its head and date, every run's
   command, its candidates, the verdicts in its `rows.md`, and its listing
   of rows, which says which files each row names.
2. **Sort the commits since**, from
   `git log --format='%h %ad %s' --date=short <earlier head>..HEAD -- <paths>`:
   - a **restructuring commit** only moves code. Write it in the
     `--skip-commits` file, with the candidate it acted on as its reason;
   - a commit that changes what the program does stays in. So does one
     that does both: name those in the report.

   Say in the report whether this sorting rests on subjects or on diffs.
3. **The mark is the earlier head.** `since` then counts every kept commit
   made after the earlier report. One made while the restructuring was
   under way changed code that was half moved: read its date against
   theirs before you take it as a tie that showed again.
4. **Mine with the earlier commands**, the `--skip-commits` file and
   `--mark` added, on the paths as they are today. Where a `--groups` file
   names paths that are gone, write it anew for today's paths with the same
   group names. A figure per group then compares with the earlier one only
   for a group that holds the same code: say which do.

## Carry over what has not changed

Rows have new names in a new run: match a row to the earlier one by the
files it names. A row that had a verdict without a finding, and has no
shared commit since the mark (a hotspot: no commit since), keeps that
verdict: write `carried` beside it in `rows.md`. Every other row is judged
by steps 5 and 6, from its commits since the mark where it has them.

## Give each earlier candidate a status

Open the code as it is now. Where "Moved code" lists a file of the
candidate, find where its code went, and ask of that new home what you
would ask of the file.

| Status | It is this when | Name |
|---|---|---|
| `solved` | the decision now has one home, or something now tells when the two drift | the file and line that show it, and the commit that did it |
| `partly` | what was proposed was done in part; or it was done, and reasons the two changed together for are not answered by it | which reasons are answered, each with its count |
| `open` | the two are tied in the code as they were | where you looked |
| `gone` | the code was deleted or written anew | the commit |

A candidate that is `partly` or `open`, from a report that sorted no
reasons, gets them now (step 5, item 5). It is also a candidate of this
report, judged anew and ranked with the others. A candidate whose file is
no longer among the rows listed has its numbers in the first line of
`commits --from <run>.json <file>`: say that it is no longer listed.

Beside the status, **what the history shows so far**, from the `since` of
the candidate's row:

- `shown again`: the two shared commits since the mark. Read them. A tie
  that came back is `open` or `partly`, whatever the code looks like.
- `not shown again`: none shared, and each side has five or more commits
  since the mark. Give the numbers: "0 shared of 12 and 9".
- `too early`: none shared, and a side has fewer than five commits since
  the mark; or its code is now in files that are new.

## In the report

A section "Since the earlier report" comes first:

1. The earlier head and date, the commits since, those left out as
   restructuring with their reasons, the mark, and the commits kept since
   it.
2. Where the script notes that too few commits were kept since the mark,
   this sentence: "This run says what the code looks like now. It cannot
   say whether changes became more local: too few have been made since."
3. The earlier candidates:

   | Candidate | Status | Rests on | The history so far |
   |---|---|---|---|

4. How many verdicts were carried over, and how many rows were judged
   again.

Done when every earlier candidate has a status with what the table asks to
name and its line on the history, and every row of the earlier `rows.md`
is carried, judged again, or named as no longer listed. Earlier locality
rows are no longer listed unless the request asks for them.

## Sources

- **Ratzinger05**: Ratzinger, Fischer, Gall, *Improving Evolvability
  through Refactoring*, MSR 2005. <https://doi.org/10.1145/1083142.1083155>
- **Kim14**: Kim, Zimmermann, Nagappan, *An Empirical Study of Refactoring
  Challenges and Benefits at Microsoft*, TSE 2014.
  <https://doi.org/10.1109/TSE.2014.2318734>
- **Geppert05**: Geppert, Mockus, Rößler, *Refactoring for Changeability: A
  Way to Go?*, METRICS 2005. <https://doi.org/10.1109/METRICS.2005.40>
