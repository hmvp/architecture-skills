---
name: clean-room-rebuild
description: >-
  Clean-room rebuild of an overgrown feature: spec its intent against
  samples, remove it, have a fresh agent rebuild it without seeing the old
  code, and judge which is better. Use when a feature seems more
  complicated than it needs to be, when asked for a clean-room rebuild or
  reimplementation of a feature, or to judge whether rewriting one would
  pay off.
metadata:
  status: experimental
---

# Clean-room rebuild

The goal is a **better feature that still does what it is for**: smaller,
better structured or simpler to use, not a faithful copy. Two specs usually
miss that goal:

- A spec of the feature **as it is** fixes its **surface** (fields,
  extensions, naming rules, error cases), and the complexity of a grown
  feature mostly sits in that surface. Rebuilt from it, the feature comes
  back the same size.
- A spec of what today's **consumers** use cuts too much when the feature
  was built ahead of them: one page in its first month shows little of what
  the feature is for.

So the spec describes the feature's **intent**, the idea behind it, and
proves it against **samples**: every concrete case the feature serves or is
meant to serve. Today's consumers are test cases inside those samples, not
the boundary. A surface item stays when the intent or a sample needs it, and
goes when neither does.

An as-is spec is the right one when the surface must stay as it is: an
external contract, many consumers, or a rebuild meant to improve only the
code. The user chooses it in step 5; steps 1 to 4 still run, since they
show what the surface holds and why.

- [`references/intent-spec.md`](references/intent-spec.md): the spec's
  sections and rules. Read it before step 5.
- [`references/rebuild-brief.md`](references/rebuild-brief.md): the brief for
  the agent that rebuilds. Read it before step 7.
- [`references/compare.md`](references/compare.md): what to measure and how
  to judge. Read it before step 9.

Work in the repository's working tree and its git branches. Notes, specs and
probes go in a directory the repository keeps out of git (`target/`,
`build/`, `out/`); say where.

## Who decides what

The user is asked **three times**: the opening question (step 2), the spec
(step 5) and the verdict (step 9). Everything else you decide, and list.

A **visible** change is one that changes what a consumer or producer sees:
names, fields, input keys, URLs, behaviour. Once the user has put a consumer
in scope, to change in the same branch, a new name in the code that consumer
calls is review material and yours to decide; what people or other systems
keep (a file format, a URL, a saved key) stays visible.

- **Put to the user** only: visible changes, the scope, and a cut that
  leads to significant changes in several places. Each as whole options
  with your pick first.
- **Decide yourself** everything else, and list it under "Decided; say if
  you object" in the same message. A user who has to read a long list to
  find the two choices they care about was asked too much.
- **"I don't know" or "no strong opinion"** lets your pick stand. Record it
  as an assumption in the spec and go on.
- **Ask in between** only when what you found contradicts what the user
  said, or when a review turns up a visible change. Then ask that one
  thing.
- **Go on at a "go".** A question or a remark from the user gets an answer,
  and you wait for the go.

## Steps

### 1. Inventory the feature

Read the feature's code, its tests, its docs and whatever produces its input
(config writers, generators, other services that write the extensions or
fields it reads, people who write its files by hand). Leave the git history
for step 2, apart from the names of the people who wrote the feature; a
co-author trailer names a writer too.

First write down **where the feature ends**: which files it owns, which
parts of shared files, and why. Input that a producer writes and only this
feature reads is part of it. Then list every **surface item**: each field,
argument, type, naming rule, extension or config key, ordering rule, error
case, and every key that others store (a URL parameter, a saved link), with
the `file:line` that implements it. Mark code that can never run.

Estimate the size from the feature's own files: non-test lines and test
lines, with generated files and hand-written input files each on a line of
their own. The exact figure comes from the removal in step 6.

Start a running list of **defects** in the old code, each with how to
reproduce it, and add to it in every later step; it goes into the
comparison.

Done when the boundary is written down, and every public field and every
error path inside it belongs to an item.

### 2. Recover the intent

The artefacts suggest an intent; only the people who built or asked for the
feature can confirm it. **Ask first**, before you show anything you found:
"What was this feature for, and what made you build it?" Name who, by the
history, would know, in case the user does not. A guess shown first anchors
the answer. Stop after the question. Then read, in order:

- the commit and pull request that introduced the feature, and those that
  reshaped it, for their stated goals; a ticket with only a title says
  little, the pull request usually says more;
- the tickets around it, and designs next to it (data models, dashboards,
  other services' docs) that describe or already serve the same thing;
- every producer that writes the feature's config or extensions, also
  those whose output nothing reads yet: each is a sample someone meant;
- data shaped like the feature's that nothing declares for it yet.

Write the intent as **one sentence** that says what problem the feature
solves, not what it consists of, from the user's answer checked against the
artefacts; what the sentence cannot carry goes in a short list of "and
also" points under it. The question asks about the past, so the answer
mixes why the feature was built with what it must do now. **Keep the tense
of the answer**: a reason given in the past tense ("we needed flexibility
because the patterns were not defined yet") is history that explains the
old design, and stays out of the sentence unless the user says it still
holds. List such reasons apart, as "why it was built this way"; each is a
candidate for what the rebuild can drop.

Then list the **samples**: each actual or planned instance of the feature,
and each distinct way it is used, with its size, how it differs from the
others, and where you found it. Give each a status: **served** (and
whether with real data), **written but not served**, **planned**, or
**served elsewhere** (another system already does this). Decide yourself
which samples the rebuild must serve, which it must leave room for, and
which it drops; when the samples cover only one shape of the intent, say
**too few samples** in the spec.

When the answer moves the feature's boundary (it is about the data, not the
lookup built on it), go back and redraw step 1's.

When nobody can say what the feature was for (the builders are gone, or an
agent wrote it), take the intent from the artefacts: the message of the
commit that introduced the feature states a goal more often than its code
does. Mark the sentence as an assumption, and put it first in step 5's
message, for the user to confirm or correct.

Ask the user again here only when the artefacts contradict the answer, or
show that the whole intent is already served elsewhere. Otherwise the
sentence and the samples go to the user with the spec, in step 5.

Done when the sentence, the past reasons and the samples with their status
are written down, and any contradiction is resolved.

### 3. Inventory the consumers

Find everyone who uses the feature: UI queries, other services, scripts,
dashboards, tests in other packages, docs that tell people to use it. For
each consumer, note what it reads and what it does with it (sorts, groups,
formats, ignores), and which sample it belongs to; group call sites of one
shape instead of listing each. Note what a consumer could use but does not
yet: a consumer that fetches everything and then shows a part has not grown
into the feature, it has not shown the feature is too big.

Done when every surface item from step 1 is marked with what needs it: the
intent, a sample, a consumer, or **nothing**. Split an item that is needed
only in part, and mark each part.

### 4. Check the facts underneath

For every item that something needs, ask where else the information
already lives:

- **the data carries it**: the payload, the record, the message already
  holds the value the feature adds from elsewhere;
- **the consumer does it already**: it sorts, groups or filters again
  itself;
- **it is static**: a fixed list or unit the consumer could hold next to
  what it already hard-codes;
- **the platform has a rule for it**: a general mechanism (naming rules,
  conflict checks, validation) already covers the case the feature checks
  on its own.

Then two checks on the whole feature:

- **Serve every sample for real**, through the code as it is, or say what
  stops it. A sample that is "written but not served" usually fails on
  something outside the feature, and that is a fact the spec's scope needs.
- **Measure the reason.** When the feature exists for a benefit someone
  named (speed, size, safety), measure whether its mechanism delivers it.
  A build step kept for speed that saves a few milliseconds is a finding.

Read the producer's code; a schema says what may be in a message, the
producer says what is. Check **every** fact in code or config, also the
ones that seem obvious (does the cache expire, does the page poll): a fact
taken from memory or from a name is a guess, and the clean-room agent will
build on it. A small probe (run the generator, load the sample, time the
call) is often the cheapest check; keep probes in the git-ignored
directory and revert what they touched. **A fact cuts an item only when it
holds for every sample.** A fact you could not establish is an **open
fact**: it cuts nothing, and the spec names it.

Done when every needed item has a verdict, with its evidence per sample:
**only the feature can give it**, one of the four above, or an open fact.

### 5. Write the intent spec

When the user wants the surface kept as it is, write an as-is spec instead:
the same sections, with the old surface as the behaviour and the samples as
examples. Otherwise follow
[`references/intent-spec.md`](references/intent-spec.md). The spec states
the intent and the samples, then describes the feature as if it were new,
with every error case decided and the **scope**: which packages the rebuild
changes and which it leaves alone. Put it in the git-ignored directory.

Before you send it, read the spec against the smells in `intent-spec.md`
and fix each one that applies.

Give the user one message: the intent sentence, the samples with what you
decided for each, the design in a few lines, the choices that are theirs
(see "Who decides what"; scope is always one), and the list of what you
decided. Say what the rebuild can gain: how many of the surface items go, and
how much of the feature's size the intent needs anyway. When little goes,
say so and offer to stop here, with the defects found so far as the result:
steps 6 to 9 cost a full rebuild.

Done when no smell applies, and the user has answered the choices put to
them and said go.

### 6. Remove the feature

On a new branch, remove the feature and everything that only served it,
**inside the scope**: code, tests, docs, config keys, glossary entries.
Then look at what is left for generality that existed only for the feature
(a parameter always passed the same value, an enum with one variant, a hook
nothing else uses) and remove it in the same pass. Edit a record such as an
ADR only where it would now tell a reader something false. A producer whose
output only the feature read stays when the spec makes it the rebuild's
input. Input files that stay but whose format the spec changes, you convert
to the new format here, with a script: the clean-room agent then never sees
the old one.

The checks pass, apart from failures whose only cause is a consumer calling
the removed code; a consumer in the same package as the feature fails to
compile or to load its tests. Record each such failure with its cause, so
the rebuild can be held to making exactly those pass again.

Areas out of scope keep the old surface: a consumer that now breaks, a
producer that still writes the old input, a generated file. List them; they
are old references the clean-room agent must not read. Consumers the
rebuild has to satisfy are the exception: the agent reads their calls, and
the clean room then covers the feature's internals, not its interface.

Name the removal branch and commit after the feature, not after its design:
the clean-room agent may see both. The commits under the removal still name
the design, so give the clean room a branch that holds the removal's tree as
one commit without parents.

Take the old side's dump for the comparison now (see `compare.md`), from a
checkout of the commit before the removal, while you know what the feature
gave.

Measure the feature as the removal's diff in non-test lines, test fixtures
counted as test. This is the figure the comparison uses.

Done when a search for the feature's own names (files, scripts, types,
extensions) finds nothing inside the scope but the consumers' calls and the
input the spec keeps, every failing check is traced to a consumer's call,
and the out-of-scope places are listed.

### 7. Rebuild in the clean room

Hand the intent spec and the removal branch to a fresh agent with the brief
in [`references/rebuild-brief.md`](references/rebuild-brief.md). It works in
its own worktree, never reads the old code, changes only what the spec's
scope puts in, and reports spec gaps and deviations it would like before
it builds them.

Done when its branch passes the checks, and its report of gaps, deviations
and "how I worked" is in hand.

### 8. Review the rebuild

Review it as you would a colleague's branch. Decide the gaps and deviations
yourself, by the spec's intent; only a visible one goes to the user. Send the outcome back to the same agent
(not a new one), as fixups: it keeps its context. Check every sample
against the rebuild, not only the one with a consumer. Look hardest at
**names**: a design built around one example tends to name its types and
fields after that example, and the second instance then clashes with the
first.

Whatever you decline or leave, check it against the old code: something the
old feature did that the rebuild does not (a check at compile time, a case
it caught) is a **regression**. List every one; it goes into the verdict,
with what fixing it would take.

Done when every gap is answered in the spec or the code, every sample is
served, every review comment is a fixup on the rebuild branch, and the
regressions are listed.

### 9. Compare

Follow [`references/compare.md`](references/compare.md): what to measure,
how to judge, and where to send the work back when the rebuild does not
win.

Then give the user one message, the final report:

- the comparison table and your verdict, with what makes the rebuild
  better per row and where it is not better (every regression from step
  8);
- which checks could not be run, how independent the clean room was, and
  what is still broken outside the scope;
- the intent sentence, the past reasons left out of it, and the samples;
- the surface items cut, each with what made it unnecessary for every
  sample; the items kept for the intent that no consumer uses yet;
- the defects found in the old code, and whether the rebuild still has the
  code they lived in;
- the spec gaps the clean room found: they show what the spec format
  missed;
- what you decided without asking, and the assumptions that stand in for
  an answer the user did not have.

Done when the user has the final report.

## After the verdict

The skill ends with the verdict. What usually follows is the user's own
review of the rebuild branch, and then a pull request: the removal and the
rebuild as one change, with the out-of-scope places as follow-ups. Offer
it, and leave starting it to the user.
[`references/landing.md`](references/landing.md) has notes for that pull
request, and for moving the old code over in small commits instead.
