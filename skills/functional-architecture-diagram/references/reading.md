# Reading a diagram for what to improve in the code

A finished diagram records, per function, how the code holds it (`code` in
`model.json`, the "Code vs diagram" view on the page). This file says what
each record implies and how to turn the records into candidates for a
refactoring, with the sources. Use it when someone asks what to improve,
split or merge in a service that has a diagram.

The diagram describes. A mismatch is a place to look, never a fault by
itself: the base method wants a module per function [BP10 §3.1, §5], while
Parnas warns against one module per processing step [Parnas72]. Both are
right somewhere, so every mismatch gets a verdict with a reason.

## What each record implies

| Record | Means | Implies | How strong |
|---|---|---|---|
| `own` | the function has its own code unit | a change to the function is made in one place; nothing to do | the method's intended state [BP10 §3.1] |
| `spread` | the same rule is written in two places, or no unit holds most of its work | a change has to be found and made in each (Shotgun Surgery [Fowler18]); the copies drift apart | correlates with defects in three Java projects, partly explained by size, no causal proof [Eaddy08]; can be a sound trade-off [Passos21] |
| `shared` | its unit also holds other functions | the unit changes for several reasons (Divergent Change [Fowler18]); a change for one function can break another, and the function cannot be tested alone | design argument, no measured harm [SMC74; Martin14] |
| `partial` | partly built | belongs on the roadmap, not in a refactoring [Spijkman21 §3.1] | n/a |
| finding of type `dependency` | code of one function uses code of another, with no flow between them | the diagram misses a flow, or a helper sits in the wrong unit, or the code crosses a line the team wants kept (a divergence [Murphy95 §2]) | information first; decide per case |
| finding of type `interface` | a flow that no call, type or message carries in the code | the two functions are coupled through something implicit: shared state, a convention, files that change together [SMC74; Xiao16] | costly when the files change together [Xiao16] |

## Procedure

1. **List every record that is not `own`**: each `spread`, `shared` and
   `partial` function, each `dependency` and `interface` finding. One row
   each. No row leaves the list without a verdict and its reason; "nothing
   to gain" is not a reason, the reasons are in step 7. A model without
   findings of these two types was drawn before they existed: compare what
   each function's unit imports from the others with the flows yourself.
2. **Decide which is wrong: the diagram, the record or the code**
   [Murphy95 §6]. Read the cited code. When the diagram is wrong (a missing
   flow, a function drawn where the code has it), the verdict is "fix the
   diagram", and say what to change in it.
3. **`partial`** goes to the roadmap.
4. **`spread`**: do the places carry out the same decision? One rule
   applied in two places, or with two policies, is the strongest candidate:
   one rule, one place [Parnas72]. Steps that only touch the same data are
   not the same decision.
5. **`shared`**: write one sentence per function saying what the unit does
   for it. Then name the function's own logic: the lines that would be
   wrong only for this function. That logic is what a split moves. A unit
   is something with a name and a boundary of its own, a module or a type;
   functions lying among another function's code are not yet a unit.
   - **Read all the wiring, not its thinnest example.** List every
     closure, handler or callback the framework makes you write there, and
     what each does besides calling the function's logic. A rule, a branch
     or a message inside the wiring is logic that has not been split off.
   - **State the cheapest split first.** A framework that builds two things
     together fixes where the wiring sits, not where the logic lives: leave
     a thin shell where the framework needs it and move the logic it calls
     to the function's own unit [Meszaros]. Judge that split, not a redesign
     of the framework's use.
   - **Look for a sibling.** A function in the same code that is `own`
     although the same framework applies shows the split and its cost.
     Compare the two wirings side by side: what the sibling's contains and
     what this one's contains.
6. **Ask what changes in this code.** Read the history of the units
   involved and name the decision the commits keep changing (a new field
   type, a new device, a new mode). The smells behind `spread` and `shared`
   are defined by how changes happen, not by structure [Fowler18]. When the
   functions of a shared unit change together for that one decision, the
   unit follows the decision and a split by function would add a file to
   every such change; a better cut, if any, runs along the decision
   [Parnas72]. Say so, with the commits.
7. **Reasons to leave code as it is.** Only these count, and the row names
   which one, with the evidence:
   - the history shows the parts changing together for one decision
     (step 6): name the commits [Fowler18; Martin14];
   - the parts hide one shared decision (a message format, a store's
     layout) that is written down nowhere else [Parnas72]. A decision both
     parts read from a type or a setting they are given is already outside
     them and does not count;
   - neither part can be understood without reading the other [Ousterhout];
   - the function's own logic, wiring included, is a few lines, so its
     unit would do little behind its interface [Ousterhout; Fowler18, Lazy
     Element];
   - the code is organised another way on purpose (by data, by technology)
     and that serves a need the team wants kept [Tarr99].
8. **`dependency`**: which case is it?
   - information really passes: add the flow to the diagram;
   - a helper both functions use sits in the unit of one: candidate, move
     it to a unit of its own [Eisenbarth01 §5];
   - it crosses a separation the team wants: candidate, change the code.
9. **`interface`**: find what carries the flow. Make it explicit when it
   crosses two functions' units; when no information passes, remove the
   flow from the diagram.
10. **Rank the candidates by shown cost**, not by count [Xiao16]:
    - history: do the places change together, or does the shared unit change
      for different functions? (`git log --format=%h --name-only -- <path>`
      for commits that touch both places; `git log -L <start>,<end>:<file>`
      or the hunks of `git show` for which function inside a shared file a
      commit changed);
    - size of the function's own logic;
    - tests: does testing the function need the framework object or the
      other functions built first?
    A refactoring can bring regressions [Kim14]: say what guards the
    behaviour (which tests, which output stays byte-identical).

## Report

One row per record of step 1:

| Function or finding | Record | Verdict | What moves, or why it stays | Gain | Cost and risk |
|---|---|---|---|---|---|

Verdict is one of: candidate, leave (with the reason from step 7), fix the
diagram, roadmap. Put the candidates first, ranked. A candidate with a small
gain is still a candidate: rank it low and say so; "leave" needs one of the
reasons of step 7. Say for each claim
whether it comes from the diagram's records or from code you read now, and
give `file:line`.

## Sources

"part" marks a source read in part or through a summary.

- **BP10**: Brinkkemper, Pachidi, ECSA 2010.
  <https://doi.org/10.1007/978-3-642-15114-9_16>
- **Murphy95**: Murphy, Notkin, Sullivan, *Software Reflexion Models*, FSE
  1995. <https://doi.org/10.1145/222124.222136>
- **Parnas72**: Parnas, *On the Criteria To Be Used in Decomposing Systems
  into Modules*, CACM 1972. <https://doi.org/10.1145/361598.361623>
- **SMC74**: Stevens, Myers, Constantine, *Structured Design*, IBM Systems
  Journal 1974. <https://doi.org/10.1147/sj.132.0115>
- **Fowler18**: Fowler, *Refactoring*, 2nd ed., ch. 3 (part).
  <https://www.informit.com/articles/article.aspx?p=2952392&seqNum=7>
- **Martin14**: Martin, *The Single Responsibility Principle*, 2014.
  <https://blog.cleancoder.com/uncle-bob/2014/05/08/SingleReponsibilityPrinciple.html>
- **Eaddy08**: Eaddy et al., *Do Crosscutting Concerns Cause Defects?*, TSE
  2008. <https://doi.org/10.1109/TSE.2008.36>
- **Passos21**: Passos et al., *A Study of Feature Scattering in the Linux
  Kernel*, TSE 2021 (part). <https://doi.org/10.1109/TSE.2018.2884911>
- **Tarr99**: Tarr et al., *N Degrees of Separation*, ICSE 1999 (part).
  <https://doi.org/10.1145/302405.302457>
- **Ousterhout**: Ousterhout, in the discussion with Martin (the book's
  ch. 9 only in part). <https://github.com/johnousterhout/aposd-vs-clean-code>
- **Meszaros**: Meszaros, *Humble Object*, xUnit Test Patterns (web draft).
  <http://xunitpatterns.com/Humble%20Object.html>
- **Eisenbarth01**: Eisenbarth, Koschke, Simon, *Aiding Program
  Comprehension by Static and Dynamic Feature Analysis*, ICSM 2001 (part).
  <https://doi.org/10.1109/TSE.2003.1183929> is the journal version.
- **Xiao16**: Xiao et al., *Identifying and Quantifying Architectural
  Debt*, ICSE 2016 (part). <https://doi.org/10.1145/2884781.2884822>
- **Kim14**: Kim, Zimmermann, Nagappan, *An Empirical Study of Refactoring
  Challenges and Benefits at Microsoft*, TSE 2014 (part).
  <https://doi.org/10.1109/TSE.2014.2318734>
- **Spijkman21**: Spijkman et al., *Alignment and granularity of
  requirements and architecture in agile development*, IST 2021 (part).
  <https://doi.org/10.1016/j.infsof.2021.106535>
