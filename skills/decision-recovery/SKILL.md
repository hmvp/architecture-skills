---
name: decision-recovery
description: >-
  Decision recovery: find the design decisions a codebase is built on that
  nobody wrote down, reconstruct each one's reason from the history and the
  people, grade how sure that reason is, and check whether it still holds.
  Use when asked why the code is the way it is, to recover or backfill
  architecture decisions or ADRs, before reworking code whose reasons are
  unknown, or to find decisions that have outlived their reason.
metadata:
  status: experimental
---

# Decision recovery

A **decision** here is a choice the code is built on, written as "X rather
than Y": two stores rather than one, a hand-written parser rather than the
library, no cache in front of the API. Its **reason** is why X. Code keeps
the X and loses the why, and a newcomer can then only accept the decision
blindly or change it blindly [Nygard11].

You find the decisions, recover each reason from **evidence**, say how good
that evidence is, and check whether the reason still holds. Two limits
shape every step:

- **A change shows what, not why.** Structure can be recovered from code and
  history; a reason can at best be deduced from them, and a deduced reason
  is the reader's, not the authors' [Karan26; Shahbazian18]. So every reason
  carries its **grade**, and a guess is called a guess.
- **Nobody knows how many decisions such a search misses.** The best
  measured method linked about three in four architectural changes to an
  issue, on two projects with careful trackers [Shahbazian18]. Report "N
  found, an unknown number missed".

`<skill>` below is the directory this file is in, wherever the skill is
installed. The script needs Python 3 and git, reads the repository and
writes nothing. Output goes to the directory the request names. When it
names none, use `decisions/<scope's name>/` inside a directory the
repository keeps out of git (`target/`, `build/`, `out/`) and say where it
is.

    python3 <skill>/scripts/origin.py profile [path ...]
    python3 <skill>/scripts/origin.py lines   <file>:<start>[-<end>]
    python3 <skill>/scripts/origin.py text    [--regex] <string> [path ...]
    python3 <skill>/scripts/origin.py removed <glob> [path ...]
    python3 <skill>/scripts/origin.py message <words> [path ...]
    python3 <skill>/scripts/origin.py commit  <commit>

`profile` says what the history can give. `text` lists every commit that
added or removed a string, oldest first; `lines` every commit that changed
a range of lines, with what each wrote there; `removed` the commits that
deleted a file of that name; `message` the commits whose message contains
some words. Each commit comes with its whole message, what it names and the
files it touched beside the one you asked about. `--repo` names the
repository; `--brief` before the command gives a line and the subject per
commit, to choose which to read in full.

## Words

- **Decision**: "X rather than Y", where Y was a real alternative.
- **Load-bearing**: other code is built on it, so changing it later costs
  more than changing it at the time; and a reader who does not know the
  reason would expect Y. Only load-bearing decisions are recovered.
- **Site**: the place in the code where the decision shows, as `file:line`.
- **Grade** of a reason. The order is a judgement: nobody has measured which
  kind of evidence is right most often.
  - `recorded`: a sentence that says why, written when the decision was
    taken: in the message of the commit that introduced it, the issue or
    pull request that commit names, a comment added in that commit, a
    decision record of that date. A message that says what changed and not
    why records no reason. A recorded reason goes stale when the code moves
    on.
  - `written later`: a document, a comment or a later commit's message
    that explains it afterwards. It is a justification: good evidence that the decision can be defended,
    weaker evidence of what drove it at the time [Parnas86].
  - `implied`: no text gives the reason, but the change shows it: the test
    added with it, the bug it fixed, what it replaced. It is your reading,
    and shows none of the options that were weighed.
  - `told`: a person said it during this review. Say who. People forget
    their reasons and give plausible ones instead [Tang06; Nisbett77].
  - `guessed`: it would make sense. Nothing supports it.
- **Standing** of a decision:
  - `holds`: what the reason rests on is still so, as far as you could
    check, and the code still follows it. Say what you checked.
  - `expired`: the reason is known, and what it rests on is shown to be
    gone: the bug is fixed upstream, the limit was lifted, the other system
    is no longer there.
  - `drifted`: the code and the decision differ: places that do not follow
    it, whether they once did or never did, or code that goes against a
    decision the repository records.
  - `unchecked`: the reason is known, and what it rests on cannot be looked
    up from here, or has changed with nothing that measures the effect.
  - `unknown`: no reason better than a guess, so nothing to check.

  A standing may be given per case: "expired on the headset, holds on the
  desktop". `unchecked` and `unknown` are questions, never a case for
  removal.

## Steps

### 1. Read what is recorded, and what the history can give

Run `profile` on the scope. Leave vendored, third-party and generated code
out of the scope first: give the paths that are the team's own.

- Read every document it lists by name or place, those outside the scope
  included, and of the others the ones whose name says rules, design or how
  the code works (a README, a glossary, code-style rules, a design note).
  List what they record that bears on how the scope is built, with the
  document and its date; thirty at most, and name the documents that hold
  more. These are the **recorded** ones. One that comes with its reason is
  not recovered again and does not count among the decisions found; step 5
  checks its standing, and the report lists it in a table of its own. One
  that states the rule and no reason is a find for step 2: its reason is
  recovered like any other.
- Read the profile for where reasons will be. Messages beyond the subject:
  reasons may be in the commits. Most commits name an issue or a pull
  request: the reason is likely there, and a tracker you cannot reach is a
  limit to state. Subjects that end in a pull request number: one commit is
  a whole pull request, and its discussion is where the reason is.
- A `CAUTION` about a shallow clone: stop and say so. Every "first" commit
  would be wrong.

Done when you can list the recorded decisions, or say that the repository
records none, and the report's first lines say what this history can give.

### 2. Find the decisions in the code

Go through the scope once for each kind below and write every find as "X
rather than Y" with its site. Finding is cheap and judging comes next, so
list freely here.

| Kind | Where it shows |
|---|---|
| The cut | what is a service, a crate, a package of its own, and what is not; which part may not know which |
| Two of a kind | two stores, two queues, two ways to do one thing, two versions of one library |
| A technology that locks in | the database, the message bus, the framework, the language of one part, a protocol or file format others read |
| Against the default | hand-written where a library exists; a library's or framework's usual way avoided; a lint, a check or a warning switched off; a dependency pinned, forked or vendored |
| A constraint in a number | a time-out, a limit, a buffer size, a retry count, an order that must be kept |
| A workaround | code that exists because something else is wrong: a dependency's bug, another system's quirk, a flag that never went away |
| A ban | what a reader would expect and does not find: no cache, no ORM, no retry, no threads in the request path, no abstraction over a vendor |
| A rule kept everywhere | what holds in every instance with no one place that says so: every handler can run twice, one part never imports another, all times are in one zone |

The first three show in the structure and are the easiest to find. The last
two leave no trace in any one file, so they are forgotten first: look for
them on purpose [Kruchten04].

Sources of finds beside reading the code: the build and dependency files,
the lint and CI configuration (every exception with a reason is a decision
somebody recorded), the largest and the oldest files, comments that name an
issue, and what was tried and given up: `origin.py removed '*'` on the
scope, and `origin.py message` for "revert", "instead of", "no longer",
"back to". An approach that was dropped is a Y with a date.

Done when each kind has been looked for and has its finds, or "none found".

### 3. Keep the load-bearing ones

For each find you mean to keep, answer three questions in a line each; a
find you drop gets one line that says why:

1. **What is built on it?** Name the code that would have to change with it.
2. **What would a reader expect instead?** Name the Y.
3. **Was Y possible?** A choice with no real alternative is not a decision.

Keep a find when all three have an answer; drop what is local and easy to
change. This is a judgement: no source gives a threshold. Merge finds that
are one decision seen at several sites. When more than fifteen remain, keep
fifteen and list the rest by name in the report: a short list gets read.
Which fifteen follows the request. Asked why the code is as it is: the
ones with the most built on them. Asked what has outlived its reason: the
workarounds, the numbers, the pins and the flags first, since those rest on
something that can end.

Done when every kept decision has its three lines and its sites.

### 4. Recover each reason

Per decision, in this order. Stop looking for the reason when one of grade
`recorded` is found, and still do the fifth: later commits are where a
reason's footing changes.

1. **The site itself**: a comment there, and the documents of step 1. A
   comment that names an issue points at the reason: follow it.
2. **The commit that introduced it.** `origin.py text <string>` for a name,
   a number or a dependency; `origin.py lines <site>` for a place in a
   file. Read the whole message and the files beside it of the commit that
   wrote the text: with `lines`, the one whose `wrote:` shows it, which
   need not be the oldest. A commit that only moved or reformatted the
   lines is not the origin: run `text` on a distinctive string from them to
   get behind it.
3. **What the message names**: the issue, the pull request, a document.
   Open and read them when you can reach them; write down the ones you
   cannot. A link is not a reason.
4. **What it replaced.** The same commit's deletions, or
   `origin.py removed <name>`: an earlier approach that was dropped is a
   rejected alternative with a date, and the commit that dropped it often
   says why.
5. **Later commits at the site**: a reason sometimes arrives with the first
   fix, and what the reason rests on sometimes changes: "a handful of
   things" in the first message, a hundred of them in a later one.

Write the reason as the sentence of the evidence that gives it, quoted,
with where it is (`commit`, `file:line`, document) and its grade. Then:

- A reason you read off the change is `implied`: write "the change
  suggests", never "was chosen because".
- Where the evidence gives a reason for the change but not for X over Y,
  write "alternatives: not recorded". Invent none. A reason for dropping Y
  is a reason for X over Y: say that it is that.
- "This change made the problem go away" says what happened. It is a
  recorded reason only when the sentence says that this was why.
- Two pieces of evidence raise your trust only when they are independent:
  another author, or another kind (a stated reason and a test that fits
  it). A comment and a message from one commit count once.
- "No decision was taken" is an answer: the first thing that worked, kept.
  Say so when the history shows X arriving with no sign of a Y.

When no evidence gives a reason, write your best guess as `guessed`, and
the question that would settle it, with who could answer: the author of the
introducing commit is in the script's output.

Done when every decision has a quoted reason with its evidence and grade,
or a guess with its question.

### 5. Check the standing

For every decision with a reason better than `guessed`, and for the
recorded ones of step 1:

1. **Does the reason still hold?** Check it by its kind:

   | The reason rests on | Check | Can you settle it alone? |
   |---|---|---|
   | a bug or a missing feature in a dependency | the issue it names is closed as fixed, and the version in the lock file has the fix | yes |
   | "until version X", "after date D" | the version or the date today | yes |
   | a pin or a vendored copy | the reason in the manifest's comment or the introducing commit; with none, `unknown` | the reason, yes; whether an upgrade works, no |
   | a flag for a rollout | whether both branches are still reachable, and when it last changed | no: it may be a switch kept for emergencies |
   | a limit of a platform or a runtime | the platforms the build and CI still name; what a run's logs say the platform offers | mostly |
   | a load, a size, a speed | the number or the measurement the reason cites | seldom: ask |
   | the team, a contract, a rule from outside, cost | nothing in the repository | no: ask |

   Look beyond the tracked files for the check: logs of a run, benchmark
   output and build results in the working directory are measurements
   somebody already took. What you still cannot look up makes the standing
   `unchecked`, with the question.

2. **Does the code still follow it?** Search for places that go against
   the decision (the Y in use beside the X). List them as `file:line`.

Give the standing, with the fact or the search behind it.

- `expired` says the reason is gone, not that the code can go: other code
  may have come to depend on what it does. Search for what uses it, and say
  what you searched.
- `drifted` leaves open which is wrong. Where a record and the code
  disagree, it is more often the record that fell behind [Feilkas09]: say
  "the code and the record differ" and ask which stands.
- Word it without blame: the decision may have been right when taken.

Done when every decision has a standing, with the fact or the search behind
it.

### 6. Ask

Put the open questions to the user, the ones about decisions with the most
built on them first. For each, ask for the artefact before the reason:
"where would I find why this is so: a ticket, a measurement, a thread?" What
is then found gets its own grade. A reason that is only remembered is
`told`, and stays `told` when the person has just read your guess. Without
a user to ask, the questions go into the report as they are.

Done when every question was asked or is in the report.

### 7. Report, and offer to record

As `decisions.md` in the output directory. First, the answer to what was
asked, in a few lines. Then: what the history could give (step 1), "N
decisions found, an unknown number missed", a table of all of them
(decision, grade, standing), the table of the recorded ones with their
standing, and the finds that were not kept. Then one entry per decision,
`expired` first, then `drifted`, `unchecked`, `unknown`, `holds`:

    ### <X rather than Y>
    Sites: <file:line, ...>
    Built on it: <what would change with it>
    Reason (<grade>): "<the sentence of the evidence>" [<where>]
    Alternatives: <what the evidence names | not recorded>
    Standing: <holds | expired | drifted | unchecked | unknown>: <the fact or search behind it>
    Open question: <when there is one, and who could answer>

Then offer, and do only when asked:

- for a decision that `holds` with a reason graded `recorded`, `written
  later` or `told`: to record it where the repository keeps its decisions,
  in the form it already uses, or else as a short record (context,
  decision, consequences). Add to it: "reconstructed on <date> from
  <evidence>, grade <grade>", the sites, what the reason rests on as lines
  of their own, and the search that would show the code has left the
  decision;
- for an `expired` or `drifted` decision: to name it to its owner as a
  finding. Changing the code is a change of its own, not part of this
  review.

A reason graded `implied` is recorded only after the user confirms it, and
a `guessed` one never.

## Sources

Each rule above rests on a proposal, a survey or a case study; none was
tested as a method. How much of each source was read is in the research
notes of this skill's development.

- **Nygard11**: Nygard, *Documenting Architecture Decisions*, 2011.
  <https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions>
- **Kruchten04**: Kruchten, *An Ontology of Architectural Design Decisions
  in Software-Intensive Systems*, 2004.
  <https://philippe.kruchten.com/wp-content/uploads/2009/07/kruchten-2004-design-decisions.pdf>
- **Shahbazian18**: Shahbazian et al., *Recovering Architectural Design
  Decisions*, ICSA 2018. <https://doi.org/10.1109/ICSA.2018.00019>
- **Karan26**: Karan et al., *Can LLMs Extract Architectural Design
  Decisions from Source Code Commits?*, preprint 2026.
  <https://arxiv.org/abs/2609.03721>
- **Parnas86**: Parnas, Clements, *A Rational Design Process: How and Why
  to Fake It*, TSE 1986. <https://doi.org/10.1109/TSE.1986.6312940>
- **Tang06**: Tang, Babar, Gorton, Han, *A survey of architecture design
  rationale*, JSS 2006. <https://doi.org/10.1016/j.jss.2006.04.029>
- **Nisbett77**: Nisbett, Wilson, *Telling More Than We Can Know*,
  Psychological Review 1977. <https://doi.org/10.1037/0033-295X.84.3.231>
- **Feilkas09**: Feilkas, Ratiu, Jürgens, *The Loss of Architectural
  Knowledge during System Evolution*, ICPC 2009.
  <https://doi.org/10.1109/ICPC.2009.5090042>
