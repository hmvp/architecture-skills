---
name: functional-architecture-diagram
description: >-
  Functional Architecture Diagrams (FAD) of a service: what it does as
  functions and information flows, compared with how its code is organised.
  Use when asked for a functional architecture diagram or FAD, to check where
  a service's code and its functions differ, or to find what to split, merge
  or improve in code that has a diagram.
metadata:
  status: beta
---

# Functional architecture diagram

A FAD shows what a service **does** for its users, in the domain's words. A
**function** is a box a domain expert would recognise without ever seeing the
code; it is never a class, a file or a library. How the code is organised is
recorded separately (step 7), so the two can be compared.

You write one `model.json`; the bundled scripts build the page, check it and
take screenshots. In the commands below `<skill>` is the directory this file
is in, wherever the skill is installed; the scripts need only Python 3, and
`shoot.py` a headless Chromium. Output goes to the directory the request
names: `model.json`, `index.html`, `shots/`. When it names none, use
`functional-architecture/<service's name>/` inside a directory the repository
keeps out of git (`target/`, `build/`, `out/`) and say where it is. When the
output lies outside the repository, set `FAD_REPO` to the repository's
directory for every script: they find the cited code through it.

- [`references/model.md`](references/model.md): the model's fields, the
  layout rules, the coordinate grid and what the checker tests. Read it
  before writing a model.
- [`references/example-model.json`](references/example-model.json): the worked
  example, a small greenhouse climate service (its code is not part of the
  skill). Copy its layout habits, not its content.
- [`references/reading.md`](references/reading.md): what the code records of a
  finished diagram imply, and how to get refactoring candidates from them.
  Asked for candidates on a service that has a diagram, follow that file
  with the diagram's `model.json` and the code; the drawing steps below are
  not needed.

## Steps

### 1. Learn the domain's language

Read the service's glossary when it has one (a `GLOSSARY.md`, a domain
section in the README or the docs), its README, ADRs and `docs/`, then the
entry points and the code that talks to the outside: topics, tables,
endpoints, files. A machine-readable description of its interface (AsyncAPI,
OpenAPI, a schema) lists those faster than the code does. Without a glossary,
collect the terms the README and the code's own names use; another service's
glossary does not apply. Draw from the checked-out working tree.

Set `meta.service` to the service's directory as a path from the repository
root (`.` when the repository is the service); the checker finds the cited
code through it. `meta.source` names the commit
(`git log -1 --format=%h -- <service>`) and the month the model was drawn
from, or says "the working tree" when the code has no commit yet.

Done when you can say in two sentences what the service is for, in the
domain's words, and list every external product with what it gives and takes.

### 2. Level 0: scope and external products

One box for the product, external products outside it: left when they give
input, right when they take output, on both sides when they do both. Write
`purpose` and `viewpoint`.

Flows are information, named in lower case with the domain's noun. Keep a
capital only for a proper name, an acronym, or where the glossary's capital
tells a term from the ordinary word, and list those in `meta.allowUpper`.
Qualify a word that has several meanings in the domain every time you write
it (four kinds of "mode" in one plant's control).

- A client that asks and gets an answer (request and response) sits once, on
  the side of the function that serves it. A product whose input and output
  different functions deal with sits on both sides.
- A person who uses the product through a device (a player with a headset, a
  user at a screen) is an external product like any other: what they do is
  input, what they see and hear is output. Split what they do into one flow
  per function that deals with it.
- The giver of an input is the product that delivers it at run time; name its
  author in the details.
- Log output is a flow only when something reads it; otherwise it belongs in
  the details.

When the service sets the state of equipment or of another system, which may
refuse or be overruled, add the `control` figure: who has authority over what,
commands down, feedback up. A notification to people is not a command.

Done when every topic, table, endpoint and file the service reads or writes
belongs to one level-0 flow. Split a level-0 flow when two functions own parts
of it.

### 3. Level 1: the functions

Follow the method's order:

1. **Operational flow**: input, processing, output, left to right.
2. **Steering**: for each operational function ask what changes its work
   while it runs, and put that function above it, in the tactical band. A
   function that watches or checks without steering (validation, alarms) is
   operational: it sits beside or below what it watches. Settings read once
   at start are not steering. A band that would stay empty is left out.
3. **Strategic** on top: what sets the service up or decides across the whole.
4. **Supportive** at the bottom: the mechanism the others run on. It gets
   no arrows for what it carries; its details name the functions that run
   on it.
5. Connect each external product to the function that deals with it.

| Kind of service | Operational flow is | Steering is usually |
|---|---|---|
| Controller | acquire, compute, publish | modes, parameters, schedules, alarms |
| Translator or pipeline | receive, translate, deliver | subscriptions, schemas, health |
| Frontend | one function per app, the user on one side and its API on the other | navigation, session; an app's own steering goes on level 2 |
| Library | what callers get from it | configuration |
| Interactive application or game | one function per thing the user does with it | what moves the user from one to the next, saved state |

A library whose entry point runs a process of its own (a thread, a pipeline)
is drawn as that process, with the caller as an external product.

Name every function with a capitalised noun phrase from the glossary
("Planning", not "Plan"); where the method's word and the glossary's clash,
the glossary's wins. In every text call a box a function, also where the
code or the domain says "module".

Give what runs only in simulation or tests the `sim` flag, what runs at
build time the `build` flag, and hide both by default. The default view must
still show what the service is for: when its main work happens at build
time, keep the flag and hide only `sim`.

A **trigger** (`trig`) is an event that starts something: a tick, a probe, a
task that stopped. Draw one where a function sets another going; the order
in which things happen belongs in a scenario (step 5).

Place and route the boxes by the Layout rules in
[`references/model.md`](references/model.md).

**One function, one box.** A function is drawn once, however many places in
the code do its work. When another function does what a box is named for (a
box Reading Validation, while the function that takes a setpoint override
checks it against its own copy of the limits), draw what it hands to that
box and the result back, also when the code does the work inline. A reader
who sees no flow concludes it does not happen. Draw two boxes only when the
domain tells the two apart, and name them so.

**Budget**: 6 to 12 functions and 65 elements in the default view. Start-up
settings are the usual way to blow it. Settings are what comes from outside
at start: the environment, arguments, files. Draw one settings flow into the
function that reads them (the strategic one, when there is one), draw an
onward flow only where a scenario follows that setting, and put the rest in
the details. What one function
works out at start for another (filters, tables, schemas) is information like
any other. When the budget still does not hold, fold into the details in this
order: settings flows no scenario follows, build-time elements. Then draw
fewer boxes: merge two functions the domain barely tells apart, merge two
external products that are one party to the domain, or draw sibling functions
(the rooms of a game, the handlers per message type) as one function and
decompose it on level 2. A flow that "one function, one box" asks for is
never folded: without it the figure says something false. When only such flows keep the figure over 65, leave it
over and say so in the report; a clean layout matters more than the count.

Done when every level-0 flow enters or leaves exactly one function, every
function has a `details` text with its code paths, no details text has its
function do what another box is named for without a flow to that box, and for
every operational function the details say what steers it: a function,
start-up settings only, or nothing (an open end for step 6).

### 4. Level 2, only where it earns its place

Decompose a function when the domain's own structure hides inside it: the
controllers per subsystem inside a control function, the handlers per message
type inside a translator. Its boundary flows carry the same C, I and O codes
as on level 1. Level 2 is the deepest level.

Done when each decomposed function's boundary flows carry its level-1 codes.

### 5. Scenarios: follow the information

A scenario numbers the flows one piece of information takes. Write:

- the one **chain**: the service's main loop or path, with its timing;
- two to four normal uses: a user changes something, an external product
  changes state;
- start-up or restart;
- at least one **error**: an input that never arrives, a dependency that is
  down;
- build time, when the service generates something others consume.

Steps whose order is open share a number (`same`). Give every step at least
one flow where you can. Something that does not happen ("no value arrives") is
told in the step's text, on the flow that would have carried it. Verify every
sentence of every step in the code before you keep it, and keep the
`file:line` in your notes for the report. Take every line number from one
file at a time (`grep -n`, or a read of that file alone): `cat -n a b` keeps
counting into the second file. Cite a file of the service by its path inside
the service, and a file outside it, such as a shared package, by its path
from the repository root; start that path with `/` when the service has a
file of the same path (`/justfile:27`).

Done when the checker no longer reports a flow in no scenario and each step
was verified.

### 6. Read the diagram for what is missing

Look at the diagram, not the code: an operational function nothing steers; a
command nobody follows up; an input whose loss nobody would notice; an output
nobody takes; a strategic row that only sets things up. Record each as an open
end with status `to judge`: whether it is a gap is the team's call. Draw a
`plan` flow only for what the code or the docs themselves name as planned.

A function with no outgoing flow may be a missing flow instead: step 7 looks
up whether another function does the same work, and the open end goes when it
does.

Done when the diagram has been read for each of the five, and every one found
is an open end.

### 7. Code against diagram

Per function: `own` code unit, `spread` over several, `shared` with other
functions, or `partial` (partly built), with its main unit. A unit is a
module or a type: something with a name and a boundary of its own. Judge
every function at that grain: a function whose logic sits in a type of its
own is `own` with that type as its unit, also when the file holds more; one
whose logic lies as loose functions among another function's code is
`shared`.

The status follows the function's main unit, the one that holds the larger
part of its own logic: `own` when that unit is the function's alone, `shared`
when it also holds other functions. A function is `spread` only when the same
rule or decision is written in two places (a copy, or two policies for one
thing), or when no unit holds about two-thirds of its logic. A function that
is both is `spread`, and its text names the unit it shares. A function
decomposed on level 2 whose parts each have a unit of their own has its logic
where the decomposition puts it: judge it by its parts, and say so in the
text. A smaller piece
elsewhere (a helper, a value worked out at start, a default) is named in the
entry's text and leaves the status as it is: when every function is `spread`,
the record tells a reader nothing. Look both ways:

- **From the code**: which function does each unit belong to?
- **From the function**: where else is its work done? Search the code for the
  call that does it (the validator, the cache write, the publish), not for
  the unit you already know. A second place that applies the function's
  rule again makes the function `spread`: record it in the function's entry
  and as a finding, with what differs between the places; the diagram needs
  the flow from the function that hosts it (step 3). Two functions that call
  the same method of a type they both handle (its topic name, its
  serialisation) do not do each other's work: that rule is written once, on
  the type.

A reader will ask of every function that is not `own` what a split or a merge
would move, so record it now, while you have the code open:

- For a `spread` or `shared` function, the entry's text names the function's
  own logic (the code that would be wrong only for this function) with
  `file:line` and its rough size, and what else the unit holds. Where the
  framework makes two functions be built together, say which part is that
  wiring and which is logic. Name a sibling function that is `own` under the
  same framework, when there is one.
- **Dependencies without a flow**: list what each function's unit imports or
  calls from another function's unit. Where the diagram has no flow between
  the two, either the flow is missing (draw it) or it is a finding of type
  `dependency`. What the start-up function hands the others when it builds
  them is start-up settings (step 3, Budget): told in the details, neither
  drawn nor a finding.
- **Flows without an interface**: a flow that no call, type or message
  carries in the code is a finding of type `interface`, with what carries it
  instead (shared state, a convention).

Then the findings, most important first, each with `file:line`. Set
`code.reading` as `references/model.md` says. Describe; propose no
refactoring: candidates are drawn from these records on request, with
`references/reading.md`.

Done when the second search has been run for every function, the imports
between units have been compared with the flows, and every function
`check.py` notes as having no outgoing or no incoming flow is explained: an
open end, a flow you had missed, flows folded for the budget (step 3), or a
source or sink by nature (a schedule, a log).

### 8. Concepts

Every domain word on a flow or in a text goes into `concepts`: meaning, where
it appears, whether the glossary has it. Function names are defined by their
details and stay out. Call out a word with two meanings in its meaning. Put
this service's own glossary's _Avoid_ words in `meta.banned`, the ones that
are wrong in every sense; without a glossary leave it empty and say so in
`conceptsLead`.

Done when every domain word on a flow or in a text has a `concepts` entry.

### 9. Build, check, look

    python3 <skill>/scripts/build.py <dir>/model.json
    python3 <skill>/scripts/shoot.py <dir>/index.html <dir>/shots

    python3 <skill>/scripts/cites.py <dir>/model.json

`cites.py` prints each sentence that cites a `file:line` next to the code at
that line. Read every pair; correct the number or the sentence.

Fix every `ERROR`. Fix each `WARN` or be ready to justify it. A `NOTE` marks
a spot to look at: in the screenshot, or for a function without an outgoing
or incoming flow, in the code (step 7). Then read every screenshot, the
`page-<n>` ones included: the checker
estimates, your eyes decide. Move boxes and lanes by the Layout rules in
`references/model.md`, and repeat until all hold:

- every label is readable, on its own flow, clear of boxes and other lines;
- level 1's default view has at most two crossings and reads left to right;
- all text sits inside its box, and the scope's name is not covered;
- each scenario lights a connected path, its numbers and timing tags clear of
  labels and arrowheads;
- in the code view (`l1#code`) the unit under each box is readable;
- the tables on the `page-<n>` shots say what you meant.

When `shoot.py` finds no browser and none can be installed, the checker's
estimates are all there is: fix every `WARN` and every `NOTE` about a label,
a badge or a text, and say in the report that nobody has looked at the
figures.

### 10. Report

The two-sentence purpose, the checker's summary line, whether the screenshots
were read, the open ends, every
claim you could not verify from the repository (who operates an external
product, what a planned feature will do), every name you coined because the
code's own was cryptic, and what you left out and why.
