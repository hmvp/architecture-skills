# Notation rules and their sources

The rules the diagrams follow, each with the source that justifies it. The
base method is Brinkkemper & Pachidi 2010; the rest fills what that paper
leaves open. "Summary" marks a source read only as an abstract or summary.

## Boxes

- A box is a **function**: something the product does, seen from its use. The
  paper calls boxes modules; say function wherever the domain already uses
  "module" for something else. [BP10 §3.1; Evans]
- Name it with a capitalised noun phrase the domain knows ("Planning", not
  "Plan"), taken from the service glossary. One word, one meaning: where the
  method's word and the glossary's clash, the glossary wins. [BP10 §4.1a;
  Evans; arc42 §12]
- A function is **one box**, however many places in the code do its work.
  Functions that use it get a flow to it and the result back. Where the code
  does the work is recorded beside the diagram, not drawn into it. [BP10 §2:
  each module incorporates a well-defined functionality; Spijkman 2019,
  lessons 10 and 11]
- Never write a bare word that has several meanings in the domain (four kinds
  of "mode" in one plant's control): qualify it every time. [arc42 §12]
- The rectangle around the functions is the scope, its name in the lower-right
  corner. External products stay outside it. [BP10 §4.1c]

## Position

- **Vertical is control**: strategic on top (sets up, decides across the
  whole), tactical below (steers one operational function), operational below
  that (does the work), supportive at the bottom (what the others run on).
  [BP10 §4.1; STPA ch. 2: the vertical axis is authority]
- **Horizontal is execution**: input functions left, processing in the middle,
  output right; external products that give input left, those that take
  output right. [BP10 §4.1]
- Every operational function gets the function that steers it above it, and a
  planning function above that where one exists. [BP10 §4.2]
- Colour repeats the vertical position, one hue per level; it is never the
  only cue. Whatever else a style distinguishes also gets a text tag. [Moody
  §10.3.1, §7.3.3]

## Flows

- An arrow is **information**, named in lower case with the domain's noun.
  Keep a capital only for a proper name, an acronym, or where the glossary's
  capital tells a term from the ordinary word. Most flows come as a request
  with its feedback. [BP10 §4.1b, §4.2]
- A **trigger** is an event that starts something (a tick, a probe, a task
  that stopped): dotted, kind `trig`. It is drawn where one function sets
  another going, not to say that one thing happens before another; order
  belongs in a scenario. [Arcadia §4.7: an activating exchange carries an
  event, a pure sequence link stays out of the data flow; ArchiMate §5.3.1]
- A **supportive** function has no arrows for what it carries or serves. The
  information is drawn between the external product and the function that
  uses it, never through the carrier, and the supportive function's details
  name the functions that run on it. It has a flow only for information it
  exchanges itself (a health check that asks the broker for a ping). The
  paper draws its supportive communications module this way and says its
  flows are left out for readability; a line to some of its users would say
  the others do not use it. [BP10 §4.2, Figs. 6 to 8; Arcadia §5.14]
- A **planned** flow or function is grey and dashed (`plan`), and exists only when the
  code or the docs name the plan. [Spijkman 2019, lessons 8 and 14]
- A decomposed function's boundary flows carry codes on both levels: C for
  what steers it (from above), I for input, O for output. [IDEF0 §3.3.2.8;
  BP10 §3.2 on consistency between levels]

## Figures

- **Level 0** is the overview: the product and its external products, at most
  nine boxes, with a purpose and a viewpoint line. [Moody §9.3.4; IDEF0
  §3.3.1.1]
- **Level 1** is the product scope. Readers do best between 44 and 65
  elements, counting every box, line and label; layout flaws (crossings,
  overlaps) hurt more than size. What only runs in simulation or at build time
  is hidden by default. [Störrle 2016]
- **Level 2** decomposes one function, two to three levels at most. [BP10 §3.2]
- A **control structure** beside level 0, when the product commands something
  that need not obey: controllers above what they control, commands down,
  feedback up. It shows two controllers on one actuator and a command without
  feedback, which a FAD hides. [STPA ch. 2]

## Scenarios

- A scenario is an overlay of numbered flows: a **partial order**. Flows whose
  order is open share a number. [vdWerf & Kaats 2015, Def. 5 and Fig. 2b]
- One scenario is the **functional chain**: the path the product exists for,
  shown whole, annotated with its timing. The others are step-through
  chronologies. [Arcadia §4.5, §4.6]
- Every information flow appears in at least one scenario; a flow in none is
  either dead or a missing scenario. [Arcadia §4.2]
- Choose scenarios for architectural relevance: main use, critical external
  interfaces, start-up, and at least one error or exception. [arc42 §6]

## Words beside the picture

- Text and picture together carry a design faster than either alone: every
  function has a details text, every term a definition next to the diagram.
  [Moody §11; Heijstek 2011, summary]
- Keep the drawn architecture in step with the code; record where they differ
  instead of bending either. [Spijkman 2019, lessons 10 and 11]

## Sources

- **BP10**: Brinkkemper, Pachidi, *Functional Architecture Modeling for the
  Software Product Industry*, ECSA 2010, LNCS 6285.
  <https://doi.org/10.1007/978-3-642-15114-9_16>
- **vdWerf & Kaats 2015**: *Discovery of Functional Architectures From Event
  Logs*, PNSE'15. <https://ceur-ws.org/Vol-1372/paper13.pdf>
- **Spijkman 2019**: Spijkman et al., RE4SA multi-case study, REW 2019.
  <https://webspace.science.uu.nl/~dalpi001/papers/spij-brin-dalp-hemm-bosp-19-modre.pdf>
- **IDEF0**: FIPS PUB 183, NIST 1993.
  <https://nvlpubs.nist.gov/nistpubs/Legacy/FIPS/fipspub183.pdf>
- **Arcadia**: Voirin, *Arcadia Q&A*, Thales 2023.
  <https://mbse-capella.org/resources/arcadia-reference/Arcadia%20Q&A.pdf>
- **ArchiMate**: *ArchiMate 3.2 Specification*, The Open Group 2022, ch. 5
  (read through an archive copy).
  <https://web.archive.org/web/20240219181252/https://pubs.opengroup.org/architecture/archimate32-doc/ch-Relationships-and-Relationship-Connectors.html>
- **STPA**: Leveson, Thomas, *STPA Handbook*, 2018.
  <https://psas.scripts.mit.edu/home/get_file.php?name=STPA_handbook.pdf>
- **Moody**: Moody, Heymans, Matulevičius, *Visual syntax does matter*,
  Requirements Engineering 15, 2010 (the open restatement of *The Physics of
  Notations*). <https://doi.org/10.1007/s00766-010-0100-1>
- **Störrle 2016**: *Diagram Size vs. Layout Flaws*, ESEM 2016.
  <https://doi.org/10.1145/2961111.2962609>
- **Heijstek 2011**: Heijstek, Kühne, Chaudron, ESEM 2011 (summary).
  <https://doi.org/10.1109/ESEM.2011.25>
- **Evans**: *Domain-Driven Design Reference*, 2015.
  <https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf>
- **arc42**: §6 Runtime view, §12 Glossary. <https://docs.arc42.org/section-6/>,
  <https://docs.arc42.org/section-12/>
