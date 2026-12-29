# Developing decision-recovery

## Where it came from

The other skills here say what a codebase does, what changes together and
what depends on what. None says why the code is as it is, and a refactoring
that follows from them can remove something that was there for a reason
nobody wrote down. An existing ADR skill records a decision while it is
being taken; this one goes after the decisions already in the code.

It was written against two repositories that are not here: a Rust workspace
nine days old, one author, with commit messages that explain themselves and
no issues; and a monorepo of two years, thirteen authors, squash merges
that name a pull request in four subjects of five, and four ADRs.

`research/decision-recovery-evidence.md` has what the literature says, with
how much of each source was read. Its short version: nobody has tested a
method for this, structure can be recovered and reasons can only be
deduced, and every ranking of evidence is inference. The skill says so
where it matters instead of hiding it.

### The helper on the two repositories

Before the steps were written, `origin.py` was tried on things whose reason
I did not know:

- a buffer of 300 seconds in a bridge service: `text` found the commit that
  introduced the number, whose message says what the size is for;
- a list of lints switched off in the workspace: `lines` gave the commit,
  whose message gives a reason per lint;
- a module that was once one file: `removed` found the commit that split
  it.

In each case the reason was in the message of the introducing commit, not
in the code. That is what the script prints in full.

### Two blind runs

Two fresh agents on a cheaper model followed the first full draft, one on
the Rust workspace and one on a Python service of the monorepo, with no
tracker to reach and nobody to ask. Each kept fifteen decisions. On the
workspace 13 reasons were `recorded` and one decision had expired in part;
on the service 6 were `recorded`, 3 `implied` and 6 `guessed`, with 6
standing `unknown`. That difference is the two histories', and `profile`
had predicted it.

The failure this skill exists to prevent did not happen: both runs listed
where they were tempted to state a reason and what they wrote instead
("the change suggests static typing", `guessed`, "there may have been no
decision"). I checked three quoted reasons against the commits cited: two
are in the commit's message, the third is a comment that the cited commit
added. Nobody who knows either codebase has read the reports.

What they ran into, all changed since:

- **No standing for a known reason that cannot be checked**, or one that
  holds on one platform and not on another. One run invented "holds (not
  re-checked)".
- **The one expired reason was found in a run's log files**, which the
  table of checks did not name: it sent everything outside the tracked
  files to "ask".
- **"Not recovered again" swallowed rules recorded without a reason**: for
  a request about why the code is built as it is, the most important ones.
- **The cap of fifteen favoured what has most built on it**, when the
  request was for what has outlived its reason.
- **`lines` said "wrote them first" of a commit that had written something
  else** on the lines these grew from, and sent the reader to a file under
  its old name with no way to follow.
- **`profile` on a path missed the records at the repository's root**, took
  record ids in test data for issue references, counted a co-author as
  another author, and gave the dates by log order.
- **Nothing searched commit messages**, where a dropped approach is often
  the only trace.
- **Grades with a gap**: a reason in a later commit's message; "this made
  the problem go away"; a reason for dropping Y.

## Testing a change

1. `just check` runs `tests/test_origin.py`: a history of four commits in a
   temporary repository (a number that changes with a reason in the
   message and a co-author, a file that is deleted, a commit that only
   reformats).
2. **A change to the script**: run each command on a real repository for a
   decision whose reason you know from elsewhere, and see whether the
   output would have led you to it.
3. **A change to the steps**: have a fresh agent, on a cheaper model than
   you would use yourself, follow the skill on a codebase it has not seen,
   read-only, with the output elsewhere. Read its `decisions.md` for the
   failure this skill exists to prevent: a reason written as fact that no
   evidence gives. Check three of its quoted reasons against the commits it
   cites. Run it at most twice for one change.

## Decisions so far

- **A decision is "X rather than Y".** Without a Y that was possible there
  was no choice, and a list of "we use PostgreSQL" entries is an inventory.
- **Only load-bearing decisions, fifteen at most.** No source gives a test
  for which decisions matter; all are opinion [research, rule 2]. The three
  questions are a judgement and the skill says so. Fifteen is a number
  chosen so that the list gets read: most repositories that keep ADRs stop
  at five or fewer.
- **Bans and rules are kinds of their own.** They leave no trace in any one
  file and are forgotten first [Kruchten04]. A list of kinds that only
  follows the structure finds what least needs finding.
- **Every reason has a grade, and the reason is quoted.** A reason read off
  a diff reads like knowledge once it is in a document. The grades' order
  is inference, and the skill says that too.
- **`written later` is a justification** [Parnas86]: good for "can this be
  defended", weaker for "what drove it".
- **`told` stays `told`.** People forget their reasons and give plausible
  ones [Tang06; Nisbett77]. The question asks for the artefact first.
- **`expired` needs a known reason shown to be gone; `unknown` is a
  question.** The skill exists to stop removal on a guess, so its own
  output must not license one.
- **`drifted`, not `eroded`.** In the one study that asked, developers put
  most mismatches between record and code down to the record [Feilkas09].
  The word should not say which side is wrong.
- **The review ends at findings.** Recording is offered, and only for what
  holds with a reason better than `implied`. Changing code that rests on an
  expired reason is another piece of work.
- **The script starts from the string, not from blame.** `git blame` names
  the last change to a line, not the first. `text` is `git log -S`, with
  the count of occurrences before and after each commit so that an
  introduction, a removal and a move can be told apart; `--regex` is `-G`,
  for an edit that keeps the name. `lines` is `git log -L`, with a pointer
  to the file the lines came from where `-L` stops at a move.
- **`profile` comes first.** Where reasons are differs by repository: one
  of the two had them in the commit messages, the other in pull requests
  the agent may not be able to reach. The report says which.
- **No recall is promised.** "N found, an unknown number missed."
- **Five standings.** `unchecked` is a known reason whose footing cannot be
  looked up; `unknown` is no reason at all. Neither licenses a removal.
  `holds` says what was checked.
- **`drifted` covers code that never followed the decision**, and code that
  goes against a record. Which side is wrong stays open.
- **A record without a reason is a find.** Only a record that comes with
  its reason is left alone.
- **Which fifteen follows the request.**
- **`lines` shows what each commit wrote** instead of naming a first
  author: `git log -L` follows the place, and the text there may have been
  something else.
- **Co-authors are printed.** In one of the two repositories every commit
  had one, and "written by who took the decision" cannot be assumed; the
  grade no longer asks for it.
- **`message` searches commit messages**, for what was tried and given up.

## Open work

1. **No run with a user**: step 6, asking, has not been tried, and without
   it most of what the service's run found stays `guessed`. No blind run of
   the second draft either.
2. **Issues and pull requests are not fetched.** The script prints what a
   commit names. Reading them is left to whatever access the agent has, and
   on a private tracker that is none.
3. **Merges.** `git log -S` skips what a merge commit itself introduced.
   The script does not pass `--first-parent` or `-m`; on a history of merge
   commits with conflict resolutions an origin can be missed.
4. **`text` is as slow as `git log -S`**: 7 to 11 seconds a search on a
   history of 1,500 commits, and a review makes dozens. It stops at 25
   commits. With a path it does not see commits from before the code was
   moved under that path, and only says so.
5. **The check for an expired reason is the agent's.** The table says what
   to look at; the script compares no versions and reads no lock file.
6. **Sources not read**: the closest earlier method (Jansen, Bosch and
   Avgeriou 2008) was read as an abstract only, and Roeller, Lago and van
   Vliet 2006 not at all. The research note lists them.
7. **Decisions are not linked.** A decision that follows from another
   expires with it [Kruchten04]; the report has no field for that.
8. **Finding bans and rules kept everywhere needs the code read**, and both
   runs said that search was their weakest: neither read the largest files
   whole.
9. **A decision that contradicts a record** is `drifted` by the wording
   now; whether an agent reads it so has not been tried.
