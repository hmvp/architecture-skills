# Restructuring and change history: what the evidence supports

Research notes, 2026-12-29, for the `change-coupling-review` skill: what a restructuring does to co-change
and hotspot counts, and whether a second run of the skill can tell that it helped.
`change-coupling-evidence.md` covers large commits, tangled commits, non-essential changes (Kawrykow11),
thresholds and renames; this note does not repeat them. `locality-evidence.md` (finding 31) already reports
the main Windows 7 and Brightsquid results; only what bears on co-change is added here.

Source tags are listed in section 4. "§" means I read the sections named, from extracted PDF text (figures
and some tables were not legible). "abstract" means no more than that. "via fetch" means a fetch tool
returned quotes and a summary. "search summary" means a search tool's account of the source: treat it as
second-hand.

## 1. Findings

**Restructuring commits**

1. I found no study that removes refactoring commits from file-level co-change and measures what changes. I found no general figure for the share of co-change relations that refactoring causes.
2. The one count I found is very small. In a study of co-change clusters in six systems, three of the clusters analysed with developers (6%) came from small refactorings, most of it "floss" refactoring mixed into fixes and features. The author proposes detecting refactorings and removing the co-change relations of classes touched only by them. It was not tried [SilvaThesis15 §5.3.4, §5.4].
3. The share of commits that hold a refactoring depends on the project and the method. It is not one number.
   - Windows 7: refactoring commits were 5.8% of commits by keyword search and 1.3% by refactoring branch, with little overlap [Kim14 §4.13].
   - Eclipse, 40 commits compared by hand: 17 held a refactoring, 6 of them nothing else. Weighted by how often messages name refactoring, about 30% mix it with other changes and 3% are pure [MurphyHill09 §3.4–3.5].
   - 21 Java projects: 41.3% of commits held at least one detected refactoring, range 31.2–54.4%, but only 10.8% of modified lines [Niu25 §I, §IV; preprint].
4. Inside bug fixes: refactoring was tangled into 7.8% of bug-fixing commits labelled by hand [Herbold22 §4.1.2]. 19.9% of the lines removed by fixes were refactoring, and so were 6.5% of the lines SZZ flagged as bug-introducing [Neto18 abstract, RQ1].
5. Commit messages do not find them reliably. In the Eclipse sample, commits without a refactoring word also held refactorings, though none of those was pure [MurphyHill09 §3.4]. Detection tools work from the diff. An early RefactoringMiner had precision 0.63 on GitHub commits, and 0.46 for Move Class [Silva16 Table 2]. Later versions report far higher figures on their own oracles; I did not read those papers.
6. Refactorings spread further than other commits: in Windows 7 they touched 20% more files [Kim14 §4.8].
7. What studies do about it, when they do anything: drop large change sets, which also catches bulk restructurings (see the other note; Moonen16 §4.3 names refactoring as one reason). ROSE did not recognise renames at all and listed that as future work [Zimmermann05 §7]. Kim et al. separate refactoring commits from other commits to study their effect, not to clean coupling [Kim14 §4.4].

**Split files and lost history**

8. Refactoring splits histories often. In 15 Java systems, 25% of class and method histories had at least one untracked change (rename, move, extract and the like), and 37% of the most changed 25%. Untracked changes were 10–21% of method-level changes and 2–15% of class-level ones. Renames were only about a third of them [Hora18 §6, §7, §12].
9. The effect on mined rules was small and went both ways. Recovering the links usually added rules (median up to 6.9%), but median precision changed by -1.8% to 1.5% [Hora18 §8]. These were rules about API references inside methods, not pairs of files.
10. For files: up to 38.9% of head files had an incomplete history in seven open-source systems, and 3.3–4.7% in the three with the best-kept histories. The largest figures come mainly from a migration between version control systems [Steidl14 §5.6].
11. I found no study that measures the effect of a file split on hotspot ranks or on file-pair coupling. Two cases show the problem. In ArgoUML a heavily coupled class was deleted, and a new class holding much of its code took over as the most coupled one [Oliva15 §11.5.2, reporting D'Ambros and Lanza]. A before-and-after study could not compare modularity violations at all, because "the file names changed drastically" [Nayebi19 §V].
12. Corrections exist, none tested on hotspot or coupling results for files. Origin analysis finds merges and splits of files and functions from changed call relations [Godfrey05 abstract]. Refactoring-aware tools follow a method or a block through moves and splits [Jodavi22, not read; Hasan24 abstract]. Steidl14 rebuilds file history from clone and name similarity. The practical advice is to prefer histories where files do not move [Oliva15 §11.4].

**Did restructuring help?**

13. The other note says no source measured defects before and after acting on a co-change finding. For coupling itself there is one, and that note missed it. Change couplings in a 500,000-line Java system pointed to one class, which was deduplicated and split. Over the next 15 months no two classes in its module changed together more than six times, and the two main pieces shared fewer than four changes with other classes. Developers said the new interfaces were clearer [Ratzinger05 §4]. It is weak evidence: one module, the authors chose and did the refactoring, no control, a second coupling web was still there, the "before" counts are only in a figure, and new classes start with no history.
14. Negative and mixed results, from section 2: Windows 7 modules that got the most refactoring changed *more* files per check-in afterwards, against the hypothesis [Kim14 §4.8]. An Avaya restructuring cut defects and effort, yet files per change went up across the domain and did not change significantly in the restructured files [Geppert05 §4.3]. The ArgoUML case in finding 11 moved the coupling without removing it.
15. Practitioners can name a way out of most unwanted couplings when shown them (70% of cases investigated at Philips). That is a decision, not a measured result [Vanya12, search summary].

**How long to wait**

16. I found no guidance on how much history is needed after a restructuring.
17. The periods that before-and-after studies used, none of them justified as a minimum: 15 months before and 15 after [Ratzinger05]; 6 months each side, after a 2-month refactoring, with "changed together at least 2 times" as the threshold because history was short [Nayebi19 §IV]; four releases before and one to two after [Geppert05 §4].
18. From change recommendation, not restructuring: suggestions came close to their best within a month of a project's history in one large, busy project [Zimmermann05 §7.10]. Quality falls quickly as the mined history ages; it rises with history length and levels off in the thousands of commits (about 15,000–25,000) [Moonen SCAM16 abstract, §VII]. Weighting recent changes helped in a project that restructures often and did nothing in another [Zimmermann05 §7.11].
19. Tornhill limits the window to the recent period "since over time many design issues do get fixed"; two or three months with much developer activity [Tornhill article, via fetch]. That is advice, with no measurement.

## 2. Before-and-after studies

| Source | What was restructured | What fell | What did not | Controls |
|---|---|---|---|---|
| Ratzinger05 §4 | one class in one Java system, chosen from change couplings | couplings in the module (counts after) | a second web of couplings | none |
| Nayebi19 §V | a start-up's platform; 1713 files became 711 | files hit by Crossing 387 to 47, by Unstable Interface 471 to 59 (both defined with co-change); churn per bug 102 to 33.9 | decoupling level 86% to 83%, propagation cost 6% to 6% | none; "no strict causality" |
| Geppert05 §4 | protocol code in one legacy domain | customer defects (p = .06), effort 11% | files and deltas per change | earlier releases only |
| Kim14 §4.5–4.8 | Windows 7, top 5% refactored modules against the rest | inter-module dependencies (static) | files per check-in: 173% against 96% | the other 95% of modules; correlation only |

Notes on the table:

- Nayebi19's file count fell by more than half, so falls in "files affected" are partly fewer files. Its text gives the fall in resolution time as 72% in one place and 30% in another.
- Kim14's authors believe the rise in files per check-in was "caused by refactorings themselves". If so, refactoring commits inside the window after a change raise the very count meant to show the change worked.
- Geppert05's authors suggest that the releases afterwards held more new features, which touch more files.
- Gatrell and Counsell report that refactored C# classes were less change-prone afterwards [Gatrell15, search summary]. That counts changes per class, not co-change.

## 3. What I could not verify, and doubts

- **Gatrell15:** not read. The publisher copy is marked open but I did not get it.
- **Vanya12 and Vanya et al. 2013 (JSEP):** not read. I do not know whether either measured coupling after the changes.
- **Cui et al., ICPC 2019, on fine-grained co-change, and the Draco line of tools that recommend moves from co-change:** not read, or only searched for refactoring filters.
- **Silva15 ICSME (the published perception study):** not read; I used the thesis. The 6% is 3 clusters. The thesis says "floss refactoring" in one place and "small refactorings" in another for what I take to be the same three.
- **Niu25** is a preprint and its figure rests on RefDiff-style detection plus propagation. Do not cite it as a settled base rate.
- **Ratzinger05 figures** hold the before and after coupling graphs. I did not see them.
- **Geppert05 Table 2** was not legible. I report the direction and significance from the text.
- **Moonen SCAM16:** the journal version (EMSE, 2018) was not read. A search summary of it gives 25,000 commits.
- **Refactoring detectors** are mostly for Java. I did not check which other languages they cover.

**Searched without result** (question 1: share of co-change caused by refactoring, and studies that remove refactoring commits): co-change / logical coupling / evolutionary coupling with refactoring, noise, filter, rename; "caused by refactoring"; refactoring-aware history analysis and defect prediction; share of commits containing refactorings. (Question 2: effect on hotspots): file renames, moves and splits with process metrics, hotspots, history lost; method-level history. (Question 4): history length and age after restructuring; code-maat and CodeScene with resetting history after refactoring. I did not search CodeScene's documentation page by page.

## 4. Sources

| Tag | Reference | URL / DOI | How read |
|---|---|---|---|
| Ratzinger05 | Ratzinger, Fischer, Gall, *Improving Evolvability through Refactoring*, MSR 2005 | <https://doi.org/10.1145/1083142.1083155>, [copy](http://2005.msrconf.org/papers/21.pdf) | full text; figures not seen |
| Nayebi19 | Nayebi, Cai, Kazman, Ruhe, Feng, Carlson, Chew, *A Longitudinal Study of Identifying and Paying Down Architectural Debt*, ICSE-SEIP 2019 | <https://arxiv.org/abs/1811.12904> | abstract, §I, §III in part, §IV, §V, §VI in part |
| Kim14 | Kim, Zimmermann, Nagappan, *An Empirical Study of Refactoring Challenges and Benefits at Microsoft*, TSE 40(7), 2014 | <https://doi.org/10.1109/TSE.2014.2318734>, [author copy](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/kim-tse-2014.pdf) | abstract, §4.2 in part, §4.4–4.9, §4.13 in part, Table 4, §5 in part |
| Geppert05 | Geppert, Mockus, Rößler, *Refactoring for Changeability: A Way to Go?*, METRICS 2005 | <https://doi.org/10.1109/METRICS.2005.40>, [author copy](https://mockus.us/papers/registration.pdf) | abstract, §2.3 in part, §3–§6; Table 2 and figures not legible |
| SilvaThesis15 | L. L. Silva, *Co-Change Clustering*, PhD thesis, UFMG, 2015 | [repository](https://repositorio.ufmg.br/bitstream/1843/ESBF-A9UPEY/1/lucianalourdessilva.pdf) | §5.3.4–5.4 only |
| Hora18 | Hora, Silva, Valente, Robbes, *Assessing the Threat of Untracked Changes in Software Evolution*, ICSE 2018 | <https://doi.org/10.1145/3180155.3180212>, [author copy](https://homepages.dcc.ufmg.br/~mtov/pub/2018-icse.pdf) | abstract, §6 summary, §7, §8 in part, §12 |
| Steidl14 | Steidl, Hummel, Juergens, *Incremental Origin Analysis of Source Code Files*, MSR 2014 | <https://doi.org/10.1145/2597073.2597111>, [copy](https://www.cqse.eu/fileadmin/content/news/publications/2014-incremental-origin-analysis-of-source-code-files.pdf) | abstract, §1 in part, §5.6 |
| Godfrey05 | Godfrey, Zou, *Using Origin Analysis to Detect Merging and Splitting of Source Code Entities*, TSE 31(2), 2005 | <https://doi.org/10.1109/TSE.2005.28> | abstract |
| Jodavi22 | Jodavi, Tsantalis, *Accurate Method and Variable Tracking in Commit History*, ESEC/FSE 2022 | <https://doi.org/10.1145/3540250.3549079> | not read |
| Hasan24 | Hasan, Tsantalis, Alikhanifard, *Refactoring-aware Block Tracking in Commit History* | <https://arxiv.org/abs/2409.16185> | abstract, §1 in part |
| MurphyHill09 | Murphy-Hill, Parnin, Black, *How We Refactor, and How We Know It*, ICSE 2009 | <https://doi.org/10.1109/ICSE.2009.5070529>, [copy](https://people.scs.carleton.ca/~jeanpier/Fall2021/Topic%204-%20About%20Smells%20and%20Refactoring/5-%20HowWeRefactor-icse09.pdf) | abstract, §3.4, §3.5 |
| Silva16 | Silva, Tsantalis, Valente, *Why We Refactor?*, FSE 2016 | <https://doi.org/10.1145/2950290.2950305>, <https://arxiv.org/abs/1607.02459> | §3.4 and Table 2 |
| Niu25 | Niu et al., *Refactoring ≠ Bug-Inducing: Improving Defect Prediction with Code Change Tactics Analysis*, preprint 2025 | <https://arxiv.org/abs/2507.19714> | the findings in §I and the passage in §IV |
| Herbold22 | Herbold et al., *A fine-grained data set and analysis of tangling in bug fixing commits*, EMSE 27, 2022 | <https://doi.org/10.1007/s10664-021-10083-5> | abstract, §2 in part, §4.1.2 in part |
| Neto18 | Neto, da Costa, Kulesza, *The Impact of Refactoring Changes on the SZZ Algorithm*, SANER 2018 | <https://doi.org/10.1109/SANER.2018.8330225>, [author copy](https://danielcalencar.github.io/papers/Edmilson_SANER18.pdf) | abstract, §1 in part, RQ1 results |
| Zimmermann05 | as in the other note | <https://doi.org/10.1109/TSE.2005.72> | §7.10–7.12 |
| Moonen SCAM16 | Moonen, Di Alesio, Rolfsnes, Binkley, *Exploring the Effects of History Length and Age on Mining Software Change Impact*, SCAM 2016 | <https://doi.org/10.1109/SCAM.2016.9>, [author copy](https://www.cs.loyola.edu/~binkley/papers/scam16-history-exploration.pdf) | abstract, §VII, passages on history length |
| Moonen16 | as in the other note | <https://doi.org/10.1145/2970276.2970327> | §4.3 |
| Oliva15 | as in the other note | <https://doi.org/10.1016/B978-0-12-411519-4.00011-2> | §11.4, §11.5.2 |
| Tornhill article | Tornhill, *Code as a Crime Scene* (article) | <https://www.adamtornhill.com/articles/crimescene/codeascrimescene.htm> | via fetch |
| Vanya12 | Vanya, Premraj, van Vliet, *Resolving unwanted couplings through interactive exploration of co-evolving software entities*, IST 2012 | <https://doi.org/10.1016/j.infsof.2011.11.003> | search summary of the abstract |
| Gatrell15 | Gatrell, Counsell, *The effect of refactoring on change and fault-proneness in commercial C# software*, SCP 102, 2015 | <https://doi.org/10.1016/j.scico.2014.12.002> | search summary |

## 5. What a skill may claim

**May claim, with the citation**

- Renames, moves and extractions often split a class's or method's history: a quarter of histories, more for the most changed [Hora18, Java].
- A restructuring can move coupling to the new files without removing it [one case, Oliva15 §11.5.2].
- One industrial case found low co-change in a module for 15 months after a coupling-driven refactoring [Ratzinger05]. Say "one case, no control".
- Files changed per check-in can rise after heavy refactoring [Kim14; Geppert05].
- Commit messages miss refactorings mixed with other work [MurphyHill09].

**May only argue (say it is our reasoning)**

- Set aside commits that only restructure before counting, list them, and print the counts with and without them. Do not set aside mixed commits silently. No study tested this on file coupling.
- After a split, follow the new files. Report the old path's history beside them and do not rank new and old files as if their histories matched.
- After a restructuring, count only commits made after it, starting once it is finished. A pair cannot reach a floor of N shared commits until at least N such commits exist, so report "too early to say" rather than "fixed". State how many commits and how much time the window holds.
- Judge a restructuring by the change it was meant to localise: take the later commits that make that kind of change and count the files or modules they touch.
- A second run that shows less coupling may only show less history. Say so.

**Must not claim**

- That restructuring lowers co-change, coupling, defects or effort as a general result.
- That any share of co-change or of commits is refactoring, as a base rate.
- That filtering refactoring commits improves the accuracy of co-change results. Kawrykow11 (other note) tested removal of non-essential method updates, not of refactoring commits.
- That any number of commits or months is enough after a restructuring.
- That a pair which no longer appears has been decoupled. The files may be new, renamed or simply untouched.
