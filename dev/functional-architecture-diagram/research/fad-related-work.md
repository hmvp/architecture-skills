# Functional architecture modelling after Brinkkemper & Pachidi (2010): related work

Research notes, 2026-12-05. Baseline: Brinkkemper, S., Pachidi, S., *Functional Architecture Modeling for
the Software Product Industry*, ECSA 2010, LNCS 6285, pp. 198–213 (pages from Crossref),
<https://doi.org/10.1007/978-3-642-15114-9_16>. The question: what has changed since 2010, and what should
a FAD with levels 0/1/2 and scenario overlays borrow from later work?

## 1. Short answer

No later paper **sets out a new FAD notation, and none restates the 2010 one.** The placement in bands
(strategic, tactical, operational, supportive; input left, output right) rests on the 2010 paper alone.
The figures of the later papers, checked 2026-12-09, do not keep it:

- Only Spijkman et al. 2019 draws a FAD in the 2010 notation: boxes with noun names, labelled flows and
  a scope rectangle. Four bands cannot be made out in its figures.
- Seele 2013 drops the notation and the placement in so many words.
- van der Werf & Kaats 2015 draw features inside the modules and the flows between features.
- Dingenouts et al. 2023 use a notation of their own.
- Molenaar et al. 2020 and Spijkman et al. 2021 show feature diagrams and no FAD.

The details are with each source below. The Utrecht follow-ups changed what surrounds the diagram:

- **Semantics and scenarios.** van der Werf & Kaats (2015) define a FAM as a tuple and a scenario as a
  *partial order over information flows*, drawn as a numbered overlay. The overlay as such is older. The
  2008 method that the FAD notation comes from has a Scenario Overlay: broad lines without numbers,
  drawn over the function diagram (source 19, sect. 3.3). The 2010 paper does not mention it and names
  scenarios as future research (sect. 5). The 2015 paper presents the overlay as something "one can
  use", not as its contribution, and does not cite the 2008 paper. Among the sources read, what it adds
  is the partial order and the numbers. They also derive the flows from event logs, which makes the
  diagram checkable against a running system.
- **Interaction checking.** Dingenouts, Klijs & van der Werf (2023, INORA) keep the functional view
  but model each interaction as a choreography and model-check it with Petri nets. This is the newest
  FAD-line paper I found.
- **Traceability.** RE4SA (Spijkman et al. 2019; Molenaar et al. 2020; Spijkman et al. 2021) treats the FAD
  as the architecture side of requirements traceability. Epic stories map to modules and user stories to
  features. It defines bottom-up *Architecture Recovery*, alignment metrics and granularity smells,
  plus practice lessons: colour coding, drill-down between levels, keeping the intended and actual
  architecture in step.

There is no FAD-specific work after 2023 in Semantic Scholar's list of papers citing the 2010 DOI. The
newest is the 2023 INORA paper. Outside that line, older methods are more developed exactly where a FAD
is thin. **IDEF0** separates controls (top) from mechanisms (bottom). **Arcadia** separates
functional chains from scenarios. **STPA** reads the vertical axis as control authority. **arc42/C4** say
which scenarios to pick and how to number them. So the field moved in semantics, tooling and
traceability. For notation, it pays to borrow from those neighbours.

## 2. Sources

"Read" means I read the primary text, or the sections named. "Abstract" means I saw only the abstract
or metadata.

### Functional architecture line (Utrecht)

1. **Brinkkemper & Pachidi 2010.** Read in full. Baseline. Scenarios appear
   only as future work (sect. 5: "In our future research we intend to inspect the incorporation of
   scenarios with the functional architecture diagrams"). That sentence is the only place where the word
   scenario occurs. The paper cites the 2008 method (source 19) once, in sect. 3.1, for "the notation
   and rules of Enterprise Function Diagrams", and does not mention that method's Scenario Overlay.
   Brinkkemper is an author of both papers. Why the overlay was left out is not stated. Table 1, adapted
   from Bass et al., lists
   "Separation of modules that “produce data” from modules that “consume data”". Section 5 claims the
   placement convention achieves this. The paper gives no separate notation for it.
2. **Salfischberger, van de Weerd, Brinkkemper 2011**, *The Functional Architecture Framework for
   organizing high volume requirements management*, IWSPM 2011,
   <https://doi.org/10.1109/IWSPM.2011.6046208>. Abstract only (IEEE paywall; abstract on the
   [UU research portal](https://research-portal.uu.nl/en/publications/the-functional-architecture-framework-for-organizing-high-volume-/)).
   Uses the functional and technical architecture to sort large volumes of requirements. Product
   management, not notation.
3. **Seele 2013**, MSc thesis *Modeling Functionality in Software Architecture*,
   <https://studenttheses.uu.nl/handle/20.500.12932/14922>. Read sections 4.3 and 5.2; on 2026-12-09 also
   section 4.2 and the passages a keyword search found in sections 4.1, 5.3 and 7.3 (of the figures,
   only 4.1 and 5.1 seen; page numbers are the thesis's own). Published as Seele, Syed, Brinkkemper,
   WICSA 2014, <https://doi.org/10.1109/WICSA.2014.40> (not read). Leaves the notation open, drops the
   placement scheme, numbers the arrows with the text in a legend, and adds technical requirements as
   modules. In effect, a looser FAD.
   - Sect. 5.2 (pp. 33–34): its notation "is not related to the one developed and used by Brinkkemper and
     Pachidi (2010)", and "The layout of the architecture does not follow a placement scheme." Fig. 5.1
     (p. 35) shows it: five boxes, numbered arrows, no bands. Sect. 4.2.1 and Fig. 4.1 only
     restate the 2010 bands as part of the summary of the original method.
   - Sect. 4.2.2 (p. 23), restating step 3 of the 2010 method: "Some correctness may be sacrificed for
     readability, for instance if one modules needs to interact with other modules in such a way as to
     obscure the main process."
   - Sect. 5.3 (p. 41), in its own case: the resource management module "governs all other modules. This
     would have required arrows from all modules and this was not done to enhance the readability of the
     model."
   - Sect. 7.3 (p. 61): the documentation beside each diagram lets the designer "model flows not present
     in the global architecture because of readability issues".
   - Sect. 4.1 (p. 20): a technical aspect that fits no feature model, "such as assuming a networking
     layer or a printer", becomes an extra module in the technical architecture. Sect. 5.3 (pp. 41–42)
     does that: the networking module is one of three added there as "required for the program to work
     on a technical level".
4. **van der Werf & Kaats 2015**, *Discovery of Functional Architectures From Event Logs*, PNSE'15,
   CEUR Vol-1372 pp. 227–243, <https://ceur-ws.org/Vol-1372/paper13.pdf>. Read in full.
   - Def. 4: FAM = modules, context modules, features, hierarchy, feature map, labelled flows.
   - Def. 5: "Formally, we represent a scenario as a partial order" over the flows. Fig. 2(b) draws the
     scenario as an overlay of numbered flows, and two flows share a number where the order between them
     is open.
   - Sect. 4 (p. 233) brings in the overlay as something available, not as a contribution: "one can use
     scenarios on top of the functional architecture, e.g. by creating an overlay, highlighting the
     information flows that are executed and the order in which they should occur." The contribution
     the paper claims is another (sect. 6, p. 241): "firstly to derive the information flows for a
     Functional Architecture Model, and secondly to derive the internal behavior for each of the
     modules". Its 21 references do not include Koning et al. 2008 (source 19), and it does not refer
     to the 2010 paper's future-work sentence.
   - They note that "the consistency between the different scenarios remains a difficult task".
   - Figures (Figs. 1, 2 and 4, checked 2026-12-09): a module is a box with its features inside, the
     flows run between features and carry one-letter labels, and a context module stands outside the
     system. No bands.
   - Sect. 5 derives flows from a log through a *communication behavioural profile*, then mines feature
     and module nets (inductive miner) and composes them into open Petri nets.
   - Limitations they state: the log must be complete; each feature belongs to one module; communication
     between two features goes one way only.
5. **Kaats 2015**, MSc thesis *Automated Functional Architecture Generation using Process Discovery*,
   <https://studenttheses.uu.nl/handle/20.500.12932/22856>. Read the abstract and skimmed. The extended
   version of item 4, with a "reference net" and a case on real-life data (the acknowledgements name
   Volvo Cars Gent). I did not read the case chapter.
6. **Spijkman, Brinkkemper, Dalpiaz, Hemmer, van de Bospoort 2019**, *Specification of Requirements and
   Software Architecture for the Customisation of Enterprise Software: A Multi-case Study Based on the
   RE4SA Model*, REW 2019, <https://doi.org/10.1109/REW.2019.00015>. Author copy
   <https://webspace.science.uu.nl/~dalpi001/papers/spij-brin-dalp-hemm-bosp-19-modre.pdf>. Read in full.
   - Recovered a FAD and a feature diagram by hand from the GUI, documentation and user guides.
   - Colour coding on the FAD: customised, relied-on external, warning. Fig. 5 shows drill-down from FAD
     to sub-module to feature.
   - Table IV lessons: 8 colour coding, 10 keep the FAD and feature diagram consistent in names and depth,
     11 update the intended architecture to the actual one, 12/13 drill-down and zoom-out need linked views.
   - Figures (Figs. 5 and 7, checked 2026-12-09): the FADs keep the 2010 boxes, labelled flows and scope
     rectangle with its name in the lower right. Most box names are noun phrases, and the flow labels mix
     capitals and lower case. Fig. 7 draws no external products and runs from the incoming invoice at
     the top to payment and reporting at the bottom, so it reads as a process order, not as four
     bands. In Fig. 5, Tools and SCANMAN Setup sit at the bottom, where a supportive row would be, but
     nothing calls them that. That the bands are not applied is my reading of the two figures; the text
     says nothing on placement.
7. **Molenaar, Spijkman, Dalpiaz, Brinkkemper 2020**, *Explicit Alignment of Requirements and
   Architecture in Agile Development*, REFSQ 2020, <https://doi.org/10.1007/978-3-030-44429-7_13>. Author
   copy <https://webspace.science.uu.nl/~dalpi001/papers/mole-spij-dalp-brin-20-refsq.pdf>. Skimmed.
   Introduces RE4SA. Superseded by item 8. No FAD among its four figures (Figs. 3 and 4 seen: user
   stories against feature diagrams; Figs. 1 and 2 by caption: the RE4SA model).
8. **Spijkman, Molenaar, Dalpiaz, Brinkkemper 2021**, *Alignment and granularity of requirements and
   architecture in agile development: A functional perspective*, IST 133:106535,
   <https://doi.org/10.1016/j.infsof.2021.106535>. Author copy
   <https://webspace.science.uu.nl/~dalpi001/papers/spij-mole-dalp-brin-21-ist.pdf>. Read sections 1–3,
   4 (definitions) and 6.1.
   - Architecture Discovery (top-down) vs Architecture Recovery (bottom-up from code and the running
     system, "starting at the lowest level of granularity").
   - Granularity smells use out-degree-based G-scores with thresholds λ = 1.1 and µ = 1.7. Section 6.1.1
     gives rules for what counts as one feature.
   - Assumes each detailed component belongs to at most one high-level component.
   - It credits "scenario overlays" to the 2010 paper (sect. 2.2, "scenario overlays [39]"), which only
     names scenarios as future work. The overlay is in Koning et al. 2008 (source 19).
   - No FAD among its six figures (Fig. 3 seen: one module with its features; the others by caption).
9. **Dingenouts, Klijs, van der Werf 2023**, *Modeling Interaction-Oriented Architectures using
   Choreographies*, PNSE'23, CEUR Vol-3430 pp. 126–142, <https://ceur-ws.org/Vol-3430/paper8.pdf>. Read
   sections 1, 4 and 5.
   - Problem stated: the mapping between FAM features and BPMN activities is manual and error-prone.
   - INORA adds a choreography per interaction, translates it to open nets and checks weak termination
     with LoLA.
   - Limitations stated: an educational tool, no case study, and results cannot yet be shown on the
     diagram.
   - Figures (Figs. 5, 7, 8 and 9, checked 2026-12-09): components are containers with functions inside,
     and each arrow carries a marker for its protocol. No bands; this is not the 2010 notation.
10. **Daun, Weyer, Pohl 2014**, *Validating the Functional Design of Embedded Systems against Stakeholder
    Intentions*, MODELSWARD 2014, <https://doi.org/10.5220/0004713103330339>. Abstract only (full text
    behind a captcha). Embedded "function-centred engineering": generates review models from the
    functional design so requirements engineers can validate it.

### Adjacent notations

11. **IDEF0, FIPS PUB 183 (NIST, 1993)**, <https://nvlpubs.nist.gov/nistpubs/Legacy/FIPS/fipspub183.pdf>.
    Read (OCR text layer), sections 2, 3.2–3.3. Withdrawn as a FIPS in 2008
    ([Federal Register 73(170)](https://www.govinfo.gov/content/pkg/FR-2008-09-02/html/E8-20138.htm),
    checked). It lives on as IEEE 1320.1-1998, listed by IEEE as inactive-reserved (seen in search
    results, page not fetched).
    - 3.2.2.3: input left, control top, output right, mechanism bottom, pointing upward. Mechanism (2.33)
      is "the means used to perform a function".
    - 3.3.1.1: the A-0 context diagram must state purpose and viewpoint.
    - 3.3.2.1: arrows are constraints. "Only at low levels of detail can arrows represent flow or sequence".
    - 2.22: For Exposition Only (FEO) diagrams may highlight facts without following the syntax.
    - 3.3.2.8: ICOM codes (C1, I2, …) tie a child diagram's boundary arrows to the parent box.
    - 3.3.3: 3 to 6 boxes per diagram, numbered upper left to lower right ("staircase"); control
      feedback drawn "up and over".
    - Box names are verbs, unlike the FAD's nouns.
    - On mechanisms (sections 3.2.2, 3.3.2.6, 3.3.2.9, 3.3.2.10 and 3.3.3 re-read 2026-12-09, text and
      figures):
      - A mechanism is an arrow, never a box (2.6, 2.33). One box feeds another's mechanism through its
        output: "Any output arrow may provide some or all of the input, control, or mechanism data or
        objects to any other box" (3.3.2.6).
      - 3.2.2.3 rule 3: "Arrow segments, except for call arrows, shall be labeled with a noun or noun
        phrase", unless one label clearly covers the whole arrow.
      - 3.2.2.1: upward arrows "identify some of the means that support the execution of the function.
        Other means may be inherited from the parent box." 3.3.3 rule 10: "A box shall have zero or more
        non-call mechanism arrows."
      - 3.3.3 rule 14: boundary arrows for the same data or objects "shall be connected through a fork
        to show all the places affected, unless this results in an unreadable diagram".
      - 3.3.2.9: a tunneled arrow is left off the child or the parent diagram. Fig. 16 tunnels a
        mechanism arrow. 3.3.2.10: a call arrow says that another box details the caller. It does not
        stand for a means of carrying data.
12. **Arcadia Q&A, J.-L. Voirin, Thales 2023**,
    <https://mbse-capella.org/resources/arcadia-reference/Arcadia%20Q&A.pdf>. Read sections 4.2 and 4.5–4.9,
    and on 2026-12-09 sections 5.14–5.16.
    - 4.5: a functional chain is one path through the dataflow. It describes expected behaviour, or
      carries end-to-end non-functional properties such as latency.
    - 4.6: use scenarios for chronology. "if you need to show how the FC behaves, by using your mouse or
      hands on a diagram, then consider using scenarios."
    - 4.2: every leaf function and exchange should be "involved … in at least one functional chain or
      scenario".
    - 4.7: dataflows show real exchanges, not pure sequence links. An exchange may be "activating" (an
      event).
    - 4.9: request and reply as two exchanges.
    - 5.14 (p. 48): it is "A common mistake" to model data passing from the sending application
      component to the communication component and from there to the receiver. "A much better way to
      model this case is to connect the application components directly to each other, without going
      through the communication component." That component stays in the model, "not connected to the
      application components".
    - 5.15 (pp. 48–50): "You should not try to link both sub-models explicitly, with exchanges". Instead
      make the communication services functions of the communication infrastructure, and name the
      service as a property on each application-level exchange.
13. **STPA Handbook, Leveson & Thomas 2018**,
    <https://psas.scripts.mit.edu/home/get_file.php?name=STPA_handbook.pdf>. Read chapter 2, the
    control-structure pages.
    - "The vertical axis in a hierarchical control structure is meaningful: it indicates control and
      authority within the system". Downward arrows are control actions and upward arrows are feedback.
    - The control structure is a functional model, not a physical one, and "does not assume obedience".
    - Drawing it exposes conflicting commands from several controllers, and missing feedback.
14. **ISA-95 / IEC 62264**, overview page
    <https://www.isa.org/standards-and-publications/isa-standards/isa-95-standard>. Overview only (the
    standard is paid). Levels: 0 physical process, 1 sensing and manipulating, 2 monitoring and
    supervisory control (PLC/DCS), 3 MES/SCADA, 4 business.
15. **arc42 §6 Runtime view**, <https://docs.arc42.org/section-6/>. Read. Pick scenarios for architectural
    relevance from: use cases, "interactions at critical external interfaces", "launch, start-up, stop",
    and "error and exception scenarios". Keep "a representative selection".
16. **C4 dynamic diagram**, <https://c4model.com/diagrams/dynamic>. Read. Numbered interactions in
    collaboration or sequence style. Use them sparingly.
17. **ArchiMate 3.2**, <https://pubs.opengroup.org/architecture/archimate32-doc/>. The spec redirects to an
    Open Group login. Read in part on 2026-12-09, through Internet Archive copies of 2024 (text only,
    figures not seen): sections 5.2, 5.2.1 and 5.3 (with 5.3.1 to 5.3.3) of
    [chapter 5](https://web.archive.org/web/20240219181252/https://pubs.opengroup.org/architecture/archimate32-doc/ch-Relationships-and-Relationship-Connectors.html),
    sections 10.2.3, 10.2.6 and 10.2.7 of
    [chapter 10](https://web.archive.org/web/20241226114735/https://pubs.opengroup.org/architecture/archimate32-doc/ch-Technology-Layer.html),
    and sections 11.1 and 11.2 of
    [chapter 11](https://web.archive.org/web/20240420223530/https://pubs.opengroup.org/architecture/archimate32-doc/ch-Relationships-Between-Core-Layers.html).
    Chapter 13 (views) not read.
    - 5.3: "Two types of dynamic relationships are distinguished: triggering and flow." 5.3.1: "The
      triggering relationship represents a temporal or causal relationship between elements." 5.3.2:
      "The flow relationship represents transfer from one element to another", and "A flow relationship
      does not imply a causal relationship." 5.3.3: "The semantics of triggering and flow relationships
      differ." The specification does not say that a trigger carries no information; how the two
      arrows are drawn (Figs. 30 and 31) was not seen.
    - 5.2.1: "The serving relationship represents that an element provides its functionality to another
      element." It is a relationship of its own next to flow, and 5.2 says such arrows point "upwards"
      towards the client or user.
    - 10.2.3: "System software can also be used to represent communication middleware." 10.2.6 and
      10.2.7: a path, realized by a communication network, links technology elements. Middleware and
      network are technology-layer elements here. 11.2: technology services reach application behaviour
      through serving relationships.
18. **ISO/IEC/IEEE 42010:2022**, <https://standards.ieee.org/standard/42010-2022.html>. Paid. Secondary
    only ([NORA comparison](https://www.noraonline.nl/wiki/ISO_42010)): views governed by viewpoints that
    name stakeholders and concerns, *correspondences* between architecture description elements, and few
    changes from 2011.
19. **Koning, Bos, Brinkkemper 2008**, *A Lightweight Method for the Modelling of Enterprise
    Architectures*, ICSOC 2008 Workshops, LNCS 5472 pp. 375–387,
    <https://doi.org/10.1007/978-3-642-01247-1_38>. Read sections 2 and 3.1–3.3 and the start of 3.4, with
    Figs. 2, 4, 5 and 6; the rest by keyword search. Added 2026-12-09, so it sits at the end of the
    list, but it belongs to the Utrecht line: it is reference [15] of the 2010 paper, whose section 3.1
    says "we borrow the notation and rules of Enterprise Function Diagrams" from it. The longer report
    version, UU-CS-2006-003, <https://ics-archive.science.uu.nl/research/techreps/repo/CS-2006/2006-003.pdf>,
    was searched by keyword only.
    - Sect. 2.2 (p. 379): an enterprise function is "a collection of coherent processes, continuously
      performed within an enterprise and supporting its mission", and the method portrays "the flow (of
      information or products & services)" between functions. Sect. 3.2 (p. 381): in the function diagram
      "Arrows indicate the flow of information (digital or on paper)".
    - Sect. 3.3 (p. 382), the Scenario Overlay: "A scenario is drawn as an extra diagram level on top of an
      EFD with a proper explanation", and "Dark broad lines are drawn that touch EFD functions in the
      execution of the process that is triggered." Scenarios are optional and only for essential flows.
      Sect. 2.2 (p. 379): "Scenarios indicate a sequence of flows."
    - Fig. 6 shows such an overlay: broad lines with arrowheads laid over the Finance function diagram,
      running through the boxes and branching, without step numbers.
    - In the meta-model (Fig. 2) a scenario step belongs to one flow, and steps are linked by a
      many-to-many "next". Branches can therefore be recorded, but the paper speaks of a sequence and
      not of a partial order. Numbered flows, and equal numbers for an open order, come from van der
      Werf & Kaats 2015 (source 4).
    - Sect. 2.1 (p. 378): computers, networks and applications are not in the function diagram. They go
      in a System Infrastructure Diagram and an Application Overlay.
    - The words tactical, operational and supportive do not occur in the text, so the 2010 paper's
      placement in bands, the supportive band included, is not taken from this paper's text. Where it
      does come from was not traced.

## 3. What a FAD can borrow, ranked

Ranked by value to readers (operators, developers) against effort. Each change cites its source.

1. **Draw scenarios as partial orders, not as numbered lists** (van der Werf & Kaats Def. 5, Fig. 2b;
   Arcadia 4.7 on over-specified sequence). A scenario written as a list of steps fixes a total order.
   Let a step name the steps it comes after. Give flows whose order is open the same number, or draw
   them as branches. For example, in a periodic control cycle the alarm checks, the commands and the
   publication may all follow the computation step without depending on each other. Keep an order only
   if the code needs it.
2. **Separate a functional chain from the scenarios** (Arcadia 4.5/4.6). A path with end-to-end timing is
   a functional chain: for example a fixed tick, a heartbeat that an external watchdog monitors, or a
   snapshot at a maximum interval. Show it as a highlighted chain with those constraints on it. Keep the
   other paths as step-through scenarios, which suit chronology. Add Arcadia 4.2's coverage rule as a
   check: every flow of a level is in at least one scenario.
3. **Draw a supportive function without arrows for what it carries, and say so in a remark** (paper
   sect. 4.2 and Figs. 6–8; Seele 2013 sect. 4.2.2; Arcadia 5.14, 5.15). Corrected 2026-12-09. This item
   used to read "Show the mechanism instead of omitting it". It said to draw short upward unlabelled
   mechanism arrows from a supportive function, such as messaging, to the functions that use it, and to
   drop the note that such flows are left out for readability. It cited IDEF0 3.2.2.3 and 2.33 and the
   paper's supportive band. That was this note's own synthesis; the cited sections do not carry it.
   - The paper. Its notation has one kind of arrow, the information flow (sect. 4.1b). The supportive
     module of its example, Wireless Communications Management, has no arrows in Figs. 6, 7 and 8, and
     Fig. 8 is "the complete FAD". Sect. 4.2 says why: "For reasons of readability we have not added the
     flows of the supportive module, which needs to interact with all the operating modules." In Fig. 8
     the flows of the external products end at the modules that use them. That is weak evidence for
     messaging, because this supportive module serves the links to the PDAs, not those to the external
     products. Warehousing, the example sect. 4.1 gives of a supportive module, has ordinary labelled
     flows in Fig. 1 for what it exchanges itself.
   - Seele 2013. Readability may cost some correctness (4.2.2, step 3), and the text beside the diagram
     describes the flows that were left out (7.3).
   - Arcadia. Routing application data through the communication component is "a common mistake" (5.14).
     Connect the application components directly, keep the communication component in the model without
     connecting it, and name the communication service as a property of each exchange (5.14, 5.15).
   - IDEF0. 3.2.2.3 and 2.33 say where a mechanism arrow attaches and what it means, not that it must be
     drawn: a box has "zero or more" of them (3.3.3 rule 10), and they show only "some of the means"
     (3.2.2.1). A mechanism arrow carries a label (3.2.2.3 rule 3), so "unlabelled" went against the
     source. A shared boundary arrow forks to "all the places affected, unless this results in an
     unreadable diagram" (3.3.3 rule 14). No source read here supports a mechanism line to only some of
     the functions that use it.
   - What follows for a diagram (decided 2026-12-09: mechanism lines are dropped).
     - Draw a supportive function, such as messaging, as a box without arrows for what it carries, with
       a remark that says what it carries and for which functions.
     - Draw each external flow straight between the external product and the function that uses it, not
       through the supportive box.
     - Give the supportive function a labelled flow of its own only for what it exchanges itself, for
       example a connection status that another function acts on.
     - The first two points are the paper's practice plus Arcadia. Applying Arcadia's component-level
       advice to a FAD, and treating messaging like the paper's wireless module, is a judgement.
4. **Mark triggers apart from information flows** (Arcadia 4.7 "activating" exchanges; ArchiMate 5.3.1
   and 5.3.2, flow and triggering as two relationships, read in an archive copy; IDEF0 3.3.2.1). A tick
   from a scheduler carries no data. Draw it as an activating flow in its own line style, or move it
   into the scenario text. A flow that carries configuration stays a flow.
5. **Add a control-structure view next to level 0** (STPA ch. 2; ISA-95 levels as labels). For a
   controller that commands equipment through another control system, top to bottom: the operators and
   their interfaces, the product, the lower control system, the plant. Commands go down, feedback
   (sensor values, actuated values) goes up.
   - It shows what the FAD hides: a lower system that may refuse commands, for example one that follows
     them only in a certain mode ("does not assume obedience").
   - It shows two controllers of the same actuators (for example operators and the product), and what
     arbitrates between them.
   - An external system appears once, below the product, instead of on both sides as in the paper's
     left/right convention.
   - Infrastructure, such as the container platform and the database, stays out of this view.
   - Which ISA-95 level an advisory supervisor sits at is a call for the team. The ISA page does not
     settle it.
6. **State purpose and viewpoint on level 0** (IDEF0 3.3.1.1; 42010 stakeholders and concerns). One line
   each, for example: "Purpose: show operators and developers which functions the product performs and
   what information they exchange. Viewpoint: the developer who changes a function." Cheap, and it
   decides what belongs on level 1.
7. **Tie the levels together explicitly** (paper sect. 3.2 consistency rule; IDEF0 ICOM codes 3.3.2.8;
   Spijkman 2019 lessons 12/13).
   - Label a child level's boundary flows with codes matching the parent, for example C1 parameters,
     I1 sensor values, O1 control values.
   - Make the decomposed box on the parent level a link down to the child level.
   - Add a script check that the boundary flows match.
8. **Validate the FAD against code and traffic** (van der Werf & Kaats sect. 5; RE4SA Architecture
   Recovery; Spijkman 2019 lessons 10/11).
   - (a) Static: code paths listed per module are RE4SA allocation links. Check that each listed file
     exists, and that every file in the package is claimed by exactly one module (RE4SA assumption i).
   - (b) Dynamic: record the messages between processes while each scenario runs, for example in a
     simulation. Map topics to modules (an interface description such as AsyncAPI lists the topics) and
     compute the communication-successor relation. Compare it with the drawn external flows.
   - In-process flows between modules leave no message trace. They need log events at module boundaries.
   - The method needs a complete log, so run every scenario. It recovers order, not meaning.
9. **Add one error or exception scenario** (arc42 §6). Next to start-up, pick one failure that the
   module texts already describe, for example:
   - the database unreachable at boot, so the service refuses to start unless told otherwise; or
   - an input source whose values never arrive, so no commands and no heartbeat go out.
10. **Colour-code status, not only run mode** (Spijkman 2019 lessons 8/14). Mark simulation-only and
    build-time elements. Also mark planned functionality, so the diagram can show what the next release
    adds.
11. **Check granularity before adding detail** (Spijkman 2021 granularity smells; IDEF0 3–6 boxes;
    paper sect. 3.2 on features).
    - If readers find a level dense, list verb-named features per module, compute out-degrees, and
      group modules or split the view.
    - Low priority while the diagram is no denser than the paper's own examples.
12. **Formal interaction checking only if a protocol needs it** (INORA 2023). An example is a write →
    apply → confirm exchange when an operator takes over by hand. INORA is an educational tool with no
    case study yet. Note the idea, don't adopt it.

Already supported by the sources:
- numbered overlays (van der Werf & Kaats Fig. 2b; C4 dynamic);
- code paths per module (RE4SA allocation);
- dotted and dashed variants for simulation and build-time elements (Spijkman 2019 colour coding);
- noun module names (the FAD, not IDEF0's verbs).

## 4. What I could not verify

- **Paywalled or login-only, so I used abstracts or secondary summaries:** FAF 2011 (IEEE);
  Seele/Syed/Brinkkemper WICSA 2014; Daun et al. 2014 (captcha); ISA-95/IEC 62264; ISO/IEC/IEEE
  42010:2022; IEEE 1320.1. I quote none of these. ArchiMate 3.2 (Open Group login) is quoted only from
  the Internet Archive copies named under source 17.
- **For recommendation 3 (2026-12-09):** the copy of the 2010 paper read for its figures was not
  compared with the Springer version. Brinkkemper's course slides were not reachable, and reference [5]
  of the 2010 paper (the source of its Fig. 1) was not looked up. ArchiMate chapter 13 on views was not
  read.
- **Figures (2026-12-09):** seen are the figures named under sources 3, 4, 6, 7, 8, 9 and 19. Not seen:
  the other figures of the Seele thesis, Figs. 1 to 3 of Spijkman et al. 2019, the Kaats thesis, and
  the notation figures of ArchiMate. Whether Spijkman et al. 2019 meant its layout to follow the bands
  cannot be told from the paper.
- **Recommendation 4, "carries no data":** neither source says that a trigger carries no information.
  Arcadia 4.7 lets an exchange be "activating" through an exchange item that is an event, and rejects a
  pure sequence link "without any data exchange". ArchiMate 5.3 has triggering as a relationship next to
  flow. That a tick carries no data is this note's reading, not a quotation.
- **Scenario overlay between 2008 and 2015:** Lucassen et al. 2014 (below), which van der Werf & Kaats
  cite for the use of the FAM in practice, was not read. It may be where the overlay was first drawn on
  a FAM. Why the 2010 paper left the 2008 overlay out is not stated anywhere I read.
- **Not read at all:** Lucassen, van der Werf, Brinkkemper, *Alignment of software product management and
  software architecture with discussion models*, IWSPM 2014,
  <https://doi.org/10.1109/IWSPM.2014.6891064>. van der Werf & Kaats cite it as evidence that the FAM is
  used in practice.
- **Completeness of the "nothing newer" claim:** I checked the Semantic Scholar citations of the 2010 DOI
  (about 30 works; Crossref counts 14), web searches, and the Utrecht thesis repository by keyword. I
  did not query Google Scholar. I did not search the Utrecht theses after 2015 systematically: WebFetch
  was blocked there, and curl returned only metadata.
- **LLM-based architecture recovery** (for example ArchAgent, arXiv 2601.13007): seen in search results
  only. These papers recover structural/technical modules, not FADs, so they are left out.
- **The Kaats thesis case study:** I only know the real-life data and Volvo Cars Gent from the abstract and
  acknowledgements.
- **Page numbers:** proceedings pages come from Crossref or the PDFs' own footers. Everywhere else I cite
  section numbers. No page numbers are inferred.
