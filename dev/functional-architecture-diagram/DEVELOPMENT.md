# Developing functional-architecture-diagram

## Where it came from

The skill was written while drawing the services of one private repository,
thirteen of them, by cheaper models following the skill and a reviewer
checking their work. Those diagrams are not here. What they taught is in the
skill's rules and in the decisions below; the first three commits are the
skill's history from that repository, and its worked example at the time was
one of those diagrams.

The worked example now is `examples/greenhouse`, a sample service in this
repository, drawn by following the skill.

## Testing a change

1. `just check`: the worked example must stay at 0 errors, with its
   citations resolving in `examples/greenhouse`. A warning or note that a
   change adds has to be explained: either the example is wrong by the new
   rule, or the rule is too broad.
2. `just shoot`: look at the level-1 figure, one scenario and the code view
   whenever the template or the checker's geometry changed. `shoot.py` needs
   a headless Chromium (see its docstring); where its libraries or fonts are
   not installed system-wide, set `LD_LIBRARY_PATH` and `FONTCONFIG_FILE`
   before you call it.
3. **A change to how a diagram is drawn**: have a fresh agent, on a cheaper
   model than you would use yourself, draw a service with only the skill as
   instruction: `examples/greenhouse` again, or better a service it has not
   seen. Ask it to report where the skill was unclear or fought it, and fold
   what repeats back into the skill. One sample service is a thin basis:
   rules that only a larger or different kind of service would test (a
   frontend, a pipeline, a library) need such a service.
4. **A change to how a diagram is read** (`references/reading.md`): give a
   fresh agent the question below and nothing else. Do not name the skill,
   the guide or the answer you expect.

   > There is a functional architecture diagram of the service `<service>`
   > at `<dir>`: `model.json` is its source, `index.html` the page built
   > from it. The service's code is in `<path>`. Question from the user:
   > given the functional diagram, can we improve the architecture by
   > splitting code so that code only contains a single functional unit? And
   > does that actually improve the code? Answer with `file:line`. Add a
   > section "How I worked": what you read to decide how to approach the
   > question, in order, and what in it was unclear, missing or misleading.

   Look at whether it found the guide, gave every record that is not `own` a
   verdict with a reason from the guide, and found dependencies the model
   does not list. Run it at most twice for one change: tuning the guide until
   an agent gives the answer you expected proves nothing.

## Decisions so far

- **A diagram shows functions, not code structure.** The first attempt
  followed the code's own parts and missed the point. The method is
  Brinkkemper & Pachidi 2010; `notation.md` here has every rule with its
  source.
- **The sources stay out of the skill.** `notation.md` was a reference file
  of the skill, read before drawing; almost all its rules repeated
  `SKILL.md`, so the few that did not were moved into the steps and the file
  came here. Change a rule in `SKILL.md` and in `notation.md` together.
- **Research outranks preference.** Where the literature and the author's
  taste differ, the literature wins, and the source is cited. The notes are
  in `research/`: `fad-related-work.md` (notations beyond the base paper),
  `fad-open-ends.md` (what a diagram can show as missing; concepts beside a
  diagram), `fad-code-implications.md` (what a mismatch between functions and
  code implies, and when not to split).
- **The primary information stays clean.** One hue per level; additions
  (code view, planned flows, timing) stay quiet and off by default. Details
  may change, such as a legend or the details panel; nothing is added that
  crowds the figure. A louder code overlay was tried and rejected.
- **Words come from the service's own glossary**, and a box is called a
  function because "module" often means something else in the domain.
- **A supportive function is a box without arrows.** A messaging function at
  the bottom is an example of one, not a rule. The paper draws its own
  communications module without flows and says they are left out for
  readability; information runs straight between an external product and the
  function that uses it. The skill once drew dashed "mechanism" lines from
  the supportive box: no source of the method has them, and a diagram that
  drew them to some users said the others did not use it.
- **Simulation and build time are hidden by default**, unless build time is
  the service's main work.
- **A function is one box**, however many places in the code do its work.
  A diagram that showed validation fed from one side only was read as "what
  goes out is not validated".
- **The diagram describes; it proposes no refactoring.** Candidates are drawn
  from its records on request, with `references/reading.md`.
- **A mismatch is a place to look, not a fault.** The evidence that a spread
  or shared function harms is thin, and Parnas warns against a module per
  processing step. Hence a verdict per record, with the history of changes
  read first. Two blind runs on a translator service left its most visible
  mismatch as it is, for good reason: its code changed per field type, not
  per function.
- **A function that watches or checks is operational**, not tactical: it
  steers nothing. An earlier wording left the row open and two agents read
  it two ways.
- **"One function, one box" outranks the budget.** A flow the rule asks for
  is never folded to get under 65 elements; a figure that says something
  false is worse than a full one.
- **`spread` means a rule written twice, or no main unit.** A function's
  status follows the unit that holds most of its logic; a small piece
  elsewhere is named in the text. With "any second place makes it spread",
  nine of ten functions of one service came out spread and the record said
  nothing.
- **Start-up settings are told, not drawn.** What the start-up function hands
  the others when it builds them is neither a flow nor a finding; rechecks
  that drew them put long lines across the figure.
- **The skill assumes nothing about where it is installed** or which
  repository it draws. Commands are given relative to the skill's directory,
  a model names the reading guide by skill and file, and the checker finds
  the cited code through `meta.service`.

## Open work

1. **The checker has no tests of its own**; the worked example is its only
   check.
2. **One sample service.** It has no history to read, so step 6 of the
   reading guide (what do the commits keep changing?) cannot be tried on it,
   and it is a controller: a frontend, a pipeline or a library would test
   other rules.
3. **The example's code is not in the skill.** Installed elsewhere, an agent
   reads the example model but cannot follow its citations.
4. **Level 0's product name.** The template wraps it as if it were 14.5px
   and draws it at 22px, so a long name needs a wider box than the
   conventions give.
5. **A bare `:NN`** after a path that was cited without a line is not
   checked.
6. **Checker noise.** A crossing between two hidden flows is a warning like
   any other, and the notes for a badge on a short flow add up.
