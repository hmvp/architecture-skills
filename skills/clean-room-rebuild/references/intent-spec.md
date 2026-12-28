# The intent spec

What the rebuild is built from, and the only thing the clean-room agent
reads about the feature. It decides the size of the result: whatever it
asks for comes back, however well it is coded, and whatever it leaves out
is gone for every sample, not only for the one that did not need it.

## Rules

- **Start from the intent.** The first section is the intent sentence: the
  problem the feature solves today. The surface follows from that and from
  the samples, never from the old code. A reason that only explains why
  the old design was built stays out of it.
- **Prove every behaviour on every sample.** Each surface has one full
  example per sample: a request and its response, a message and what is
  stored. For the other rules one line per sample is enough, and samples
  that behave alike share it. A rule that cannot be shown on a sample says
  why the sample does not reach it.
- **Spec the feature as if it were new.** Say nothing about the old version,
  its removal or its history: the agent builds what the spec says, and a
  sentence about the old code is a hint at it.
- **Generic, with the samples as examples.** Names come from the rule (a
  type named after the role it plays), not from a sample (a type named
  after the first config that used the feature), or the second instance
  clashes with the first.
- **Every error case decided.** For each way an input can be wrong (missing,
  malformed, duplicated, conflicting), say what happens: fail at load, skip
  with a warning, or ignore. An undecided case is where the rebuild and the
  old code silently differ.
- **Reuse the platform's rules.** When the system already has a rule for a
  case (how things are named, when two names conflict, what a missing value
  shows), say the feature follows it, instead of writing a rule of its own.
- **Facts are cited, unknowns are listed.** Each fact the design rests on
  says where it was found and for which samples it holds; what could not be
  established is an open fact, and cuts nothing.
- **New input is surface too.** A renamed or new input key (an extension, a
  config field) is named in the spec, with every producer that must follow
  listed under scope.
- **Two copies.** The user's copy has everything. The clean-room copy
  leaves out "What goes" and the choices, states the decided rules as
  rules, and replaces a source that points into the old code or into an
  out-of-scope file with "checked in the producer".

## Sections

1. **Intent**: the sentence, its "and also" points, and apart from them
   the past reasons that are left out.
2. **Samples**: a table, one column per sample: its size, the shape it
   takes (how its entries are known, which keys and options it sets; or
   which way of using the feature), its status (served, written but not served, planned,
   served elsewhere), what you decided for it (serve, leave room, drop),
   how the rebuild proves it (the real input, or a fixture and what
   deploying it still needs), and its consumers.
3. **Facts this rests on**: numbered, each with its source and the samples
   it holds for; the open ones marked "not known".
4. **Behaviour**: the term for the feature (from the glossary, or a new one
   defined in one sentence), then per surface (read, live, write, loading)
   the rule with an example per sample. A surface no sample needs says so
   in one line.
5. **Scope**: a table of every area the feature touches, each **in**,
   **out** or **follow-up**: the feature's own package, each consumer, each
   producer or generator that writes the feature's input, generated files,
   and deployment (config, schemas, charts). For each consumer that is in,
   its new request and what it does with the answer, including what it
   could do now that it did not before. For each area that is out, what it
   would need, so the agent can report it.
6. **What goes**: the old surface items the spec leaves out, each with what
   makes it unnecessary for every sample. This section is for the user and
   is removed from the copy the clean-room agent gets.
7. **Choices for the user**: only visible changes (as the skill's "Who
   decides what" defines them), the scope, and a cut with significant
   changes in several places.
   Per choice, the options as wholes (what we do, what we get, the
   downside), your pick first, and which fact or sample the choice depends
   on. Scope is always one, with how a consumer's change lands:
   - **in the same branch**: nothing is ever broken; the review spans
     packages and often languages;
   - **in its own branch, merged right after**: each review stays in one
     package; the consumer is broken between the two merges unless they
     land together;
   - **in its own branch, after a compatible step**: the old surface stays
     until the consumer has moved; nothing breaks, the code is larger for a
     while;
   - **not now**: the consumer is out of scope and changes in a later pull
     request; it is broken until then, and the spec says what it will need.
8. **Decided; say if you object**: every other choice, one line each with
   your reason, and the assumptions that stand in for an answer the user
   did not have.

## Smells

- **Every old item survives.** Step 4 was skipped, or the facts were not
  read in the producer's code.
- **The spec is shorter than any sample needs.** An item was cut on a fact
  that holds for one sample only, or on what one consumer happens to use.
- **One sample, or all samples alike.** The spec cannot tell intended
  generality from accidental complexity; report it as too few samples.
- An option that keeps an item "for later" without a sample that needs it.
- A name or type taken from a sample.
- A rule that repeats one the platform already has.
- **A fact without a source in code or config.** It reads as true and is
  built on; check it before the spec leaves your hands.
- **An example that breaks its own rule.** Run each example's numbers
  through the rule it stands under.
- **An error rule the scope cannot meet.** A rule that needs a change in
  code the scope leaves out is a choice for the user or a follow-up.
