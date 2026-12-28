# Developing comment-review

## Where it came from

The skill was written at the end of one session in a private repository,
from how that session went. Two runs on another service of the same
repository followed. Neither got through its first questions. The services
are described only as far as a lesson needs.

### The first session, by hand

The user asked for every comment in one Python service (source, analysis
scripts, tests, about 430 comment lines) to be sorted: does it add what the
code cannot say, does it prop up a workaround or smell, or is it redundant?
The first answer was a report by class. The user then set the procedure:
per class, a diff of the change and a question (do, don't, focus on this
comment, chat), restatements first, the keeps last, on a new branch.

Three corrections made the questions work:

- **"The diff was not good and don't group comments."** The first question
  call had asked about several comments in one question. From then on each
  question covered one comment.
- **"Give more context in diff."** Previews with two or three lines of
  context were rejected; about six lines on each side were accepted.
- **"Think a bit more about each comment, you just gave a good suggestion
  when I chose chat. Also think a bit more about the removed comments I
  already accepted."** The agent had been classifying from the comment's
  text. Rereading the accepted deletions turned up parameter names that the
  deleted comments had been covering for. Hence step 2's three questions
  and the recheck in step 5.

The best changes came from Chat answers, where the agent read further
before proposing anything:

- two near-identical branches, each with its own comment, merged into one
  that states the rule;
- a test helper that missed one exclusion, so seven test files kept the same
  entry in a hand-made ignore list with a comment explaining it; fixing the
  helper removed the entries and the comments;
- a comment that said cached values never expire, shown false by reading
  the cache in another service;
- reasons that named a removed dependency or service; checking who still
  read two fields showed one field could go, and the other's removal
  changed behaviour, which the user then decided.

What the user kept is the calibration: section labels over fields whose
names repeat them, test banners (one was added), all the TODOs asked about,
commented-out reference code, and a step-narration comment. After the
commit the user had two deleted section labels restored, one of them
labelled inaccurate in its question. Where a test name was weaker than its
comment, the user chose a rename over a docstring every time.

The user asked to go through the keeps one at a time as well, and stopped
after about fifteen keep questions: "I'm done with this, make a commit".

One crutch grew past a comment change. Fixing its reason meant changing
how a family of type aliases was declared, which changed the generated
API specification consumed by two other services. The user asked for it
as a separate commit after the comment commit.

Verification caught two things. A documentation fingerprint test failed
because commented code had changed; the document was checked and
restamped. The formatter recipe did not cover scripts outside the source
and test directories.

The user then asked for a skill "that checks comments that can be
removed", chose to invoke it by hand, and edited the draft before
committing it.

### Two runs on a Rust service

**The first run** used the skill as committed. The user stopped it at the
first questions, three times over:

- The previews were hand-written diffs with wrong hunk counts and too
  little context. The next try trimmed `git diff` output. It also left the
  hunks unfenced, so markdown rendered the removed lines as bullets
  without colour: "keep color and actual removed line".
- On its own, the agent decided not to ask about the test comments.
- After a Chat answer, it built towards a code change without checking the
  comment's claim, which turned out to be wrong in general.

The user stopped the run ("you are hallucinating or I wrote this skill
wrong, but the result is not ok") and had the skill revised, deciding:

- `///` and `//!` doc comments stay out of scope, like docstrings;
- the review starts with a summary: the comments by class, a proposed
  order, and which classes are asked per comment, which grouped and which
  handled without a question;
- the working tree stays untouched until the answers are in. Previews come
  from one `diff -U6` per file against a scratch copy with the proposals
  applied, inside a diff fence. Applying the proposals in the working tree
  and undoing them on Keep was tried and dropped.

**The second run** used that revision. The user agreed to the summary
and plan. The first question call grouped two comments, put a deletion and
a test rename in one question, opened with the hardest stale and false
cases, showed a 36-line preview against the ten-line rule, and offered only
Keep, Remove and Chat. The user rejected it ("this does not work") and
stopped the run when the agent asked which difference was to blame. The
cause was never established.

The revision was committed only on a branch of that repository. This
skill was first taken from its main branch, the first session's version,
and the revision was ported afterwards.

### Two runs without a user

Two fresh agents on a stronger model then ran the skill from this
repository, one on a Rust game library (136 comments) and one on a Python
service of the first repository (84 comments). No user was at hand: each
wrote its plan, took it as agreed, and wrote its question calls to files
instead of asking. So these runs say nothing about how a user takes the
questions, or how the previews render.

Both calls kept to what the Rust runs had broken: one change per question,
the easy cases first, options named after the change, follow-ups in a
question of their own. What both ran into:

- **Previews of 20 to 54 lines.** One working copy per file held every
  proposal, so `diff -U6` joined neighbouring questions' changes into one
  hunk, and a question's preview was mostly another question's change.
  Neither agent could tell whether "more than ten lines" counted the hunk
  or the change.
- **More than half of one service's comments were outside its source**: in
  the manifest, the recipes, the container file and the chart, hidden files
  among them. The stale finds there were among the best. The other service
  had comments in shaders and its manifest.
- **A comment that is partly false had no class.** Stale said delete and Why
  allowed a reword only for a typo; both agents reworded to the verified
  fact.
- **The repository's own rules for comments settled cases**, and the skill
  did not send the agent to them.
- **The evidence was outside the service**: the dependency's source at the
  locked version (a snippet needs a full build in Rust), the repository's
  recipes and CI, and the same comment copied into sibling services.
- **A code change went unchecked.** One agent ran the service's checks on a
  scratch copy before asking; the other could not build, and its previews
  were formatted only.
- **One question was then put to the user for real**, a one-line reword
  with the header lines and six lines of context in a `diff` fence. It
  rendered with colour, and the user found the context good.
- **"A new branch from the default branch"** did not fit a working tree on
  another branch, or one with uncommitted work in scope.

## Testing a change

There is no script to run. A change is tested by a run:

1. Pick a service with grown code and a person at hand who knows why its
   code is as it is. `examples/greenhouse` works for a first try; a
   service in a language other than Python tests the inventory.
2. Have a fresh agent follow the skill, with only the skill's directory as
   instruction, and keep a log of where the skill was unclear, missing
   something or led it wrong.
3. Look at whether the inventory found every comment, whether each class
   is backed by something the agent read or ran, whether the plan's groups
   take one change each, and whether the questions stood alone.
4. Look hard at the first question call: both failed runs failed there.
   Check that the previews render as diffs, with colour, the removed line
   and real line numbers, and that the order starts with the easy cases.
5. Compare the answers with the calibration: a user who keeps overruling
   the same kind of recommendation points to a rule to change.

## Decisions so far

- **A plan comes before the questions**: the comments by class, which are
  asked per comment, grouped or kept without a question, and the order.
  The user asked for it after the first Rust run.
- **Per comment by default for crutches and stale comments.** "Don't
  group comments" was the user's first correction, and the rejected call
  of the second Rust run grouped comments that each needed their own
  change. A follow-up change found later, such as a rename, gets its own
  question.
- **Restatements first**, crutches and stale comments next, the keeps
  last, as the plan's default. The user set this order. The easy questions
  come first, and the one run that opened with the hard cases was rejected.
- **Previews are real diffs** with about six lines of context, made with
  one `diff` per question against a scratch copy that holds that question's
  change alone, and fenced as `diff`. They are described instead when the
  question's own changed lines number more than ten or sit in more than two
  hunks. Hand-written hunks came out wrong, unfenced hunks lost their
  colour and removed lines, and the user wanted the files untouched until
  the answers are in. One copy per file with every proposal was tried: its
  hunks joined the changes of several questions.
- **Accepted changes are applied as edits.** Copying a working copy over
  the file, guarded by `cmp` against a pristine copy, went with the copy per
  file: a copy per question holds one change and cannot be the file's new
  content.
- **Files that build and configure the service are in scope**, and
  docstrings and doc comments are out in every language; a false one is
  noted in the summary.
- **A partly false comment is reworded to the verified fact**, in Stale and
  in Why.
- **A code change is checked on a scratch copy before it is asked**, or the
  question says it is unchecked.
- **The working tree is reviewed as it is**, on a branch from its commit.
- **The second option names the proposed change** (Remove, Reword, Rename
  `x`, Rename test). The first session offered do and don't with such
  variants. The user cut that to Keep, Remove and Chat when editing the
  draft, which did not fit a crutch whose change is code. "Focus on this
  comment" was never chosen, and is gone. The revision's options (Keep,
  Remove or Reword, Chat) were not ported for the same reason.
- **A crutch is coded away**, not reworded: a better name or the code
  change makes the comment unnecessary.
- **Chat digs further** before it answers, and checks the comment's claim
  first. In the first session it turned up the best changes. In a later
  run, building on a claim nobody had checked went wrong.
- **Deletions are reread.** A deleted comment can leave a misleading name.
- **A fix that reaches generated artifacts or other services gets its own
  commit**, after the comment commit. In the first session a crutch's fix
  changed the generated API specification two other services consume, and
  the user asked for it apart.
- **A reason is checked against the dependency manifest and the services
  it names.** Removed dependencies and services were the most common
  cause of stale reasons.
- **Invoked by hand**, as the user chose: a review goes through every
  comment with the user, which nobody wants to start by accident.
- **The calibration is one user's**: a starting point for recommendations,
  overruled by the user the skill works with.

## Open work

1. **No run with a user has passed.** Both runs on a second service were
   stopped at their first questions, and the second one's cause is unknown.
   The two runs without a user got further on paper only; the copy per
   question has not run at all.
2. **The plan is barely tested.** Its one run got as far as agreeing the
   plan and failed on the first questions, which says little about the
   plan itself.
3. **When to group.** The plan may group comments or keep them without a
   question, and the skill gives only examples of when. Asking about every
   keep is long: the first session stopped part way through, and the Rust
   service had about 150 keeps among 190 comments. Grouping comments that
   each need their own change was part of the rejected call.
4. **Comments that are the documentation.** A language without doc
   comments (a shader language) documents its items in plain comments. One
   run kept them all without a question; the skill does not say so.
5. **Kept section labels against removed template leftovers.** A chart's
   generated helper comments are both, and the calibration does not say
   which wins.
6. **Steps 6 and 7 have not run** outside the first session.
