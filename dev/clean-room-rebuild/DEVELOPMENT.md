# Developing clean-room-rebuild

## Where it came from

The skill grew in a private repository, on features of running services.
That code is not here; what the runs taught is in the skill's rules and in
the decisions below. The features are described only as far as a lesson
needs.

### The first feature, by hand

A service generated an API from interface descriptions. One feature of it
read a whole family of similar data sources, declared by one parametrized
address, as a single list: with metadata per entry taken from the
description, entries grouped into buckets by one attribute, and a
description of every field. It had been neglected and felt more complicated
than it needed to be. One page of a web UI used it, on one family.

The work went through four specs before one gave a better feature:

1. **A spec of the feature as it was.** The feature was removed and rebuilt
   from that spec by a fresh agent that never saw the old code. The
   rebuild's printed API was byte-identical to the old one, so the spec was
   complete. It was also the same size, and the person who had asked found
   it "not much better": the complexity was in the surface, and the spec
   had fixed the surface. Old and new came from the same spec, so their
   difference could not show which parts were bad.
2. **A move of the old code towards that rebuild in small commits**, to find
   out which parts of it were worth keeping. One commit was undone two
   commits later by another: churn. The notes on small commits in
   `landing.md` come from this.
3. **A spec of what the one consumer used.** The page sorted the entries
   itself, its data already carried the metadata the feature added, and the
   field descriptions were static. This spec cut almost everything, down to
   a plain list. Too much: the consumer had not grown into the feature, and
   the data carried the metadata for that one family only. Hence consumers
   as test cases, not the boundary, and "a fact cuts an item only when it
   holds for every sample".
4. **A spec of the intent.** The agent first guessed the intent from
   commits, tickets and producers: an inventory joined to live values. The
   person who had asked corrected it: the feature was a way around huge,
   slow requests on large families, with the buckets as a simple way to
   fetch only the relevant part. The page never used that; it fetched every
   bucket and showed one. A second producer already wrote input for the
   feature that nothing served, and counted as a second sample. Rebuilt
   from this spec, the feature was a third smaller than the old one and
   also served the second sample.

That last rebuild added three rules:

- **Check every fact.** Two facts in the spec had been written from memory
  and were wrong.
- **Scope is decided, not assumed.** The agent changed the UI together with
  the service because its brief said so; nobody had decided that.
- **A fresh agent's starting context can name the old design.** It showed
  notes from earlier sessions and recent commit subjects.

Having to decide every error case also exposed defects in the old code:
name clashes that stopped the service at start-up, one malformed entry
disabling a whole description, a naming rule that mangled some names.

### Three runs by fresh agents

Fresh agents then followed the written skill from step 1, with their
questions relayed to the person who knew the features.

- **The first feature again.** The agent found a third sample that no
  earlier round had: data of the feature's shape that nothing declared for
  it. It learnt most from trying to serve the second sample for real, which
  failed on two things outside the feature. Its rebuild was slightly smaller
  than the old code, served three samples instead of one, had a smaller
  API surface and no silent error cases.
- **A feature that could not be recovered.** History charts spread over a
  backend, an API gateway and a UI. The run was dropped at step 2: the
  person asked did not know the feature well enough, and it was barely
  used. Before that the agent had found its stated purpose largely served
  by another system already.
- **A feature built as an optimisation.** A build step generated a lookup
  table for a UI. The agent wrote a past reason into the intent as a
  present requirement. Measuring the optimisation showed the build step did
  not deliver it: the work it saved took milliseconds, and the generated
  file was larger than the code it replaced. The samples here were ways of
  using the lookup, not instances of a config. The rebuild dropped the
  build step, was a quarter smaller in code, shipped less to the browser
  and fixed a wrong lookup, and it lost one thing: a class of typos was no
  longer caught at compile time. The agent had left that as out of scope,
  and named it in its verdict.

What these runs changed:

- **The agents asked too much.** One stopped four times before any code
  was written, the last time with eight choices; the person cared about
  two, and said they had hoped for something more hands-off. Hence "Who
  decides what".
- **"I don't know" had no fallback** when the person could not say which
  samples counted.
- **Removal collided with scope.** With consumers and producers out of
  scope, the old surface stayed in the tree for the clean room to read.
- **The size estimated in step 1 was low**; the removal's diff was right.
- **Landing left the steps.** The person ended a run at the verdict:
  what follows is their review and a pull request, which needs no step.
- **A regression must reach the verdict.** With the agent deciding review
  items itself, something it declines can make the rebuild worse than the
  old code in one respect.
- **The comparison needs the benefit the feature was built for**, and for
  a UI or a library a probe that dumps what the feature gives on both
  sides: that dump was the most useful check of the third run.
- **Removal inside one package cannot leave the checks green**: consumers
  there fail to compile. And consumers that stay on the branch show the
  clean room the old interface.
- **Not every check can run everywhere.** No browser was at hand for a
  visual comparison; the verdict has to say so.

### A full run on a feature nobody remembered

A fresh agent on a stronger model ran all nine steps on another repository:
a game's "props", things described in 88 hand-written data files, read by a
library module and used from about twenty files of the game. The questions
went to the user through a relay.

- **The opening question got "I don't know, it was probably needed but
  claude wrote it all."** The history named the user as the author of every
  commit; a co-author trailer was the only sign of who wrote it. The agent
  took the intent from the message of the introducing commit, marked it as
  an assumption and put it to the user with the spec, who let it stand.
- **It stopped three times and asked two choices** (the files' format, the
  scope), both taken as picked. "Who decides what" held from the start.
- **The feature was not overgrown.** The rebuild served every sample, cut
  four of twenty keys, turned three silent errors into loud ones, and was
  about 65 non-test lines larger. Most of the feature's size was the data
  files and a model reader, which the intent needs. The agent knew what
  would go after step 4, and nothing made it say how little that was before
  the rebuild was paid for.
- **The spec changed the format of the input files.** A clean-room agent
  migrating them would have read the old format, so the orchestrator
  converted them on the removal branch.
- **The history under the removal commit named the design** in a dozen
  commit subjects. The agent gave the clean room a branch with the
  removal's tree as one commit without parents.
- **The fresh agent found three mistakes in the spec**: an example that
  broke its own rule, an error rule that needed a change outside the scope,
  and a wrong fact.
- **A dump of what consumers measure, for all 88 props on both sides**, was
  the check that the samples were served. It was identical by design, and
  `compare.md` read that as "the spec did not simplify": the changes were
  in the input format and the error cases, which that dump does not show.
- **The interface came back almost the same.** The fresh agent read the
  consumers' calls, as the brief allows, and every method had a consumer.
- **Two renames on the interface went undecided by the letter**: visible to
  a consumer, but that consumer was code the same branch changed, by the
  user's choice of scope. The agent decided them itself.

## Testing a change

There is no script to run yet. A change to the skill is tested by a run:

1. Pick a feature that a person already suspects is overgrown, with at
   least one consumer outside the feature's own code, real use, and a
   person at hand who knows why it was built. A barely used feature whose
   builders are gone fails at step 2. Start the session with notes and a
   checkout that say nothing about the feature's earlier designs: a new
   agent may get both as they were when the session began.
2. Have a fresh agent follow the skill, with only the skill's directory as
   instruction, and keep a log of where the skill was unclear, missing
   something or led it wrong. Relay its questions to the person, word for
   word, and their answers back.
3. At step 2, compare the agent's intent sentence with the person's answer.
   A sentence that names the feature's parts instead of its problem, or
   that turns a past reason into a present requirement, is a fault in the
   skill.
4. At step 5, look at whether every item has a verdict per sample, whether
   the facts were read in code, whether the spec names things after rules,
   and whether the choices put to the person were ones they cared about.
5. Run steps 6 to 9 only when step 5 looks right; they cost a full rebuild.
6. Compare the run's "Final report" with what the person expected to be cut
   and kept. Run it at most twice for one change: tuning the skill until an
   agent cuts what you expected proves nothing.

## Decisions so far

- **The spec comes from the intent, proven on samples.** An as-is spec
  rebuilt the same size; a spec from the one consumer cut too much.
- **An as-is spec stays an option**, for a surface that must not change.
- **The intent is asked for before a guess is shown**, in one question, so
  the artefacts do not anchor the answer. The artefacts gave a plausible
  intent that was not the one the feature was built for.
- **The answer's tense is kept.** A reason given in the past tense is
  history unless the person says it still holds.
- **Consumers are test cases, not the boundary.** A consumer that fetches
  everything and shows a part has not grown into the feature yet.
- **A sample can be a way of using the feature**, and can be served
  elsewhere already.
- **The user is asked three times** (the opening question, the spec, the
  verdict). The agent decides what no consumer or producer sees and lists
  it; "I don't know" lets its pick stand.
- **Scope is the user's**, decided in the spec: which packages change and
  how a consumer's change lands. The brief names what is in and out.
- **The removal comes before the rebuild**, on its own branch and inside
  the scope. It gives the clean room a code base without the feature, its
  diff is the measure of the old feature, and with its cleanups it is a
  useful change even when the rebuild is dropped.
- **A fresh agent, not a fork.** A fork carries what the orchestrator read
  of the old code.
- **Gaps and deviations are reported before they are built**, and what is
  accepted lands as a separate fixup, so each can be judged against the
  spec's version.
- **Size is one measure, not the verdict.** A bigger rebuild with a clearer
  structure can win; the comparison names what makes it better in terms a
  reviewer can check.
- **The comparison can send the work back**, to the samples when the
  rebuild is no better, to the intent when it serves fewer samples.
- **The skill ends at the verdict.** `landing.md` keeps notes for the pull
  request that usually follows, in a file of its own so that a run reads
  it only after the verdict.

- **Without anyone who knows, the intent is an assumption from the
  artefacts**, confirmed first in the spec's message. One run went so, on
  code an agent had written; the user let the assumption stand.
- **The spec's message says what the rebuild can gain**, and offers to stop
  when that is little. One full rebuild was spent on a feature that turned
  out to need nearly all it had.
- **Input files whose format changes are converted in the removal**, and
  the clean room works on a branch without history.
- **A name in code the change itself edits is not a visible change**, once
  the user has put that consumer in scope.

## Open work

1. **The decision rule has one run from the start.** It stopped three
   times with two choices. The user picked the agent's option each time
   and had no memory of the feature, so the risk is still untested: an
   agent deciding something the user would have wanted to see.
2. **The clean room is hard to keep clean.** In every run the fresh agent's
   starting context showed something of the old or an earlier design. The
   brief asks to check and report it; a real fix needs a session started
   clean, or an agent that starts without notes.
3. **No sample feature in `examples/`.** `examples/greenhouse` has the flaws
   of grown code but no overgrown feature with an outside consumer; one
   would let a change be tried in this repository.
4. **Which measures.** `compare.md` lists a provisional set. Once a set is
   agreed, a script should measure it from the removal commit and the
   rebuild branch, taking the way each language marks its tests.
5. **When an as-is spec is the right one.** There is no run of that case.
6. **An assumed intent is unchecked.** With no one to ask, the intent comes
   from the artefacts, and the first runs showed that the artefacts can
   give a plausible intent that is not the one the feature was built for.
   Nothing in the comparison tells the two apart.
7. **Whether the offer to stop works.** It was written after the run that
   would have needed it.
8. **A clean room that reads the consumers gives the old interface back.**
   When every consumer is in scope, the spec could describe what consumers
   need and leave their calls unread; no run has tried it.
9. **One full example per sample does not scale.** The run had fourteen
   samples and gave one description per sample and one line per rule.
