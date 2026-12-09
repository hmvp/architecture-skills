# model.json

One JSON file describes the whole page. `scripts/build.py model.json [-o out.html]` checks it and writes the page
(default `index.html` next to the model); `scripts/check.py model.json` only checks; `scripts/cites.py model.json` prints each cited `file:line` with its code; `scripts/shoot.py page.html outdir [l1#tick ...]`
takes screenshots (spec `page`: the whole page at 1800×7000, for the details panel and tables; in the default list). `references/example-model.json` is a complete model. All coordinates are SVG pixels, origin top left.
Text is plain: no HTML or markdown anywhere.

## Top level

| field | |
|---|---|
| `meta` | required, below |
| `level0` | required: the product among its external products |
| `control` | optional: control structure (STPA), drawn under level 0 |
| `level1` | required: the product's functions |
| `level2` | optional list: one level-1 function decomposed per entry |
| `details` | required: `{<box id>: {text, files?}}`; feeds the details panel and the box tooltip (name + first sentence of `text`); `files` is shown in mono above the text |
| `scenarios` | required list, below |
| `code` | optional: code overlay, below |
| `hidden` | optional: `{label, flags}`; elements with any of `flags` (from `sim`, `build`) start hidden; a toggle labelled `label` in the View row shows them |
| `openEnds` | optional list of `{end, status, where}`: the Open ends table |
| `openEndsLead` | optional: the text above it (default: a fixed sentence) |
| `concepts` | optional list of `{term, meaning, where, glossary}`: the Concepts table |
| `conceptsLead` | optional: the text above it (default names `meta.glossary`) |
| `conceptsNote` | optional: a muted line under it |
| `tables` | optional list of `{title, lead?, columns, rows}`; drawn after the concepts; the first column is bold |

`meta`: `service` (the service's directory as a path from the repository root, `.` when the repository is the service; in the tab title), `product` (the product's name), `title` (page heading), `intro` (paragraph under it),
`purpose`, `viewpoint` (first lead of level 0), `source` (what it was drawn from, in the footer), `glossary?` (path of the glossary),
`allowUpper?` (tokens allowed in upper case in flow labels, such as `PLC`), `banned?` (words the glossary says to avoid).

## Figures

Every figure has `W`, `H`, `boxes`, `flows`, and optionally `alt` (the SVG's aria-label) and `notes`: `[{x, y, text, anchor?}]`, italic
muted text, `anchor` `start` (default), `middle` or `end`.

- `level0`: `lead`. No scope: the product is a `prod` box.
- `control`: `title`, `lead`. Authority top to bottom, commands down, feedback up.
- `level1`: `lead`, `scope: {x, y, w, h, name}` (the product, name in the lower right), `bands: [{y0, y1, kind, label, ly?}]`: a tinted
  row across the scope for `strat|tact|oper|supp`, its `label` right-aligned at x = scope right − 12, y = `ly` (default y0 + 32).
- `level2[n]`: `of` (the level-1 box decomposed), `title`, `lead`, `scope` (stands for `of`; give it the same name). Boundary flows start or
  end on the scope by naming `of` as `from`/`to`. Context boxes outside the scope carry flag `ctx` and the id of the level-1 function
  or external product they stand for. A code may sit on several boundary flows when the flow forks. A boundary flow ends at the scope's edge;
  which part takes it is told by where it arrives and by the parts' details.

`boxes` is an object keyed by id: `{x, y, w, h, name, kind, flags?, sub?, mono?}`. The name is wrapped to the box width, then `sub`
(small, muted) and `mono` (monospace) lines; all centred vertically.

| kind | drawn as | flag | drawn as |
|---|---|---|---|
| `strat` | violet fill and border | `sim` | dotted border, "sim" tag top right, hideable |
| `tact` | blue | `build` | dashed border, "build" tag, hideable |
| `oper` | teal | `ctx` | dashed border (level-2 context box) |
| `supp` | amber | `plan` | planned function: grey, dashed, "planned" tag; not hidden |
| `ext` | grey (external product) | | |
| `prod` | blue, 22px name (the product on level 0 / control) | | |

`flows` is a list: `{id, from, to, label, full?, kind?, flags?, pts, lab?}`. `pts` runs from `from` to `to`; the arrowhead is at the end.
`label` is drawn on the figure, `full` (default `label`) in the tooltip and the details panel. Kinds: `""` information flow (solid),
`trig` trigger (dotted, carries no information), `mech` mechanism (amber dashed, from a supportive box, no label), `plan` planned
(grey dashed, italic label). Flags `sim` (dotted) and `build` (dashed) as for boxes.

Point shorthands in `pts` (build.py turns them into `[x, y]`; the page only sees absolute points):
- `[x, y]` absolute.
- `"<box id>:<side>:<fraction>"` a point on a box edge: side `l|r|t|b`, fraction 0–1 along the edge from its left or top end.
  On level 2 the box id may be `of` (the scope). The point moves with the box.
- `["=", y]` same x as the previous point; `[x, "="]` same y as the previous point.

`lab` places the label: `s` segment index (default: the longest segment), `t` fraction along it (default 0.5), `side` `a` above
(default on a horizontal segment: centred, 6px up), `b` below (centred, baseline 15px down), `r` right (default on a vertical
segment: starts 7px right, 4px down), `l` left (ends 7px left); `dx`, `dy` shift in px; `wrap` maximum width in px, wraps the label
into 14px lines. A flow lit in several steps of a scenario shows all its numbers on one badge (`3·6`, a pill); a box listed in a
step gets its badge on its top-left corner. Badges and code-view unit texts place themselves: a flow badge takes the first clean
spot on its longest segment (at 0.8, 0.2, 0.65, 0.35, 0.5; 0.2 first when `t` > 0.5), then on the next-longest segments, clear of
the flow's ends, labels, boxes and earlier badges; a unit goes under its box, or above it when that is clear and under is not.
check.py warns only when no clean spot exists; then move or shorten the label, or lengthen the segment.

Ids: a box id names one thing. The same id may appear in several figures for the same thing (same name, one `details` entry), such as
an external product on level 0 and level 1, or a level-2 context box. Flow ids are unique in the model; no id is both a box and a flow.

## Scenarios and code

`scenarios`: `[{id, name, type, intro, notes?, steps}]`, shown as chips over level 1 in this order; `#<id>` in the URL picks one.
`type`: `chain` (the timed functional chain), `normal`, `start`, `error`, `build`. `notes` are red pills `{x, y, text, anchor?}` on
level 1 while the scenario shows (timings of the chain). `steps`: `[{flows, text, same?}]`; `flows` lists level-1 flow or box ids
lit in this step; `same: true` gives the step the number of the step before (order open). A scenario that lists a hidden element
switches the hide toggle on.

`code`: `{reading, functions: {<level-1 box id>: {status, unit, text}}, findings: [{ids, text, type?}]}`. Adds the toggle
"Code vs diagram" (`#code`) to the View row under the scenarios, which holds what is a way of looking and not a scenario: a
dot on each listed box (`own` green: own code unit, `shared` amber: shares a unit, `spread` red: spread over several units,
the one with measured harm behind it, `partial` violet: partly built), `unit` under the box, `text` in the details panel with what the
status means for a change; the findings are its steps, `ids` lit. The id `code` is then reserved.
- `reading`: always `skill functional-architecture-diagram, references/reading.md`. It tells whoever reads the model, a
  person or an agent without this skill loaded, where the records' implications are. It names the skill, not a path: the
  skill may be installed anywhere.
- a `spread` or `shared` function's `text` names the function's own logic with `file:line`, its rough size, and what else
  the unit holds or where the other places are.
- finding `type`: `dependency` (code of one function uses code of another, no flow between them; `ids` are the boxes involved) or
  `interface` (a flow no call, type or message carries; `ids` has the flow). Leave it out for any other finding.

## Page

`?fig=l0|control|l1|l2-<n>` shows only that figure (l1 with its scenario bar); `?fig=l1#tick` with a scenario. Click a box for the
details panel (flows in and out; the code status in the code view). Previous/Next, arrow keys and "Whole path" step a scenario.

## Coordinate conventions (from the example)

- Figure width 1706 for all figures. Level 0 H 400: product box in the middle (the example: x 688 w 330, y 40, h 330), wide
  enough for its name at 22px; external boxes x 100 (left, inputs) and x 1376 (right, outputs), w 230, each as tall as its
  flows need; flows horizontal, about 30px apart, request above feedback.
- Level 1 H 884: scope x 240–1480 (y 14, h 856). External boxes left x 16 w 140, right x 1550 w 140, stacked, tall enough for
  their flows. A product that gives input and takes output appears on both sides with two ids; one that answers what it is
  asked (a request and its feedback) appears once, beside the function that deals with it; one that two functions far apart
  deal with may appear twice on one side.
- Function boxes 150×56 in columns 200 to 250px apart from x 276 (the example: 276, 516, 746, 996, 1196); a box spanning two
  columns is about 380 wide. A box that takes a request and its feedback on one edge is at least 72 high, so the two can run
  45px apart. Band rows: strat 15–200 (boxes at y 80), tact 200–420 (y 240), oper 420–780 (y 460, a second row at y 580 to
  640), supp 780–869 (box y 790, h 48, under the functions it carries). A band without functions is left out and its
  neighbours take the space.
- Lanes: vertical flows leave a box at fractions 0.1 … 0.9 of its edge; horizontal runs between rows use the free y in the
  gaps between the rows of boxes, one lane per flow, 15px or more apart; runs between columns use the gaps between columns.
- Level 2 H 540: scope x 330 w 1110 (the example: y 110, h 410, which leaves room above it); parts 270×78 in columns x 360,
  750, 1140; context boxes left x 30 w 190, right x 1530 w 170, above the scope at y 14.
  A context box sits where its flow enters, as IDEF0 draws it: C flows from above the scope, I flows from the left, O flows to the right.
- Keep a 320×44 area free at the scope's lower-right corner for its name (level 1 and 2). Set a band's `ly` when a lane runs
  under the default label position. Keep flow ends at least 12px long, so the arrowhead has room.

## Checks

Errors (check.py exits 1; build.py still writes the page and exits 1):
- a required field is missing, or a kind, flag, type, status, finding type or label side is not one of the listed values; a key
  occurs twice
- a flow `from`/`to`, scenario step, `details`, `code` entry, `of` or context box names an unknown id (steps and code: level 1 only)
- a flow id occurs twice; an id is both a box and a flow; a scenario id occurs twice or is `code` while `code` exists
- the same box id has different names in two figures (the level-2 scope counts as its `of` box)
- a point shorthand cannot be resolved; a flow segment is not horizontal or vertical
- a flow's first or last point is not on the edge (±1px) of its `from` or `to` box
- a flow segment passes through the interior of a box in its figure
- two boxes overlap; a box or scope lies outside the figure's W×H
- on level 1, a strat/tact/oper/supp box has its centre outside every band of its kind
- two flows run along the same line for more than 4px
- a level-1 flow of kind `""` or `trig` appears in no scenario
- a level-2 figure's coded boundary flows (label starting C, I or O + digit, with direction) differ from the coded flows of its
  `of` box on level 1

Notes (`NOTE`, shown but not counted as warnings; look at the screenshot and move the label if it reads badly): a scenario badge
on its own flow's label, where the flow is too short for both; a code-view unit text crossed by a flow in both of its spots;
a level-1 strat, tact or oper function with no outgoing or no incoming flow (mechanism and planned flows not counted,
planned functions skipped): find who uses its result or what feeds it, in the code; no repository above the model holds the
`meta.service` directory, so the citations were not checked.

Warnings (text estimated at 6.2px per character of an 11.5px label, scaled by font size; mono 6.3px; 14px per line):
- each pair of crossing flows, with the points; on level 1, more than 2 crossings in the default view (hidden elements left out)
- a label's estimated box, placed as the page places it, overlaps a box or another label, or is crossed by another flow
- level 1's default view has more than 65 elements (boxes + scope + bands + flows + non-empty labels + sub and mono lines) or more
  than 12 function boxes; level 0 has more than 9 boxes
- a box's name line (wrapped as the page wraps it), `sub` or `mono` is wider than the box
- a flow label has an upper-case letter outside a leading C/I/O code and `meta.allowUpper`
- a function box's name is not capitalised words; a function box has no `details` entry
- a `meta.banned` word in a name, sub, label, full, scope, band label, note, details text or scenario text (not in files, mono or code)
- no scenario of type `start`, none of type `error`, or fewer than 3 scenarios
- `code` whose `reading` does not name the reading guide
- a `file:line` in a details, code, scenario, open-end or table text that names no file in the repository (a path starting
  with `/` is taken from the repository root; any other path is looked up among the service's own
  files first, then shared packages and other services), or a line past the end of that file
- a band label crossed by a flow or overlapping a box or label (set the band's `ly`)
- a flow's first or last segment is shorter than 12px
- the scope name (levels 1 and 2; 26px, right-aligned 16px in from the scope's lower-right corner) overlaps a box, note or label,
  or is crossed by a flow
- in the code view, a `unit` overlaps a box or label or is crossed by a flow both under its box (baseline +13) and above it (−6)
- per scenario, whole path, after placement: a badge (circle r 10, a pill for several numbers) overlaps another badge, a label or
  a box it does not sit on, or is closer than 14px to its flow's end (on the arrowhead); a `notes` pill overlaps a box, label or badge of that
  scenario, or is crossed by a flow (hidden elements count only when the scenario shows them)
