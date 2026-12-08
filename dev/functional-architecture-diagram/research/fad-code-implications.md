# What a FAD-to-code mismatch implies, and when to refactor

Research notes, round 3, 2026-12-07. This round builds on `fad-related-work.md` (round 1) and
`fad-open-ends.md` (round 2), and on the rules in the skill's `references/notation.md`. It covers only what those leave
open: how the code view beside a FAD (`own`, `spread`, `shared`, `partial`, a dependency without a flow,
a flow without an interface) turns into refactoring candidates, and when to leave the code alone.

Source tags such as [Eaddy08] are listed in section 4. "FT" means I read the full text, "§" means I read
the sections named, "abstract" or "summary" means I saw no more than that, and "via fetch" means a fetch
tool returned exact short quotes plus a summary, not the raw page.

## 1. Summary

1. **`spread`** is *scattering*. It correlates with defects, moderately to strongly (Spearman 0.29–0.77, three Java projects), but size explains most of it in two of the three. It is correlation only and I found no independent replication [Eaddy08]. Scattering can also be a deliberate trade-off [Passos21].
2. **`shared`** is *tangling*, Fowler's Divergent Change and weaker-than-functional cohesion [Tarr99; Fowler18; SMC74]. This is design reasoning, not measured harm. Parnas and Ousterhout give legitimate reasons for one unit to serve several functions [Parnas72; Ousterhout].
3. **`partial`** is not a structural defect. It is a roadmap or backlog item [BP10 §3.1; Spijkman21 §3.1].
4. **A dependency without a flow** is a reflexion-model *divergence*. Investigate it: it can mean the diagram is wrong, the map is wrong, or the code is wrong [Murphy95 §2, §6; Passos10]. Finding one does not, on its own, get it removed [Rosik11, abstract].
5. **A flow without an interface** is an *absence*, or an implicit coupling. BP10 asks for an interface per flow [BP10 §3.1], but gives no evidence for it. Implicit coupling through shared data or co-change is the costly kind [SMC74; Xiao16].
6. The FAM line itself says functions are "implemented ... by modules" and that a FAD can "determine the modules". No Utrecht paper I found says what a mismatch with code means or what to do about it [BP10; Spijkman21].
7. The strongest test for framework-forced co-location is Meszaros' Humble Object: non-trivial logic plus a framework dependency means extract the logic and keep a thin delegating shell [Meszaros].
8. The strongest tests for *not* splitting: the parts hide one shared decision, or each can only be understood by reading the other ("conjoined"), or the split leaves a shallow unit [Parnas72; Ousterhout].
9. Rank candidates by shown cost (bug-fix churn, co-change, size, test difficulty), not by how many mismatches there are, and weigh the risk of regressions [Xiao16; Kim14].

## 2. Rules for a reader

A procedure for turning the code view of a FAD into refactoring candidates. Apply the rules in order.

1. **Check the three inputs before blaming the code.** Each mismatch can be fixed in the diagram, in
   the function-to-code map, or in the code. Decide which one before proposing anything. The engineer
   makes that call, not a tool. If the code is right and the diagram is not, update the diagram.
   [Murphy95 §6; MNS97 §3; Spijkman19 lesson 11]
2. **`partial` goes to the roadmap, not to refactoring.** List what is missing as planned work, or drop
   the requirement if it is no longer wanted. [BP10 §3.1; Spijkman21 §3.1]
3. **`spread`: first ask whether the parts encode the same decision.** If two units implement one rule
   (one validation, one format) with different policies, that is the strongest candidate: one rule, one
   place. If the parts are different steps that only touch the same data, keep them apart and record the
   mapping. [Parnas72 "Conclusion"; Ousterhout ch. 9 intro; Molenaar20 §5.2]
4. **Confirm the cost of `spread` with history.** If changes to the function touch several units in
   the same commits, the scattering has a real cost: apply Fowler's Shotgun Surgery refactorings (Move
   Function, Move Field, Combine Functions into Class). Without co-change, a `spread` is low priority.
   [Fowler18 ch. 3; Xiao16 §2; Eaddy08 §6]
5. **`shared`: write one sentence per function the unit serves.** If the unit needs a compound sentence
   and its parts change for different reasons, it is Divergent Change. Apply Extract Function, then Move
   Function or Extract Class (Split Phase if the parts run in sequence). [SMC74 "Cohesiveness";
   Fowler18 ch. 3; Martin14]
6. **Leave two functions in one unit when any of these holds:** they share a hidden design decision or
   piece of information; you must read one to understand the other; the split would leave a unit whose
   interface is about as complex as its body; or the unit follows another decomposition on purpose (by
   data, by technology) and that decomposition serves a real need. [Parnas72; Ousterhout ch. 9 and
   README; Tarr99 §2; SMC74 on coincidental binding]
7. **Framework-forced co-location constrains wiring, not logic.** If the framework makes you create
   things together (a schema field and its resolver, a widget and its handler), keep only the
   framework-facing shell there. That shell fetches context and delegates. Move non-trivial logic to the
   function's own unit, where it can be tested without the framework. A sibling function that already
   does this is the template. [Meszaros "When To Use It"; Cockburn05; Bernhardt]
8. **Dependency without a flow: classify it.** (a) Real information passes between the functions:
   add the flow to the diagram. (b) A helper sits in one function's unit but is used by both: move it to
   a neutral unit, a component of its own (keep one copy if it encodes a rule both must agree on). (c)
   It breaks a separation the team wants: change the code. [Murphy95 §2; Eisenbarth01 §5; Parnas72;
   Fowler18 Move Function]
9. **Flow without an interface: find the channel.** Look for shared state, a database table, a global,
   a naming convention or files that change together. If the flow crosses the units of two functions,
   make the channel explicit and named. If no information actually passes, the flow is wrong: remove it
   from the diagram. [BP10 §3.1; SMC74 "common environment"; Xiao16 §2; Passos10]
10. **Rank by cost and risk, and start cheap.** Order candidates by bug-fix churn, co-change, size and
    how hard the logic is to test, not by the number of mismatches. Refactoring carries regression risk,
    so where the cost is not shown, record the mapping (the cheap option) instead of restructuring.
    [Xiao16; Eaddy08 §6.3; Kim14 §2.3; Robillard07 §1]

**Worked example.** A `shared` unit builds an API schema with a framework that creates each field
together with its resolver. The same unit also holds a large block of resolution logic in closures. The test is rule 7: the logic is non-trivial and hard to
reach without building the schema, so Humble Object applies. Rule 6 does not block the move. The
resolver needs only arguments and context, so nothing hidden is shared beyond what the closure passes
in, and a sibling function already shows the split works. Kiczales' distinction supports this too:
units of the functional decomposition can normally be encapsulated cleanly in a mainstream language
[Kiczales97 §3]. So "the framework builds each field with its resolver" explains where the shell lives,
not where the logic must live.

## 3. Per question

### Q1. The FAM line: how should the functional architecture relate to code modules?

**Brinkkemper & Pachidi 2010 [BP10]** (FT). The paper is prescriptive and assumes a
correspondence:
- §3.1: "Functions are implemented in a software product by modules."
- §3.1: the boxes "correspond to the software product parts that implement the respective functions."
- §3.1: "An interface needs to be implemented in a module, for each information flow with other modules or external products."
- §5: "FADs can be used to determine the modules of the software product."
- §5: "the interfaces are placed only when request-feedback flows between modules and/or external products are needed."
- §2 (Modularity): "each module incorporates a well-defined functionality and can be developed independent of other modules".
- §2, Table 1 (from Bass et al.): "Featuring of unambiguous modules following the principles of hiding information and separating concerns, with well-defined interfaces".

But §1 places the FA *above* a separate logical architecture, after Broy et al.: "The logical architecture
describes the system's internal structure, represented as a network of logical components that implement
the system's functionality." So the paper both says modules implement functions and puts a logical layer
in between. It gives no rule for when the two differ. Its evidence is use in about 40 student products
(§1), with no code-level evaluation. §2 even concedes, citing Bass et al., "that there is no scientific
evidence to decide whether an architecture design is good or bad". **Implication:** under BP10, `own` is
the intended state and a flow without an interface is a gap. That is a design stance, not a finding.

**Spijkman, Molenaar, Dalpiaz, Brinkkemper 2021 [Spijkman21]** (§2.3, 3, 3.1, 5 read). RE4SA aligns
requirements with the FA, not the FA with code, but its allocation categories are the nearest analogue of
the code-view statuses:
- §5, Def. 5 partitions requirements into not-, under-, exact- and multi-allocated.
- §5: "The ideal case is one in which the exact allocation degree and the need allocation degree are close to 1, and the multi/under allocation degrees are close to zero."
- An exception is variability: "An exception to this case is when the system includes variability".
- §3.1 (Architecture Recovery from "source code and a run-time version of the system"): "Detailed components that cannot be linked to a requirement may indicate missing requirements or unnecessary components."
- Requirements that cannot be allocated are assessed. Either the requirement "can be removed" or the implementation "can be added to the backlog". This is my basis for treating `partial` as backlog.

**Molenaar et al. 2020 [Molenaar20]** (§5–6 read). This is the only Utrecht text I found that links the
FA metrics to code quality, and only anecdotally:
- §5.1: "The larger-than-average module, for instance, may include too much functionality."
- §5.1: the lead developer had been "simplifying" that module "since it was difficult to maintain".
- §5.2, the lead developer: "the multi-allocation metric may help identify duplicate features; the user stories often have overlap, causing the team to implement the same feature twice."

That is one case and one interview, so weak evidence. It does fit `spread`-with-two-policies.

**Spijkman et al. 2019 [Spijkman19]**, lesson 11 (Table IV): "The feature diagram should be updated after
development to properly reflect the actual architecture". This is already in the skill's
`references/notation.md`. It is the only
FAM-line rule on which side to change, and it says change the model.

**Not found.** I found no Utrecht paper that maps FAD functions to code modules or says what a
mismatch means. That covers Seele, van der Werf & Kaats, INORA and FAF (see `fad-related-work.md`). I
did not find Pachidi's thesis. A web search turned up no thesis by her, and the Utrecht thesis repository
was not searchable from here. van der Werf & Kaats assume "each feature belongs to one module"
(`fad-related-work.md`).
RE4SA assumes each detailed component belongs to at most one high-level component. **Neither can
express `shared`.** The reflexion-model map can, because it sends a source entity to a *set* of
high-level entities [Murphy95 §3].

### Q2. Reflexion models and conformance: what to do with divergences and absences

**Murphy, Notkin & Sullivan, FSE 1995 [Murphy95]** (FT, §1–3, 6, 7). Definitions in §2: convergences
are "where the source model agrees with the high-level model"; divergences "where the source model
includes arcs not predicted by the high-level model"; absences "where the source model does not include
arcs predicted by the high-level model". How they are acted on:
- The premise (abstract): high-level models "are almost always inaccurate with respect to the system's source code."
- A divergence is information first (§2): "from studying specific divergences, the developer concluded that the implementation of FileSystem included optimizations that rely on information from Pager. This information is useful for planning modifications to either module."
- §6: the engineer "may either decide to refine one or more of the inputs, computing a subsequent reflexion model, or else may decide that sufficient information has been obtained to proceed with the overall task." The inputs are the high-level model, the map and the source model.
- §7: "Our approach is not intended to specify or enforce a desired structure of the system, but rather to compare two models of the structure".
- §3: the map pushes each source entity to "a set of associated high-level model entities". One code unit may belong to several boxes.

**Murphy, Notkin & Sullivan, TR-97-15 [MNS97]** (abstract, §2–3):
- Abstract: the technique "was developed to help engineers exploit—rather than remove—this drift".
- §3, on absences: "Parts of the source may be excluded from a computation because they are immaterial or because a mapping entry was omitted; the engineer, not the tool, is best suited to make this distinction."
- §3, a ranking hint: engineers may care more about divergences "arising from data interactions than from call interactions because the data interactions may be more difficult to reengineer."

The TSE 2001 journal version [MNS01] is paywalled and I did not read it.

**Passos, Terra, Valente, Diniz, Mendonça 2010 [Passos10]** (FT). The paper uses the model
*prescriptively* (conformance), unlike Murphy's comprehension use:
- "Reflexion Models": "This divergence is a strong indication that the system's modified version is violating AC3."
- On an absence: it "isn't an architectural violation, per se", because the model relation "only represents the fact that domain is allowed to depend on util, not that it's required to do so."
- "Evaluation and Lessons Learned": "we recommend that the package hierarchy resembles components from the system's conceptual architecture."
- Introduction: deviations "usually accumulate with time, leading to the phenomenon known as architectural erosion."

**Rosik, Le Gear, Buckley, Babar, Connolly 2011 [Rosik11]** (abstract only, via the UL portal). This is
a longitudinal in-vivo case of a commercial system. "detection of inconsistencies was insufficient to
prompt their removal". The approach "also served to hide several inconsistencies and did not act as a
trigger for their removal." **Implication:** a list of mismatches does not get acted on by itself. Each
needs an owner and a reason.

**Cost of a divergence or absence: what I could and could not establish.**
- de Silva & Balasubramaniam 2012 [deSilva12] (abstract only) say erosion-violating changes hurt performance and shorten system life, and that "no single strategy" solves erosion.
- Li, Liang, Soliman, Avgeriou 2022 [Li22] (abstract only) report erosion causes "problems in software quality and during software evolution".
- Ali et al. 2018 [Ali18], interviews with 19 engineers (search summary only; the full text did not load), report that practitioners find the effects of inconsistency hard to quantify and are reluctant to fix it.
- Knodel & Popescu 2007 [KP07] compare reflexion models, relation-conformance rules and component-access rules on 13 dimensions (search snippet only).
- Koschke & Simon's hierarchical reflexion models [KS03] were not read.

**None of what I read quantifies the cost of a single divergence.** The quantified evidence is
indirect: Xiao16 (Q7) on file groups.

**Code or model?** The sources split by purpose. For *comprehension*, change whichever input is wrong
and use the drift [Murphy95; MNS97]. For *conformance*, a divergence against an agreed rule means
change the code [Passos10]. The FAM line says update the model to the actual architecture
[Spijkman19]. A FAD used as a description follows Murphy: decide per mismatch.

### Q3. Scattering and tangling: evidence of harm

**Terms.**
- Kiczales et al. 1997 [Kiczales97] (FT §1–3): design decisions get "scattered throughout the code, resulting in 'tangled' code that is excessively difficult to develop and maintain" (abstract).
- Kiczales97 §3, the key distinction for us: "Components tend to be units of the system's functional decomposition, such as image filters, bank accounts and GUI widgets." Aspects "tend not to be units of the system's functional decomposition, but rather to be properties that affect the performance or semantics of the components in systemic ways."
- **Implication:** a FAD function is a candidate "component", so a mainstream language can normally give it its own unit. A `spread` function is usually a structuring choice, not a language limit, unless the function is really an aspect (logging, transactions).
- Tarr et al. 1999 [Tarr99] (§1–2) define both terms by requirement, matching the code-view statuses: "scattering—a single requirement affects multiple design and code modules—and tangling—material pertaining to multiple requirements is interleaved within a single module."
- Tarr99's caveat, the "tyranny of the dominant decomposition": "This dominant decomposition satisfies some important needs, but usually at the expense of others." **A code base decomposed by data or technology will show `spread` and `shared` against a function view by construction.**

**Evidence of harm: Eaddy et al. 2008 [Eaddy08]** (FT §1, 3.1, 6, 7, 8).
- Definitions (§3.1): "A concern is scattered if it is related to multiple target elements and tangled if both it and at least one other concern are related to the same target element".
- They study scattering only: "a crosscutting concern is a concern that is scattered".
- Concerns were requirements, mapped to code by hand.
- Abstract: "All three studies revealed a moderate to strong statistically significant correlation between the degree of scattering and the number of defects."

| Project | Concerns (N) | Spearman ρ | Notes |
|---|---|---|---|
| Mylyn-Bugzilla | 28 | 0.39–0.61 | |
| Rhino | 357 | 0.65–0.74 | §6.2 gives method-level scattering 0.77 |
| iBATIS | 132 | 0.29–0.58 | |

Limits, in the authors' words:
- Size confounds. For Mylyn-Bugzilla, "we can explain 73.0 percent of the variance in bug count using size alone", and adding scattering "improves R2 only slightly" (§6.3.1). For Rhino, scattering explains 92.8%.
- Causality is open (§6.4): "Independent verification in the form of empirical studies and controlled experiments is needed before we can be confident that a causal relationship exists."
- Scope (§8): Java, 13–44 KSLOC, and possibly only "requirement concerns".
- §3.1: scattering is "the rule rather than the exception".
- Their advice (§1): "modularize crosscutting concerns—or at least ensure they are well tested."

**Replications and counter-findings.** I found no independent replication I could read. Walker, Rawal &
Sillito, *Do crosscutting concerns cause modularity problems?*, FSE 2012 [Walker12], is the obvious
candidate, but I could not open it and do not know its result. The counterweight I did read:
- **Passos et al. 2021 [Passos21]** (abstract, §1), Linux, eight years, a survey of 74 developers and nine interviews: "Scattering is not necessarily bad if used with care, as witnessed by systems with highly scattered features that evolved successfully."
- Passos21 again: "Scattering often addresses a performance-maintenance tradeoff (alleviating complicated APIs), hardware design limitations, and avoids code duplication."
- Passos21 §1: "feature scattering requires little upfront investment ... although maintenance costs may rise as the system evolves."
- Passos21: "most features were introduced without scattering". Developers do not enforce limits but "improve the system design and refactor code".

**Robillard & Murphy 2007 [Robillard07]** (abstract, §1). Not every concern can be separated:
- "in practice, it is not possible to separate all concerns in a system". The reasons include language limits, unforeseen concerns and decay.
- Their remedy is to *document* scattered concerns as concern graphs, not to refactor them. Five studies show these are "cost-effective to create and use, and robust enough to be used with different versions".
- **This is the cheap alternative to refactoring a `spread` function.** A code-path list per function plays that role.

**Strength.** For `spread`: a replicated-in-three-projects correlation from one research group, partly
confounded by size, and plausible mechanisms ("multiple—possibly unrelated—locations in the code have to
be found and updated simultaneously", Eaddy08 §1). For `shared` (tangling): definitions and design
argument only. I found no study that measures tangling's effect separately.

### Q4. Design criteria that map to the statuses

**Parnas 1972 [Parnas72]** (FT). Sections are unnamed by number, so I cite them by heading.
- "What Is Modularization?": "'module' is considered to be a responsibility assignment rather than a subprogram."
- "The Criteria": "Every module in the second decomposition is characterized by its knowledge of a design decision which it hides from all others."
- "The Criteria", against the alternative: "the criterion used was to make each major step in the processing a module".
- "Conclusion": "it is almost always incorrect to begin the decomposition of a system into modules on the basis of a flowchart."
- "Conclusion", the method: start from "a list of difficult design decisions or design decisions which are likely to change."
- "Conclusion", the consequence: "modules will not correspond to steps in the processing."
- One specific rule: "A data structure, its internal linkings, accessing procedures and modifying procedures are part of a single module."

**This is a real tension with BP10.** A FAD's functions joined by information flows look a lot like
Parnas' processing steps. So `own` per FAD function is not automatically good design. A unit that hides
one decision (a message format, a store layout) and serves several functions is `shared` by our label,
yet right by Parnas. Use Parnas as the tie-breaker. `spread` is a problem when one *decision* is spread.
`shared` is a problem when one unit holds *several* decisions that change apart.

**Stevens, Myers & Constantine 1974 [SMC74]** (FT, 1999 reprint pp. 231–256).
- Coupling: "Coupling is the measure of the strength of association established by a connection from one module to another."
- "Coupling is lower with data connections than with control connections".
- Implicit interfaces: "When two or more modules interface with the same area of storage, data region, or device, they share a common environment."
- Cohesion scale ("Cohesiveness", p. 239): coincidental, logical, temporal, communicational, sequential, functional. "Functional binding is much stronger than all the rest".
- "In a functionally bound module, all of the elements are related to the performance of a single function."
- Sequential binding "can result from flowcharting the problem", and "a sequentially bound module can contain several functions or just part of a function." This links to Parnas' point.
- The sentence test (p. 240): "If the sentence has to be a compound sentence, contain a comma, or contain more than one verb, the module is probably performing more than one function".
- A warning against blind splitting: coincidental binding "might result from ... (1) An existing program is 'modularized' by splitting it apart into modules."
- Caveat: SMC's "function" is a mathematical-style transformation, finer than a FAD function.

**Fowler & Beck 2018, *Refactoring* 2nd ed., ch. 3 [Fowler18]** (via fetch, InformIT excerpt).
- **Divergent Change ≈ `shared`:** "Divergent change occurs when one module is often changed in different ways for different reasons." Named refactorings: Split Phase (when the two concerns form a sequence), Move Function (when calls go back and forth), Extract Function (when one function mixes both), Extract Class.
- The fetch summary also said the boundaries between contexts often become clear only after several additions. That is paraphrase, not a quote.
- **Shotgun Surgery ≈ `spread`:** "Shotgun surgery is similar to divergent change but is the opposite."
- "When the changes are all over the place, they are hard to find, and it's easy to miss an important change."
- Named refactorings: Move Function and Move Field "to put all the changes into a single module", Combine Functions into Class, Combine Functions into Transform, Split Phase, and a temporary Inline Function or Inline Class followed by re-extraction.
- Both smells are **defined by how changes happen**, not by structure. So history (rule 4) is the right test.
- The opposite smells, from the same chapter: Lazy Element ("sometimes the structure isn't needed"; Inline Function or Inline Class) and Middle Man ("half the methods are delegating to this other class"; Remove Middle Man).

**Martin 2014 [Martin14]** (FT).
- "each software module should have one and only one reason to change".
- On reasons: "This principle is about people." A module should respond to "the needs of just that one business function".
- Restated: "Gather together the things that change for the same reasons. Separate those things that change for different reasons."
- Martin ties it to Parnas, and to Constantine's coupling and cohesion. His "business function" is close to a FAD function, which makes SRP the most direct support for `own`. It is a practitioner essay, not evidence.

### Q5. When not to split

**Ousterhout.** I could not read the book itself, so I used two sources:
- Ousterhout's own words in the public debate with Martin [OustMartin] (FT, README).
- The English chapter-9 introduction and conclusion of the 1st edition, via an unofficial mirror [Ousterhout] (via fetch).

From the debate README:
- Deep: "The best methods are those that provide a lot of functionality but have a very simple interface ... I call these methods 'deep'."
- Over-decomposition: "decomposition can be taken too far."
- Shallow: "The amount of functionality hidden behind each interface drops, while the interfaces often become more complex. I call these interfaces 'shallow'".
- Conjoined: "Two methods are entangled (or 'conjoined' in APOSD terminology) if, in order to understand how one of them works internally, you also need to read the code of the other."
- The remedy: "Entangled methods can usually be improved by combining them so that all the code is in one place."

From the APOSD ch. 9 introduction ("Better Together Or Better Apart?"), four signs that two pieces belong together:
- "They share information"
- "They are used together"
- "They overlap conceptually"
- "It is hard to understand one of the pieces of code without looking at the other."

The costs of splitting, from the same introduction:
- "Subdivision usually results in more interfaces, and every new interface adds complexity."
- More code to manage the parts.
- Separation: the parts end up "farther apart".
- Possible duplication.

Conclusion: "The decision to split or join modules should be based on complexity." The section headings
include 9.1 "Bring together if information is shared", 9.2 "... if it will simplify the interface" and
9.3 "... to eliminate duplication". The bodies of those sections did not load. I did not verify
"classitis", "information leakage" or "pass-through methods"; I know them only from memory.

**Parnas's own caveats** [Parnas72, "Efficiency and Implementation"]:
- "If we are not careful the second decomposition will prove to be much less efficient than the first."
- He asks for tools so modules can be "assembled" from code in various places. Code layout and module boundaries need not match.
- He also separates "hierarchical structure and 'clean' decomposition" as "two desirable but independent properties".

**Empirical work on over-modularisation.**
- El Emam et al. 2002 [ElEmam02] (preprint abstract): claims of an optimal size and that "smaller components/classes having a greater defect content" are "due to a mathematical artifact". Their data show "a simple continuous relationship between class size and faults". So defect data do **not** show that small units are worse. The case against over-splitting rests on comprehension arguments (Ousterhout, SMC), not on defect counts.
- Kim, Zimmermann & Nagappan 2014 [Kim14] (abstract, §2.3, Table 2), Microsoft, on the cost of the refactoring itself: "76% of the participants consider that refactoring comes with a risk of introducing subtle bugs and functionality regression". Developers also named over-engineering as a risk.
- In Windows 7 history (Kim14 Table 2), preferential refactoring did go with fewer inter-module dependencies. It was not correlated with a larger reduction in defects (H2.B rejected), nor applied preferentially to modules with scattered changes (H4.C rejected).
- Metz's "wrong abstraction": not used, because the sources above are more rigorous.

**Tests these sources give for keeping two functions in one unit:**
1. They share a hidden decision or information [Parnas72; Ousterhout 9.1].
2. They are conjoined: neither can be read alone [OustMartin].
3. Splitting would give a shallow unit, or one that only delegates [OustMartin; Fowler18 Lazy Element and Middle Man].
4. The split would be coincidental, by size or line count [SMC74].
5. The code follows another decomposition that serves a need you want to keep [Tarr99].
6. No change history shows the parts changing for different reasons [Fowler18; Martin14].

### Q6. Framework-forced co-location

- **Meszaros, Humble Object [Meszaros]** (FT, web draft of *xUnit Test Patterns*; the book is p. 695 and may differ).
  - Problem: "How can we make code testable when it is too closely coupled to its environment?"
  - Answer: "We extract the logic into a separate easy-to-test component that is decoupled from its environment."
  - When To Use It: "whenever we have non-trivial logic in a component that is hard to instantiate because it depends on a framework or can only be accessed asynchronously."
  - The result: "the Humble Object component becomes a very thin adapter layer that contains very little code".
  - The framework-forced case: "Sometimes the host framework requires certain responsibilities in its objects that we cannot move elsewhere." The answer is to give the testable object a reference, or to leave minimal logic in the shell. "The former is almost always possible and is always preferable."
  - **This is the clearest test for framework-forced co-location:** is the logic non-trivial, and does reaching it need the framework? If both, extract.
- **Cockburn 2005, Hexagonal Architecture [Cockburn05]** (via fetch).
  - The problem it targets: the "infiltration of business logic into the user interface code".
  - "A port identifies a purposeful conversation."
  - Adapters convert between a port's API and a technology.
  - The check it proposes: drive the application through tests without the UI. That makes logic leaks visible. It is an architecture-level frame, coarser than Humble Object.
- **Feathers' seams [Feathers]** (secondary, via Fowler's bliki LegacySeam): "a place where you can alter behavior in your program without editing in that place". This is a way to *get* the logic under test before moving it, not a placement rule.
- **Bernhardt, Functional Core, Imperative Shell [Bernhardt]** (catalog description via fetch): "This functional core is surrounded by a shell of imperative code". Testing the core "often naturally allows isolated testing with no test doubles."

**Clearest test.** Humble Object's "When To Use It", combined with Ousterhout's depth check. Extract
when the logic is non-trivial *and* the extracted unit would be deep: much logic behind a small
interface, such as a resolver that takes arguments and context and returns a value. Do not extract a
few lines of glue, because that gives a Lazy Element. Two concrete signs: the logic can be tested
without building the framework object, and a sibling already shows the split.

### Q7. Recording a function-to-code mapping and ranking mismatches

**No accepted standard.**
- Dit et al. 2013 [Dit13] (§1, §2, tools section, §7, author preprint; 89 articles surveyed) state that "there is no commonly accepted set of features associated with the code that implements them".
- They also note that available tools "do not support both locating and documenting a feature's implementation."

Forms that exist:
- **Reflexion map** [Murphy95 §3]: declarative patterns from code entities to model entities. Many-to-many is allowed.
- **Concern graphs** [Robillard07], with FEAT and ConcernMapper as tools. Dit13 describes them: "once a feature's relevant program elements have been found using feature location, they should be saved so that they could be easily accessed in the future."
- **RE4SA alignment matrix** [Spijkman21 §5]: requirement to component, with exact, multi and under allocation.
- **Concept analysis of feature-to-code** [Eisenbarth01 §5] (conference precursor of the TSE 2003 paper, which I did not read).
  - It separates feature-specific from general-purpose code.
  - Code jointly used by several features "can then be considered a component of their own". **That is the basis for rule 8(b).**
  - Its limit: "there are no reliable criteria known that distinguish feature-specific code from general-purpose code, this analysis cannot be automated and human expertise is necessary."

**Ranking.** I found no method that ranks FAD-to-code mismatches. The nearest quantified approach is
**Xiao, Cai, Kazman, Mo, Feng 2016 [Xiao16]** (abstract, §1–2):
- It ranks groups of files ("architectural debts") by maintenance cost, approximated by bug-fixing churn.
- Its "modularity violation" pattern, "where structurally decoupled files frequently change together in the project's revision history", is the measurable form of an implicit flow and of a costly `spread`.
- Result: "The top 5 architectural debts, covering a small portion (8% to 25%) of each project's error-prone files, capture a significant portion (20% to 61%) of each project's maintenance effort."
- **Implication:** cost concentrates, so rank and fix few.

Other ranking signals:
- **Defects per concern** [Eaddy08], with size as the main confounder.
- **Typed divergences** [MNS97]: data interactions rank above calls.
- **Test difficulty** [Meszaros].
- **Refactoring risk** [Kim14].

## 4. Sources

| Tag | Reference | URL / DOI | How read |
|---|---|---|---|
| BP10 | Brinkkemper, Pachidi, *Functional Architecture Modeling for the Software Product Industry*, ECSA 2010, LNCS 6285 | <https://doi.org/10.1007/978-3-642-15114-9_16> | FT (PDF, text extracted) |
| Spijkman21 | Spijkman, Molenaar, Dalpiaz, Brinkkemper, *Alignment and granularity of requirements and architecture in agile development*, IST 133:106535, 2021 | <https://doi.org/10.1016/j.infsof.2021.106535>, [author copy](https://webspace.science.uu.nl/~dalpi001/papers/spij-mole-dalp-brin-21-ist.pdf) | §2.3, 3, 3.1, 5 |
| Molenaar20 | Molenaar, Spijkman, Dalpiaz, Brinkkemper, *Explicit Alignment of Requirements and Architecture in Agile Development*, REFSQ 2020 | <https://doi.org/10.1007/978-3-030-44429-7_13>, [author copy](https://webspace.science.uu.nl/~dalpi001/papers/mole-spij-dalp-brin-20-refsq.pdf) | §5–6 |
| Spijkman19 | Spijkman et al., RE4SA multi-case study, REW 2019 | <https://doi.org/10.1109/REW.2019.00015>, [author copy](https://webspace.science.uu.nl/~dalpi001/papers/spij-brin-dalp-hemm-bosp-19-modre.pdf) | Table IV lessons; searched for code links |
| Murphy95 | Murphy, Notkin, Sullivan, *Software Reflexion Models: Bridging the Gap Between Source and High-Level Models*, SIGSOFT FSE 1995 | <https://doi.org/10.1145/222124.222136>, [copy](https://www.cs.kent.edu/~jmaletic/cs63902/Papers/Murphy95.pdf) | FT (char-coded PDF, decoded) |
| MNS97 | Murphy, Notkin, Sullivan, *Extending and Managing Software Reflexion Models*, UBC TR-97-15 | <https://www.cs.ubc.ca/sites/default/files/tr/1997/TR-97-15_0.pdf> | abstract, §2–3 |
| MNS01 | Murphy, Notkin, Sullivan, *Software reflexion models: bridging the gap between design and implementation*, TSE 27(4), 2001 | <https://doi.org/10.1109/32.917525> | not read (paywall) |
| Passos10 | Passos, Terra, Valente, Diniz, Mendonça, *Static Architecture-Conformance Checking: An Illustrative Overview*, IEEE Software 27(5), 2010 | <https://doi.org/10.1109/MS.2009.117>, [copy](https://homepages.dcc.ufmg.br/~mtov/pub/2010_ieeesw.pdf) | FT |
| Rosik11 | Rosik, Le Gear, Buckley, Babar, Connolly, *Assessing architectural drift in commercial software development: a case study*, SPE 41(1), 2011 | <https://doi.org/10.1002/spe.999> | abstract (UL portal) |
| KP07 | Knodel, Popescu, *A Comparison of Static Architecture Compliance Checking Approaches*, WICSA 2007 | <https://doi.org/10.1109/WICSA.2007.1> | search snippet only |
| deSilva12 | de Silva, Balasubramaniam, *Controlling software architecture erosion: A survey*, JSS 85(1), 2012 | <https://doi.org/10.1016/j.jss.2011.07.036> | abstract (portal summary) |
| Li22 | Li, Liang, Soliman, Avgeriou, *Understanding software architecture erosion: A systematic mapping study*, JSEP 2022 | <https://doi.org/10.1002/smr.2423>, <https://arxiv.org/abs/2112.10934> | abstract |
| Ali18 | Ali, Baker, O'Crowley, Herold, Buckley, *Architecture consistency: State of the practice, challenges and requirements*, EMSE 23, 2018 | <https://doi.org/10.1007/s10664-017-9515-3> | search summary only |
| KS03 | Koschke, Simon, *Hierarchical Reflexion Models*, WCRE 2003 | bibliographic record only | not read |
| Kiczales97 | Kiczales et al., *Aspect-Oriented Programming*, ECOOP 1997 | <https://doi.org/10.1007/BFb0053381>, [copy](https://www.cs.ubc.ca/~gregor/papers/kiczales-ECOOP1997-AOP.pdf) | §1–3 |
| Tarr99 | Tarr, Ossher, Harrison, Sutton, *N Degrees of Separation: Multi-Dimensional Separation of Concerns*, ICSE 1999 | <https://doi.org/10.1145/302405.302457>, [copy](https://www.cs.ubc.ca/~gregor/teaching/papers/p107-tarr.pdf) | §1–2 |
| Eaddy08 | Eaddy, Zimmermann, Sherwood, Garg, Murphy, Nagappan, Aho, *Do Crosscutting Concerns Cause Defects?*, TSE 34(4), 2008 | <https://doi.org/10.1109/TSE.2008.36>, [copy](https://thomas-zimmermann.com/publications/files/eaddy-tse-2008.pdf) | §1, 3.1, 6, 7, 8 |
| Passos21 | Passos, Queiroz, Mukelabai, Berger, Apel, Czarnecki, Padilla, *A Study of Feature Scattering in the Linux Kernel*, TSE 47, 2021 | <https://doi.org/10.1109/TSE.2018.2884911>, [copy](https://www.se.cs.uni-saarland.de/publications/docs/PQM+18.pdf) | abstract, §1 |
| Robillard07 | Robillard, Murphy, *Representing Concerns in Source Code*, TOSEM 16(1), 2007 | <https://doi.org/10.1145/1189748.1189751>, [copy](https://www.cs.mcgill.ca/~martin/papers/tosem2007.pdf) | abstract, §1 |
| Walker12 | Walker, Rawal, Sillito, *Do crosscutting concerns cause modularity problems?*, FSE 2012 | bibliographic record only | not read |
| Parnas72 | Parnas, *On the Criteria To Be Used in Decomposing Systems into Modules*, CACM 15(12), 1972 | <https://doi.org/10.1145/361598.361623>, [copy](https://www.win.tue.nl/~wstomv/edu/2ip30/references/criteria_for_modularization.pdf) | FT |
| SMC74 | Stevens, Myers, Constantine, *Structured Design*, IBM Systems Journal 13(2):115–139, 1974 (1999 reprint 38(2&3):231–256) | <https://doi.org/10.1147/sj.132.0115>, [reprint copy](https://scrapbox.io/files/607d58d8fb61eb001eee7175.pdf) | FT (reprint, third-party upload) |
| Fowler18 | Fowler, Beck, *Refactoring*, 2nd ed., ch. 3 "Bad Smells in Code", Addison-Wesley 2018 | [InformIT excerpt](https://www.informit.com/articles/article.aspx?p=2952392&seqNum=7) (seqNum 7, 8, 14, 18) | via fetch (quotes ≤125 chars + summary) |
| Martin14 | Martin, *The Single Responsibility Principle*, blog, 2014-05-08 | <https://blog.cleancoder.com/uncle-bob/2014/05/08/SingleReponsibilityPrinciple.html> | FT |
| Ousterhout | Ousterhout, *A Philosophy of Software Design*, 1st ed., ch. 9 | [unofficial mirror, en](https://yingang.github.io/aposd-zh/en/ch09.html) | ch. 9 intro, headings, conclusion only, via fetch |
| OustMartin | Ousterhout, Martin, *aposd-vs-clean-code* discussion | <https://github.com/johnousterhout/aposd-vs-clean-code> | FT (README) |
| ElEmam02 | El Emam, Benlarbi, Goel, Melo, Lounis, Rai, *The optimal class size for object-oriented software*, TSE 28(5), 2002 | <https://doi.org/10.1109/TSE.2002.1000452>, [preprint](https://www.ehealthinformation.ca/web/default/files/wp-files/1074.pdf) | preprint abstract, intro |
| Kim14 | Kim, Zimmermann, Nagappan, *An Empirical Study of Refactoring Challenges and Benefits at Microsoft*, TSE 40(7), 2014 | <https://doi.org/10.1109/TSE.2014.2318734>, [copy](https://thomas-zimmermann.com/publications/files/kim-tse-2014.pdf) | abstract, §1, §2.3, Table 2 |
| Meszaros | Meszaros, *Humble Object*, xUnit Test Patterns (web draft; book p. 695), 2007 | <http://xunitpatterns.com/Humble%20Object.html> | FT (web draft) |
| Cockburn05 | Cockburn, *Hexagonal Architecture*, HaT Technical Report 2005.02 | <https://alistair.cockburn.us/hexagonal-architecture/> | via fetch |
| Feathers | Feathers, *Working Effectively with Legacy Code*, 2004, "seam" | via Fowler, [LegacySeam](https://martinfowler.com/bliki/LegacySeam.html) | secondary |
| Bernhardt | Bernhardt, *Functional Core, Imperative Shell*, Destroy All Software screencast | <https://www.destroyallsoftware.com/screencasts/catalog/functional-core-imperative-shell> | catalog text via fetch |
| Dit13 | Dit, Revelle, Gethers, Poshyvanyk, *Feature location in source code: a taxonomy and survey*, JSEP 25(1), 2013 | <https://doi.org/10.1002/smr.567>, [preprint](https://www.cs.wm.edu/~denys/pubs/JSME-FL-SurveyCRCV1.pdf) | §1–2, tools section, §7 |
| Eisenbarth01 | Eisenbarth, Koschke, Simon, *Aiding Program Comprehension by Static and Dynamic Feature Analysis* (conference precursor of TSE 2003, <https://doi.org/10.1109/TSE.2003.1183929>) | [copy](https://www.st.cs.uni-saarland.de/edu/seminare/2004/papers/eisenbarth-feature.pdf) | abstract, §5 (TSE 2003 not read) |
| Xiao16 | Xiao, Cai, Kazman, Mo, Feng, *Identifying and Quantifying Architectural Debt*, ICSE 2016 | <https://doi.org/10.1145/2884781.2884822>, [copy](https://personal.stevens.edu/~lxiao6/papers/ICSE-16-Debt.pdf) | abstract, §1–2 |

## 5. What I could not verify

- **Pachidi's thesis:** not found by web search; the Utrecht thesis repository was not searchable from here.
- **A FAM-line rule for FAD-to-code mismatches:** I found none. The claim "none exists" rests on the papers in rounds 1–3 (`fad-related-work.md`, `fad-open-ends.md` and this note) and a web search, not on a full search of Utrecht publications.
- **Murphy, Notkin & Sullivan, TSE 2001:** paywalled. I used the FSE 1995 paper and TR-97-15 instead.
- **Read only as abstracts, summaries or snippets:** Rosik et al. 2011, de Silva & Balasubramaniam 2012, Li et al. 2022, Ali et al. 2018 (both full-text hosts failed), Knodel & Popescu 2007. Their claims are marked as such and carry no rule on their own.
- **Not read at all:** Koschke & Simon 2003 (hierarchical reflexion models), Walker, Rawal & Sillito 2012. So **I cannot say whether a replication contradicts Eaddy et al.**
- **Eaddy et al. Rhino figures:** §6.1 gives 0.65–0.74 and §6.2 gives method-level 0.77. I report both.
- **Ousterhout's book text:** "classitis", "information leakage", "pass-through methods" and the bodies of §9.1–9.8 were not verified. The ch. 9 quotes came through a fetch tool from an unofficial mirror. The deep/shallow/conjoined quotes come from Ousterhout's own GitHub README, which is primary but not the book.
- **Fowler & Beck, ch. 3:** the fetch tool capped quotes at 125 characters. Some wording in the Divergent Change section (on context boundaries) is paraphrase only.
- **Cockburn and Bernhardt quotes:** came through the fetch tool, not the raw page.
- **Feathers' seam definition:** taken from Fowler's bliki, not the book.
- **Meszaros:** the web draft says the book version (p. 695) "has likely changed substanstially" [sic].
- **SMC74:** read from a third-party upload of the 1999 reprint. Page numbers are the reprint's.
- **Eisenbarth et al.:** I read the conference precursor, whose venue is not printed on the copy, not the TSE 2003 paper.
- **DOIs:** the seven I first wrote from memory (Murphy95, Kiczales97, Tarr99, Parnas72, SMC74, Kim14, Xiao16) were checked against the Crossref API and match the titles. The others come from search results or publisher pages.
- **Tornhill's hotspot analysis** (churn × complexity), a common practitioner ranking, was not read and is not used.
