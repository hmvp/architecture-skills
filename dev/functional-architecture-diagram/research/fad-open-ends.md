# Open ends for a FAD: notation, missing functions, coordination, terms

Research notes, round 2, 2026-12-05. Builds on `fad-related-work.md` (round 1). The case in mind is a
FAD of an advisory controller on board a ship: it sends commands to the ship's automation system, which
runs the plant. "Read" = I read the primary text (sections named); "summary" = abstract, catalogue
record, vendor summary or search snippets only.

## 1. Diagram comprehension and notation design

**Short answer.** Moody's Physics of Notations (PoN) gives nine design principles. The empirical results
that matter for a FAD:
- Recursive decomposition into levels helps end users most.
- Diagram size and layout flaws hurt understanding, and flaws hurt more than size.
- Colour is the fastest visual variable but must never carry meaning on its own.

A FAD with levels, colour that repeats vertical position, and text labels already does the main things
right. Its likely weak points are a crowded level 1, near-identical dash styles, and overloaded words
(section 4).

**Sources**
- Moody, *The "Physics" of Notations*, IEEE TSE 35(6):756–779, 2009, <https://doi.org/10.1109/TSE.2009.67>.
  **Abstract only** (paywalled, no open copy per Unpaywall). Instead I read Moody's open-access restatement:
- Moody, Heymans, Matulevičius, *Visual syntax does matter*, Requirements Eng. 15:141–175, 2010,
  <https://doi.org/10.1007/s00766-010-0100-1>. **Read**: sect. 3.4 and 5–13.
  - 3.4: the nine principles. Semiotic Clarity is "a 1:1 correspondence between semantic constructs and
    graphical symbols" (5.1: else symbol deficit, redundancy, overload, excess). 6.1: discriminability depends
    on "visual distance" and its requirements are "much higher for novices than for experts".
  - 8.1: complexity is the number of symbol *instances* per diagram; working memory "seven, plus or minus two";
    "Hierarchical structuring ... can improve end user understanding by more than 50%".
  - 9: cognitive integration needs an overview ("longshot") diagram and perceptual cues between diagrams;
    9.3.2: same symbol for the same thing at every level; 9.3.4: overview "limited to 7 ± 2 elements".
  - 10.2.1: colour is "detected three times faster than shape"; 10.3.1: "Colour should never be used as the
    sole basis for distinguishing between symbols". Test: convert to black and white.
  - 11: dual coding. Text supplements graphics; label all relationships (11.3.2), give definitions (11.3.3),
    put annotations on the diagram, not in a separate document (11.3.4).
  - 12.1: about 6 categories can be told apart, an upper limit on symbol *types*. 13: dialects per audience.
- van der Linden & Hadar, *A Systematic Literature Review of Applications of the Physics of Notations*,
  IEEE TSE 45(8):736–759, 2019, <https://doi.org/10.1109/TSE.2018.2802910>. **Summary** (abstract on the
  [Bristol portal](https://research-information.bris.ac.uk/en/publications/a-systematic-literature-review-of-applications-of-the-physics-of-/)):
  most of 70 applications adopted PoN "with little critical scrutiny". Use PoN as a checklist, not as law.
- Störrle, *Diagram Size vs. Layout Flaws*, ESEM 2016, <https://doi.org/10.1145/2961111.2962609>. Open copy on
  [DTU Orbit](https://backend.orbit.dtu.dk/ws/files/132539081/a31_storrle.pdf). **Read**: sect. 1, 2, 5.3–5.4,
  Table 4 (156 participants, 60 diagrams).
  - An element is "any line, shape, or textual label" that can be placed or hidden by itself.
  - Fitted "center sizes" are 44, 48 and 65 elements, depending on the data set.
  - Guidelines: flaw rate ≤ 0.5; "number of flaws should not exceed 15-20"; "prioritize reducing the number
    of flaws over reducing the number of elements". Flaws: crossings, overlaps, touching elements, bends.
- Purchase, *Which aesthetic has the greatest effect on human understanding?*, GD 1997,
  <https://doi.org/10.1007/3-540-63938-1_67>. **Summary**: edge crossings matter most (a critique notes two graphs).
- Heijstek, Kühne, Chaudron, *Experimental Analysis of Textual and Graphical Representations for Software
  Architecture Design*, ESEM 2011, <https://doi.org/10.1109/ESEM.2011.25>. **Summary**: neither diagrams nor
  text were significantly more efficient. The fast path is diagram plus text, not a diagram alone.

**Implications for a FAD, ranked**
1. **Cut a crowded level towards the center size.** Count elements Störrle's way: shapes (boxes, scope,
   bands), flows and labels. A level 1 with a dozen or more boxes and a few dozen flows is well above 44–65.
   Move the elements only some readers need, such as simulation and build-time functions and their flows,
   into a variant of the level (a cognitive-fit dialect).
2. **Fix layout flaws before cutting more.** Count flow crossings and bends with a script over the flow
   coordinates. At 15–20 flaws the level is at Störrle's limit. Moving a function out (item 1) removes its
   crossings; swapping the x positions of two flows often removes another.
3. **Keep the per-level hues, but code everything else twice** (10.3.1, 6.1).
   - Band hues are fine: they repeat vertical position.
   - Dash patterns that differ only slightly (for example 4 3, 6 4 and 7 4) cannot be told apart. Add a
     text tag ("sim", "build", "level 1") or merge the variants.
   - In scenarios, a current step and earlier steps that differ by hue only, and badges that do the same,
     fail the black-and-white test. Give the current badge a ring or a larger size.
4. **Graphic economy.** Count the symbol types (band boxes, external, variants such as sim and build,
   context, flow styles). Keep them near the ~6 limit; items 1 and 3 help.
5. **Overview at 7 ± 2 elements.** Level 0 (the product and its externals) is that overview. Keep it that
   small, and add round 1's purpose and viewpoint line (`fad-related-work.md`, section 3, item 6).
6. **Perceptual integration.** Give a child level's context boxes the same fill hue as on the parent level,
   and make the decomposed box a visible link down (`fad-related-work.md`, section 3, item 7).
7. **Definitions where the eye is** (11.3.3–11.3.4). Show the glossary's one-line definition as the box
   tooltip, not only in a separate details panel.

## 2. Missing functions in an advisory controller

**Short answer.** Five candidate functions come up for a controller that advises a ship's automation
system. Four are standard expectations of a control system on board:

| Function | Standard? | Where it goes in the FAD |
|---|---|---|
| Alert generation, handed to the automation system | Yes; presentation and acknowledgement belong to the alarm system | Alarm monitoring + a flow to the automation system |
| Data-link and staleness supervision | Yes (IACS E22) | Feature of value acquisition |
| Bumpless transfer | Yes | The function that switches between automatic and manual |
| Arbitration between controllers | Yes | Show it; no new module |
| Command follow-up (discrepancy) | DCS practice; weak sources | Feature of alarm monitoring |

**Sources**
- IMO Res. A.1021(26), *Code on Alerts and Indicators, 2009*,
  [IMO PDF](https://wwwcdn.imo.org/localresources/en/KnowledgeCentre/IndexofIMOResolutions/AssemblyDocuments/A.1021(26).pdf).
  **Read**: sect. 1–4.
  - 3.1: four alert priorities (emergency alarm, alarm, warning, caution). An alarm is a "condition requiring
    immediate attention and action".
  - 4.4–4.6: unacknowledged, silenced and acknowledged states; alerts reset only once the condition is rectified.
  - 4.13: required alert systems "should be functionally independent of control systems".
  - 4.17: time delays against false alerts from normal transients.
- IMO Res. MSC.302(87), *Bridge Alert Management*, 2010,
  [IMO PDF](https://wwwcdn.imo.org/localresources/en/KnowledgeCentre/IndexofIMOResolutions/MSCResolutions/MSC.302(87).pdf).
  **Read**: sect. 5, 6, 12, 13.1. It covers the bridge, so it applies to other on-board systems by analogy.
  5.2: "not more than one alert for one situation"; 5.1: consistent alert states in a distributed system;
  6.2.2: an unacknowledged warning escalates; 12.2: lost communication with a connected system is a warning;
  13.1.2: an alert is identified by cluster, function, alert code and time. IEC 62923 (paid) not consulted.
- IEC 60092-504:2016 (ship automation, control and instrumentation). **Table of contents only**, from the
  [VDE preview](https://www.vde-verlag.de/iec-normen/preview-pdf/info_iec60092-504%7Bed4.0%7Db.pdf).
  Relevant titles: 8.3.1 Remote controls, 8.4 Alert systems, 9.4 Power management systems, 9.6.3 Transfer of
  control, 9.6.6 Manual override, 10.3 System categories, 10.4.7 Network/integration of systems. Content not read.
- IACS UR E22 Rev.3 (2023), *Computer-based systems*,
  [IACS PDF](https://iacs.s3.af-south-1.amazonaws.com/wp-content/uploads/2023/08/10161629/ur-e22rev3.pdf).
  **Read**: sect. 1, 3, 7.2.
  Table 3: Category I = failure "will not lead to dangerous situations", II "could eventually lead", III "could
  immediately lead"; 3.2: Category I must not "influence the operation of systems in category II and category III".
  7.2.1 (4): "Data links shall be self-checking, detecting failures ... on the link itself and data communication
  failures on nodes connected to the link"; (5): "Detected failures shall initiate an alarm".
- ISA-18.2 / IEC 62682. **Summary only**: Tennant (Yokogawa), Control Engineering, Sept. 2013,
  [reprint](https://www.yokogawa.com/us/library/resources/media-publications/implementing-alarm-management-per-the-ansi-isa-182-standard-control-engineering/).
  Lifecycle stages A–J: philosophy, identification, rationalization, …, audit. An alarm needs "a response".
  Rough limit: about 6 alarms per hour, at most about 12.
- OPC UA v1.05.07. **Read**: Part 4 [7.38.1](https://reference.opcfoundation.org/specs/OPC-10000-4/7.38.1)
  (Good / Uncertain / Bad) and Part 8 [7.3](https://reference.opcfoundation.org/specs/OPC-10000-8/7.3).
  `Uncertain_LastUsableValue`: "Whatever was updating this value has stopped doing so".
- Eclipse Sparkplug 3.0.0,
  [PDF](https://sparkplug.eclipse.org/specification/version/3.0/documents/sparkplug-specification-3.0.0.pdf).
  **Read**: sect. 3.5, 5.3, 5.5. This is MQTT practice, the closest match for a controller that talks over
  a message broker.
  On an NDEATH, or on losing the broker, the host "MUST" mark metrics STALE: the data "was accurate at a time,
  but ... can no longer be considered current". One Primary Host per Edge Node; others in "pure monitoring mode".
- NAMUR NE 107. **Summary only**
  ([Endress+Hauser](https://www.us.endress.com/en/support-overview/learning-center/namur-ne-107)): device status
  Failure, Function check, Out of specification, Maintenance required.
- Bumpless transfer: Kantor, CBE 30338 notes,
  [04.03](https://jckantor.github.io/CBE30338/04.03-PID_Control_with_Bumpless_Transfer.html). **Read** the first
  part: in manual, "the controller is monitoring and tracking the manipulated variable, and always ready to take
  over".
- Rockwell PlantPAx *PCMDSRC*: priority Hand > Out of Service > … > External > Program > Operator. Hand
  "tracks the device state for bumpless transfer back". **Search snippets only**; the page returned 403.

**Implications for a FAD, ranked**
1. **Staleness supervision is often the largest gap.** A controller that waits for the first values at
   start-up and never checks their age afterwards has no dropout detection, even when the values carry
   timestamps. E22 7.2.1 asks for detection plus an alarm; Sparkplug and OPC UA mark such values STALE or
   Uncertain.

   Add a "freshness supervision" feature to **value acquisition**: each source's age against a limit above
   the longest silence the source may normally keep. Add flows "stale values" to alarm monitoring and to
   the mode-switching function (hold or force manual: a choice to make), and a scenario "input feed stops".
   If the controller already sends a heartbeat to an external watchdog, the supervision then runs both ways.
2. **Alarm monitoring hands alerts to the automation system, and does not become an alarm system**
   (A.1021 4.13; MSC.302 5.2).
   - Add a flow "alerts" to the automation system, on level 0 too, each alert with an A.1021 priority and
     an identity. Mark it planned until it is built.
   - Acknowledgement and presentation stay in the automation system.
   - ISA-18.2's philosophy and rationalization are documents, not boxes. Mention them in the details text.
3. **Make both directions of a mode switch explicit.** Automatic → manual is bumpless when the manual
   values start from the actuated values. Manual → automatic is not bumpless when the automatic control is
   built fresh from the parameters alone: any bump then depends on each controller's first output. Say
   which direction tracks in the mode-switching function's details, and add a scenario "user switches back
   to automatic". If seeding gets built, add a flow "actuated values as starting point".
4. **Show the arbitration that exists; no new module.** There can be three layers: the automation system's
   own mode (crew on that system versus the advisory controller); the controller's automation mode
   (automatic control versus a user setting values by hand); and a single control process (one replica,
   never two running at once), like Sparkplug's single Primary Host. Put the third in the infrastructure
   details. Say in the hand-takeover scenario how concurrent users are resolved, for example
   last-write-wins. Draw the first in round 1's control-structure view (`fad-related-work.md`, section 3,
   item 5).
5. **Command follow-up as a feature of alarm monitoring.** An actuated value says what a component was set
   to, not that it got there. Two cheap checks: Command ≠ Actuated for N s while the automation system
   follows the advice, and Setpoint ≠ measured position after the travel time (a valve can take over a
   minute). Add a flow "actuated values" into alarm monitoring, or widen an existing flow's label.
6. **Data quality states.** NE 107 and OPC UA provide the words (good / uncertain / bad) for showing values
   in a user interface. That is only a label change on the publishing function, once item 1 exists.

## 3. Coordinating several thermal loops

**Short answer.** Process control is normally layered by time scale: regulatory, supervisory, optimisation.
A decentralised supervisory layer of independent loops is normal, and preferred when loops interact weakly
and the active constraints stay the same. Ships have a standard **electrical** power management system. A
supervisory **heat** management function (ranking heat sources, dispatching storage) is still research; an
open thesis finds that earlier on-board load-allocation tools left heat demand out. So loop controllers that
exchange no information are a normal first layer, but not the whole story when they share a heat store or
water circuits.

**Sources**
- Skogestad, *Control structure design for complete chemical plants*, Comput. Chem. Eng. 28:219–234, 2004,
  <https://doi.org/10.1016/j.compchemeng.2003.08.002>.
  [Author copy](https://skoge.folk.ntnu.no/vgprosessregulering/papers-pensum/plantwide1-cce04_skogestad.pdf).
  **Read**: sect. 1, 2.2, 8.
  Layers are "separated by time scale" and "linked by the controlled variables, whereby the setpoints are
  computed by the layer above". 8: decentralised control "is preferred for non-interacting process and cases
  where active constraints remain constant"; MPC gives "coordinated control for interactive processes" but
  "requires multivariable dynamic model". 2.2: not one big controller, because of modelling and tuning cost.
- Baldi, *Modelling, analysis and optimisation of ship energy systems*, PhD thesis, Chalmers 2016,
  [PDF](https://publications.lib.chalmers.se/records/fulltext/234063/234063.pdf). **Read**: 4.4.4, 6.2.
  Proposes "an on board energy management system" for engines and boilers; of earlier tools, "none of these
  included heat demand", which can mean "up to 4% higher fuel consumption" in the case studied. Journal
  version: Energy Conv. Mgmt 124:344–356, 2016, <https://doi.org/10.1016/j.enconman.2016.07.009> (not read).
- IEC 60092-504 TOC (above): 9.4 Power management systems; no heat counterpart among the clause titles.
  IACS E22 Table 3 lists the PMS as a Category III example.
- Barone et al., *Enhancing shipboard waste heat management with advanced technologies*, RSER 2025,
  <https://doi.org/10.1016/j.rser.2024.114871>. **Search summary only** (open access, but the fetch returned 403).

**Implications for a FAD, ranked**
1. **Say why the loops exchange nothing.** A note such as "sub-modules exchange no information" can stay.
   Add that this is decentralised control without a coordinating layer, and that the coupling is physical.
   For example, a heat store charged by some loops and drawn by others couples those loops. The reader
   then sees a design choice, not an omission.
2. **Name the coordination hook.** A layer above coordinates through setpoints (Skogestad). In a FAD those
   setpoints are typically targets in the parameters, so the function that manages parameters is the
   interface a future heat management would write to. Draw a dashed, *planned* strategic box "Heat
   Management" with a flow "targets" into the parameter function, only if the team means to build one. Otherwise say it is
   absent in the level-0 purpose line.
3. **Do not present energy management as standard.** Only electrical power management is codified for ships.
   A heat optimiser is research-grade and needs a plant model; an existing simulation model of the plant is
   a candidate. It belongs on a *to-be* level 1.

## 4. Defining concepts alongside a functional architecture

**Short answer.** Three sources agree:
- DDD: one language per bounded context, used "in diagrams, writing, and especially speech", with module
  names taken from it.
- The FAD paper: names should be "terms that are well known in the business domain".
- arc42: "do not use synonyms and homonyms".

So box names come from the project's glossary. Where a word of the FAD method clashes with the glossary,
the glossary wins and the method's word gets qualified. The worst clash in a control domain: the paper
itself calls tactical boxes "control modules".

**Sources**
- Evans, *Domain-Driven Design Reference*, 2015, CC BY 4.0,
  [PDF](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf). **Read**: Bounded
  Context, Ubiquitous Language, Modules, Context Map.
  "Model expressions, like any other phrase, only have meaning in context." "Within a bounded context, use the
  same language in diagrams, writing, and especially speech." "Give the modules names that become part of the
  ubiquitous language." Context Map: "Describe the points of contact ... outlining explicit translation".
- Fowler, [*BoundedContext*](https://martinfowler.com/bliki/BoundedContext.html), 2014. **Read**: polysemes
  "could be smoothed over in conversation but not in the precise world of computers".
- arc42 [§12 Glossary](https://docs.arc42.org/section-12/). **Read**: "do not use synonyms and homonyms".
- Brinkkemper & Pachidi 2010. **Read**.
  4.1(a): substantivised nouns, "terms that are well known in the business domain are preferred". 4.2, step
  "Add control and monitoring modules": "the operational module flow is controlled by one or more control modules".
- Moody et al. 2010 (section 1): 5.1 symbol overload; 9.2.1 a shared prefix as a "noise word"; 11.3.1
  naming guidelines.

**Implications for a FAD, ranked**
1. **Use the glossary's name for the product.** If the glossary lists a name to avoid, keep it out of the
   diagram's title, header and scope label. Keep it only where code paths and topics still use it.
2. **Never write a bare "mode".** A controller can easily have four: the external system's mode, its own
   automation mode, a per-module control mode and a command-line run mode. Qualify every flow label that
   carries one. Rename a box whose name makes it read like the arbitration function when it is not. Add a
   modes table (owner, values, code type) to the conventions.
3. **Take box names from the glossary.**
   - If the glossary defines a function under its own name, the box takes that name, not a description
     such as "computation".
   - Use a word such as *plant* only in the glossary's sense, or define it in the glossary.
   - Call an alarm function **Alert Monitoring** once alerts have priorities. To IMO an alarm is one of four
     alert priorities. Add *Alert* to the glossary then.
4. **Untangle "module" and "control module".** A control domain's glossary may use *Module* for a part of
   the plant and *Control module* for one that is controlled. In the FAD method, "module" is any function
   box and "control modules" are the tactical band (for example "control modules sit above the operational
   modules they steer"). In page text, call boxes "functions" and the tactical band "steering functions".
   On a level where each sub-module controls one part of the plant, the meanings meet: say so and add the
   glossary names.
5. **Mark the translation boundary** (Context Map). Where the external system's words (its mode names, its
   tag names) become the product's own terms, the receiving function is an anti-corruption layer. Note it
   in that function's details and on the flow's full label. A gateway that maps message topics is a second
   translation point.
6. **Link terms to the glossary.** Capitalised glossary terms in details texts and flow labels could show
   their definition on hover (Moody 11.3.3). An unknown capitalised term then flags glossary drift.
7. **"Control" is a noise word** (Moody 9.2.1). In a control product it easily ends up in box names, flow
   labels, glossary terms and the product's own name. Items 2–3 remove some; add no more.

## Could not verify

- **Moody 2009 primary text**: paywalled. I used his open 2010 restatement, which may differ in detail.
- **van der Linden & Hadar 2019** (manuscript returned 403), Purchase 1997, Heijstek et al. 2011, Barone et
  al. 2025, Baldi et al. 2016 (journal version): abstracts, records or snippets only.
- **IEC 60092-504, IEC 62682, ISA-18.2, IEC 62923, NAMUR NE 107**: paid. Only a table of contents and vendor
  summaries; no clause content quoted.
- **DNV Pt.4 Ch.9** (control and monitoring systems): rules.dnv.com served HTML, not the PDF, so its rules on
  remote control, transfer of control and the station in control are unverified. Read it before claiming class
  requirements for advisory control.
- **MTP / VDI/VDE/NAMUR 2658 operation and source modes**: an "external" source mode would be a close analogue
  of an advisory mode. Found only a vendor API page and roadmaps.
- **Rockwell PCMDSRC**: snippets only, and two snippet versions disagree on the order of Hand and Out of Service.
- **Command-discrepancy monitoring in DCS blocks** (e.g. Siemens "monitoring time"): forum posts only.
  Section 2, item 5 rests on STPA (`fad-related-work.md`), not on a standard.
- **Kim et al.'s cognitive-integration theory**: known only through Moody's citation.
- **Störrle-style counts**: counting bends as flaws is my assumption. A count of flow-to-flow crossings
  alone misses flows that cross boxes or labels.
