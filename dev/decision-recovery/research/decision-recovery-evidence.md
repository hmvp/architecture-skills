# Decision recovery: what the evidence supports

Research notes, 2026-12-29, for a `decision-recovery` skill: find the load-bearing design decisions a
codebase holds but no document states, reconstruct each one's reason from the evidence, grade the reason,
check that it still holds, and offer to record the confirmed ones as short ADRs.

Source tags are listed in section 5. "FT" means the full text was read, "§" the sections named,
"abstract" no more than that, "via fetch" a fetch tool's short quotes plus summary, "snippet" a search
tool's summary. Five parallel readers took questions 1 to 5 and reported quotes with section numbers; I
merged the reports, checked the quotes this note leans on most against the extracted text (Kruchten04,
Parnas86, TangThesis, Tian22, Shahbazian18, Karan26, MaipraditSCAM, Ernst15, PerryWolf92, Feilkas09,
Buchgeher23) and did question 6 myself, against git 2.56.1's documentation and a throwaway repository.

## 1. Summary

**What a decision is, and which to recover**

1. No source tests which decisions matter. All of it is proposal, experience report or opinion, and the criteria differ: effect on a system quality [Tyree05 p. 20], cost of change [Fowler03; Booch], "structure, non-functional characteristics, dependencies, interfaces, or construction techniques" [Nygard11], seven criteria with no threshold ("The ASR Test is not a quantitative tool") [Zimmermann20]. MADR declines to draw the line [MADR].
2. Kruchten's ontology has three classes: existence (structural, behavioural), property (a rule or a constraint) and executive (process, technology, tool); a ban is a kind of existence decision [Kruchten04 §3]. A ban states "that some element will not appear in the design or implementation" and matters "precisely because such decisions are lacking any 'hooks' in traditional architecture documentation because they are not traceable to any artifact present" [§3.1.1]. Property decisions are "implicit and rapidly forgotten" [§3.2]. Existence decisions "are not in themselves that important to capture, since they are the most visible" [§3.1]. One system as example, no evaluation [§8].
3. Jansen and Bosch define a decision as "architectural additions, subtractions and modifications", with rationale, design rules and constraints, and name what goes wrong when it is not written: "Design rules and constraints are violated" and "Obsolete design decisions are not removed" [Jansen05 §2, §3; one student system]. Those are the register's "drifted" and "expired" groups.
4. Kruchten supplies the rest of the register's vocabulary: states "challenged" and "obsolesced", a relation "does not comply with", "overrides" for a local exception, "constrains" ("If decision A is dropped, then decision B is dropped"), and scope ("By default (if not documented) the decision is universal") [Kruchten04 §4–6].
5. The case for recovery is the newcomer who meets an unexplained decision and can only "Blindly accept the decision" or "Blindly change it" [Nygard11]. Tyree and Akerman keep assumptions as a field of their own: "If the assumptions change, a decision would have to change as well" [Tyree05 Table 1].

**Recovering after the fact**

6. No study measures recall against the decisions really taken. The best proxy: RecovAr linked 63–85% of in-house architectural changes to an issue in Hadoop and Struts ("73% on average"), 19–24% before third-party code was removed; two PhD students judged 76–78% of the recovered decisions acceptable; the developers were not asked [Shahbazian18 §IV]. Quality fell as a decision grew: mean score 0.89–0.99 for one issue with one change, 0.50–0.78 for compound and cross-cutting ones [Fig. 10].
7. Structure can be recovered, reasons cannot: ADDRA uses "architectural deltas to provide the architect with clues" and needs the architect's tacit knowledge [Jansen08 abstract; Shahbazian18 §V]; restoration techniques recover "not architecture rationale. At best, the rationale can only be deduced" [deSilva12, via the thesis]. Four LLMs on 30 real decisions: "Commits show what changed, not why", and the rationale "usually needs to be added or checked" [Karan26 §5].
8. Commit messages: in 1,597 messages from five Java projects 56% state both what and why, 28% no why, about 4% neither; "no why" plus "neither" runs from 8.8% to 49.1% by project [Tian22 §4.1]. That is generous: a bare link to an issue counted as "why" [§3.2], and links often fail to deliver it [LiAhmed23, abstract]. Where norms demand it the reason is there: 98.9% of 404 Linux OOM-killer commits hold a rationale sentence [Dhaouadi24 §4].
9. Issues and discussion: 18% of Hadoop's issues and 6% of Struts' had architectural effect [Shahbazian18 §IV-A]; architects labelled 781 of 2,139 pre-filtered issues (36.5%) as decisions, 166 of them bans [Bhat17 §4.3]. About 1% of mailing-list posts are architectural and 71–74% of those carry rationale [Bi21 §4.2]. A few people hold it: "99% of developers contribute to less than 15% of all design discussions" [Brunet14 §3].
10. Comments rarely say why: rationale is about 2% of comment blocks in six Java systems [Pascarella17 Fig. 2] and appears in 13% of Java class comments [Rani21 Table 4]. But an issue id in a comment is usually a pointer to the reason: 1,397 of 1,530 (91%) [MaipraditSCAM Table IV].
11. Developers have the same problem: 66% call "understanding the rationale behind a piece of code" a serious problem, 82% say it takes a lot of effort to learn "why the code is implemented the way it is", and they read code (42% of the time), the debugger (20%) and check-in comments or diffs (16%), then ask a teammate [LaToza06 §6, Table 2; Microsoft].

**How sure a reconstructed reason is**

12. No source measures the accuracy of a reason by when or how it was written. The literature gives mechanisms and some rates; any ranking of evidence is inference.
13. A later document is a justification, not a history: published designs show "what he wishes he had done, not what actually did happen", and after a change documents "must be faked to look as if the change had been the original design" [Parnas86 §II, §V.G]. Parnas and Clements think that is the useful document, with one addition: record "all of the design alternatives that we considered and rejected" [§VII]. Real motives they name: "a favourite idea", and reuse because "it is good enough" [§II].
14. People forget: 40.9% of 66 architects say they often or always forget the reasons for their own designs, and 80% say that without rationale they may not understand another's design [TangThesis Tables 5.11, 5.12]. The choice between options is the least recorded part: "why it is better than alternative designs are usually not documented" [Tang06-TR §4.5].
15. People also explain plausibly: reports on one's own reasons "are based on a priori, implicit causal theories", and observers who were not there give similar accounts [Nisbett77, abstract and opening]. Reconstruction "may introduce the biases of the person producing the rationales" [Lee97].
16. Text written at the time goes stale: only "13% to 20% of code changes trigger a comment change" (1,500 Java projects), and rationale comments were found outdated after a code change [Wen19 §IV].
17. Readers who infer a reason from the artefact are "not always right", and 11 of 45 unanswered rationale questions concerned something the designers had never considered [Karsenty96 §4, Table 1; six designers, mechanical design].

**Decisions that outlive their reason**

18. Debt often comes from a sound decision whose context moved: decisions "made long ago by other people ... may have appeared correct at the time, but subsequent events led to problems" [Ernst15 §6.2; 536 complete responses, three organisations].
19. Workarounds that wait on an outside event are identifiable and checkable: 5.3% of 5,529 self-admitted-debt comments in 15 Java projects are "on-hold" [MaipraditEMSE §6]; of 40 still in the code, 10 named an issue already resolved [MaipraditSCAM §IV]. The check: the issue is "'resolved', 'closed', or 'verified'" with resolution "fixed" [§III-D3]. Half were removed the day the issue closed, "it takes longer than one year to remove 13%" [§V-B]. A resolved issue did not make removal simple in one of two confirmed cases [§V-C].
20. A comment that disappears is weak evidence: 20–50% of debt comments go when a whole class or method is dropped, and 8% of removals are acknowledged in the commit message [Zampetti18, abstract].
21. Pins: 52.2% of 1,146 JavaScript repositories pin a dependency; seven developers who explained one gave breaking changes (5), mistrust of semantic versioning (3), transitive compatibility (1) [Jafari21 Tables 3, 7]. The authors had to email developers to learn the reasons. No study I found measures how often a pin's reason is recorded.
22. Flags: 70% of Chrome's 2,409 toggles were removed within five years, with a long tail that never was [Rahman16 §4]. At Uber a flag is stale "when the purpose that necessitated its introduction is resolved", yet "even when flags are completely rolled out, they may not necessarily be stale" (kill switches); owners who had left made flags "orphaned" [Piranha20 §1, §3, §6].
23. Assumptions are the usual hidden reason: "Most if not all of these assumptions are implicit" [Garlan95 §1; one case]. The papers on recording them [Lago05; Yang16; Yang18] were not readable from here.
24. Chesterton's fence names two of the register's groups: once the purposes are known, one "may really be able to say that they were bad purposes, or that they have since become bad purposes, or that they are purposes which are no longer served" [Chesterton29]. Hyrum's Law is the caution after that: "all observable behaviors of your system will be depended on by somebody" [Hyrum]. Both are principles, not evidence.

**Erosion, and whether recording helps**

25. Rationale is part of architecture ("Software Architecture = {Elements, Form, Rationale}"), there to tell "what is 'load-bearing' from what is 'decoration'"; "erosion is due to violations of the architecture", "drift is due to insensitivity about the architecture" [PerryWolf92 §2.3, §3.1].
26. Lost knowledge is a named cause of erosion, not the top one: 11 of 73 studies (15.1%) [LiSMS22 Table 10]; sixth of twelve causes among practitioners [LiPract21 Table V].
27. A mismatch between a recorded rule and the code is usually the record's fault: in three industrial systems 9–19% of dependencies broke the documented architecture, and developers attributed 72–90% of those to the documentation and 10–28% to the code [Feilkas09 Table 5].
28. A rationale document answered 31 of 76 "why" questions (41%), and availability did not mean use: "it is not because such documents ... are available that they will be consulted" [Karsenty96 §4, §5].
29. Evidence that recording pays is missing by the field's own count: of 144 papers on architectural decisions 63% are evaluated by example only and 4% by experiment [TofanSMS14 §4.1.1]. Full rationale is "not cost effective to write, maintain, or read"; keeping the items needed at least half the time halves it [Falessi13, abstract].
30. ADRs in the open: of 921 GitHub repositories with ADRs, 554 hold 1–5 and 47 more than 20; 3,255 of 6,362 ADR files were never touched after the first commit; Nygard's template is used in about 75% [Buchgeher23 §IV.B]. One company, three months: easy to write; agreed to name ADRs in commit messages and keep them with the code [Ahmeti24 §6.2]. MADR 4 adds a "Confirmation" section: how compliance "can/will be confirmed" [MADR].

**Git** (documentation of 2.56.1, most behaviours also run; table in section 3)

31. `-S` finds commits that change "the number of occurrences" of a string; `-G` finds any added or removed line matching a regex [git docs, `diff-options`]. So `-S` finds the add, the removal and a move to another file, and "will not detect in-file moves" [`gitdiffcore`]; `-G` also reports reformatting and edits on the line.
32. `git log` shows no diff for merge commits unless asked, so pickaxe skips what a merge itself introduced. In my test only `-m`, `--cc`, `--first-parent` or `--diff-merges=...` found it.
33. `git blame` names "the revision which last modified the line", not the one that introduced the idea, and "does not tell you anything about lines which have been deleted or replaced" [`git-blame`]. It follows whole-file renames; `-M` and `-C` follow moved and copied lines, with thresholds of 20 and 40 alphanumeric characters.
34. In a shallow clone the boundary commit looks like the origin of everything older: in my test `-S` and `--diff-filter=A` both named it, and blame marked it only with `^`.

## 2. Rules for a skill

Each rule ends with its sources and how strong they are.

1. **Look for bans and rules on purpose; the structure shows only what exists.** Ask what an obvious reader would expect and not find (no ORM, no cache, one store where two are usual) and what holds everywhere. [Kruchten04 §3.1.1, §3.2] Medium: an argument, never tested.
2. **Apply a short significance test per repository, and say it is a judgement.** Keep a candidate when one clearly holds: costly to reverse [Fowler03; Booch]; affects a system quality [Tyree05]; fixes structure, a dependency, an interface or a construction technique [Nygard11]; cuts across several parts, or concerns an outside dependency the team does not control [Zimmermann20]; the reason is not obvious, so a newcomer would accept or change it blindly [ISO-template; Nygard11]. Drop what is local and easy to change by refactoring [Zimmermann20]. Weak: opinion only, no threshold anywhere.
3. **Keep the register short.** Architects "should make as few decisions as possible" [Tyree05 p. 20]; most repositories that try ADRs stop at five or fewer [Buchgeher23]. Medium.
4. **Profile the evidence first and print the profile**: share of sampled commit messages that state a reason, share that name an issue or pull request, merge style (merge commits, squash, rebase), whether the clone is shallow. [Tian22 §4.1; Shahbazian18 §IV-C; git docs] Medium.
5. **Search in this order**: decision records and design documents; comments at the site; the introducing commit's whole message; the issue or pull request it names, opened and read; discussion near that date; what the code did before; people. [LaToza06 §6.1; Tian22; MaipraditSCAM Table IV; Bi21] Medium for the sources, the order is my inference.
6. **A link is not a reason.** Quote the sentence that gives the reason, or record that none was found. [Tian22 §3.2; LiAhmed23] Weak to medium.
7. **A reason read off a diff is the reader's, not the authors'.** Never write it as "was chosen because". [Karan26; deSilva12; Lee97; Karsenty96 §4] Medium.
8. **Grade every reason on the scale of section 3, and say which question the evidence answers**: is the decision defensible today, or what actually drove it. A later document is good evidence for the first and weak for the second. [Parnas86; Tang; Nisbett77; Lee97] The scale's order is inference.
9. **Corroboration raises a grade only between independent sources**: another author, or another kind (a stated reason plus a test or earlier behaviour that fits). A comment and a commit message from one change count once; so does a person who has just reread the record. If the diff does not do what the message says, grade down. Inference of mine, from Lee97 and Nisbett77.
10. **Ask people last, the few who took part, and ask for the artefact**: "what would I find, and where?" before "why?". A named ticket or benchmark that is found gets its own grade; an unsupported recollection stays "told now". [Nisbett77; TangThesis; Brunet14; Bi21] Medium for whom to ask, inference for the wording.
11. **Allow "no decision was made", "first thing that worked" and "alternatives: not recorded".** Do not invent the options weighed. [Karsenty96 Table 1; Parnas86 §II; Tang06-TR §4.5] Weak to medium.
12. **Promise no recall.** Report "N found, an unknown number missed", and mark cross-cutting and many-commit decisions lower. [Shahbazian18 §IV] Strong as an absence of evidence.
13. **Leave vendored, third-party and generated code out before looking.** [Shahbazian18 §IV-C: coverage rose from about 20% to 73%] Medium.
14. **"Expired" needs a known reason shown not to hold.** An unknown reason goes to the questions, never to the removal candidates. [Chesterton29; Nygard11] Principle, not evidence.
15. **Check a reason with the check for its kind (section 3), and hand the owner a finding, not a change.** [MaipraditSCAM §III-D3, §V-C; MaipraditEMSE §6; Piranha20] Medium.
16. **Classify an issue reference before checking its status** (reason pointer or waiting condition), and never read a vanished TODO as "done". [MaipraditSCAM Table IV; Zampetti18] Medium.
17. **An expired reason does not show the behaviour is unused.** Search for what depends on it and say what was searched. [Hyrum] Principle.
18. **Word an expired decision without blame**: it "may have appeared correct at the time". [Ernst15 §6.2] Strong for the observation.
19. **Drift: state the rule, find the code that breaks it, then decide which is wrong.** Start from "the decision moved on" and ask a person; most mismatches are the record's. [Feilkas09; one study, three systems] Medium.
20. **Record in Nygard's form (status, context, decision, consequences), in the repository, one to two pages.** Add: "reconstructed on <date>" with the evidence grade, the paths governed and the introducing commit, the assumptions as their own lines, a confirmation line (the search or test that would show the code has left the decision), and a one-line pointer at the load-bearing site. [Nygard11; Buchgeher23; Tyree05; MADR; Ahmeti24; Karsenty96 §4] Medium for the short form, weak for each addition: nobody measured them.
21. **Claim only this about recording**: maintainers ask "why" more than anything else and a record answers a useful share; lost knowledge is one named cause of erosion. Do not claim that ADRs reduce erosion, stay current or get read. [Karsenty96; LiSMS22; TofanSMS14; Buchgeher23] Strong as a limit.
22. **In git, start from pickaxe, not blame, and repeat until the first version.** Use `-S` for the introduction and removal, `-G` when `-S` finds nothing, add `--first-parent` (or `-m`, `--cc`) for merges, `--follow` for one renamed file, and test for a shallow clone before trusting any "first" commit. [git docs; own test] Strong.
23. **Link decisions and give each a scope**: an expired parent flags the decisions it constrains; note local overrides. [Kruchten04 §4.3, §5] Weak.

## 3. Tables

**Kinds of decision** [Kruchten04 §3]; the examples are mine.

| Kind | Example | Visible in code? |
|---|---|---|
| Existence, structural | all database access goes through one package | yes: low priority alone, needed to anchor the others |
| Existence, behavioural | services talk over a queue, never by direct call | partly |
| Ban | no ORM; no background threads in the request path | no: "lacking any 'hooks'" |
| Property (rule or constraint) | every handler is idempotent; the domain crate never imports the web framework | no single place |
| Executive | minimum language version; one database product; a pinned or vendored library | in manifests, the reason is not |

**Grades of evidence for a reason.** The order is inference (finding 12); each weakness is sourced.

| Grade | Evidence | Weakness |
|---|---|---|
| A, recorded then | introducing commit message, the issue or pull request it names, a design note of that date | may state what and not why [Tian22]; goes stale when the code moves on [Wen19] |
| B, recorded later | later ADR or comment by someone placed to know | a justification by design [Parnas86]; the writer's bias [Lee97] |
| C, implied by the change | the diff, earlier behaviour, a test added with it, a linked bug | "can only be deduced" [deSilva12]; shows no rejected options [Tang06-TR] |
| D, told now | recollection of the author or a colleague | forgetting [TangThesis]; plausible theories [Nisbett77] |
| E, guessed | the reader's explanation, no artefact | the same mechanism as D, without having been there [Nisbett77] |

**Reasons by how they expire.** The classification is mine; the sources back single rows.

| Reason | Check today | By agent alone? |
|---|---|---|
| Bug or missing feature in a dependency | the named issue is resolved and fixed [MaipraditSCAM]; the fix is in the locked version (my addition) | yes; removal may still be hard |
| "Until version X" or "after date D" | compare with the current version or date [MaipraditEMSE] | yes |
| Version pin or vendored copy | reason in the manifest comment or introducing commit; if none, "unknown", not "expired" [Jafari21] | finding the reason, yes; a trial upgrade belongs on a separate branch |
| Rollout flag | untouched for a set period, both branches reachable [Piranha20] | no: it may be a kill switch |
| Platform or runtime limit | compare with the CI matrix and manifests (inference) | mostly |
| Load, scale or performance assumption | find the number or benchmark cited; otherwise ask (inference) | rarely |
| Team, organisation, contract, regulation, cost | nothing reliable in the repository [Kula18 §6; Piranha20] | no |

**Git commands.** "Test" marks what I ran in a twelve-commit repository on git 2.56.1.

| Command | Finds | Does not find, or misleads |
|---|---|---|
| `git log -S<string> [--all]` | commits where the count of the string in a file changes: add, removal, move to another file (test) | in-file moves, edits that keep the string, whole-file renames, merges by default (test) |
| `git log -G<regex>` | any added or removed line that matches | adds noise: reformatting, reordering (test) |
| `git blame -w -M -C -C -C` | last commit to change each line, through whitespace changes, moves within the file and copies from other files | the introduction; deleted lines; lines shorter than the 20 and 40 character thresholds (test: `-M10 -C10` was needed for a short line) |
| `--ignore-rev`, `--ignore-revs-file` | blame as if a bulk commit "never happened" | `.git-blame-ignore-revs` is a hosting convention: git reads it only when named or set in `blame.ignoreRevsFile` |
| `git blame --reverse <start>..` | "the last revision in which a line has existed" | needs the path to exist at the start |
| `git log --follow -- <file>` | history "beyond renames" | "works only for a single file" |
| `git log --follow --diff-filter=A -- <file>` | the commit that first added the file; without `--follow`, the rename commit (test) | a shallow boundary poses as the add (test) |
| `git log --diff-filter=D -- <path>` | the commit that deleted a path (test) | default history simplification can hide a commit; `--full-history` walks every edge |
| `git log -L:<func>:<file>` | the history of a line range or function, across whole-file renames (test) | stops at the commit that moved the block (test); one start revision; the range must exist there |
| `git log --merges --ancestry-path <c>..<branch>` | the last line is the merge that brought `<c>` in (test) | nothing in a squash or rebase history |

Pull requests: the default merge message is "Merge pull request #123 from patch-1"; with a squash "You lose information about when specific changes were originally made and who authored the squashed commits", and its message depends on repository settings; rebase-and-merge "creates new commit SHAs" [GitHub docs]. `GET /repos/{owner}/{repo}/commits/{commit_sha}/pulls` "Lists the merged pull request that introduced the commit" [GitHub REST, via fetch]. Do not combine `--reverse` with `-n 1` to get the oldest match: the limit applies first (in my test with `-S` it printed nothing).

## 4. What I could not verify, and where sources disagree

- **Jansen, Bosch, Avgeriou 2008 (ADDRA):** abstract only; the Groningen repository refused every request and the Internet Archive was offline. Its steps and case study (from memory, unverified: five steps ending in recovery with the architect; a system called Athena) and the limits its authors state were not read.
- **Lago & van Vliet 2005; Yang, Liang, Avgeriou 2016, 2017, 2018:** snippets only. The kinds of assumption (from memory, unverified: technical, organisational, managerial), the share of practitioners who do not record assumptions, and Yang's evaluation method are not established here. Roeller, Lago & van Vliet 2006, "Recovering architectural assumptions" (<https://doi.org/10.1016/j.jss.2005.10.017>), turned up late and was not read; it is the closest prior method and should be.
- **Not read:** Bosch 2004 (its three problems are confirmed in Jansen05 §3); Kruchten, Lago & van Vliet 2006; van der Ven & Bosch 2013 (Bhat17 §3 reports that six experts found design decisions in 67 of 100 commit messages: second-hand); ISO/IEC/IEEE 42010 itself (I used Hilliard's template for it); Burge 2008; Dutoit et al. 2006; Shum & Hammond 1994; van Vliet & Tang 2016; Fischhoff 1975; Falessi et al. 2006; Tofan et al. 2013; Manteuffel et al. 2016; Capilla et al. 2016; Hoyos et al. 2021; Kruchten, Nord & Ozkaya 2012. Bratthall et al. 2000 and Shahin et al. 2014, the two controlled experiments on whether rationale helps understanding, were seen as search summaries only (both said to report a gain) and carry no rule.
- **Ko, DeLine, Venolia 2007:** the prose was read, the digits were lost in extraction. From memory, unverified: "Why was the code implemented this way?" was among the needs most often left unsatisfied.
- **Zannier et al. 2007** (designers often take a satisfactory option without comparing) is a snippet. It disagrees with Tang's respondents, who say they compare alternatives; one is interview, the other self-report.
- **Tang:** the thesis gives 40.9% (levels 4 and 5) and elsewhere "74%" (levels 3 to 5) for forgetting. The numbers come from the technical report and thesis chapter 5, not the journal article.
- **Dyer et al. 2013** (about 14% of commit messages empty, 66% a few words) is second-hand through Tian22 §1.
- **Shahbazian18:** the abstract says recall 75%, the body "73% on average". It reports no share of decisions that never reached the issue tracker.
- **Pascarella17:** counts were mapped from figure labels in extracted text; the line share is 1.8–2.0% depending on a total that does not add up.
- **Kula18:** "81.5% of the studied systems still keep their outdated dependencies" is the abstract; the body gives 81.5% as a per-library central value. Not used in a rule.
- **Lifetime of self-admitted debt:** Potdar & Shihab 2014 (<https://doi.org/10.1109/ICSME.2014.31>; 26.3–63.5% of such comments removed in later releases, four projects) and Maldonado et al. 2017 (<https://doi.org/10.1109/ICSME.2017.8>; 40.5–90.6% removed, five projects) were read in part. Maldonado's introduction and results give different averages. Neither carries a rule.
- **de Silva & Balasubramaniam 2012:** read through chapter 2 of de Silva's thesis; wording may differ from the paper. It does not list lost rationale among its "fundamental causes".
- **Karsenty96** is mechanical design, six designers. **Feilkas09** is three systems of one company and technology.
- **Disagreement on existence decisions:** Kruchten ranks them low for capture; ADR practice, Nygard's examples included, records mostly those.
- **Chesterton's fence in software:** no canonical engineering source found; the passage is from two web transcriptions that agree, not a print scan. Hyrum's Law was read on its own page.
- **Git:** every row of the table was run except `blame --reverse`, `--ignore-revs-file`, `--all` and `--full-history`, which rest on the documentation. Rewritten or imported history (filter-repo, a repository import, subtree merges) was not tested: my inference is that history then starts at the import commit and the reason lives in another repository. The "(#123)" suffix on squash commit subjects is common practice; I did not find it in the documentation I read.
- **DOIs:** all DOIs in this note were checked against the Crossref API and match the titles, except the thesis DOI, which Crossref does not hold.

## 5. Sources

| Tag | Reference | URL / DOI | How read |
|---|---|---|---|
| Kruchten04 | Kruchten, *An Ontology of Architectural Design Decisions in Software-Intensive Systems*, 2nd Groningen Workshop on Software Variability Management, 2004 | [author copy, dated 2007](https://philippe.kruchten.com/wp-content/uploads/2009/07/kruchten-2004-design-decisions.pdf) | FT |
| Jansen05 | Jansen, Bosch, *Software Architecture as a Set of Architectural Design Decisions*, WICSA 2005 | <https://doi.org/10.1109/WICSA.2005.61> | §1–4, §6.1 |
| Tyree05 | Tyree, Akerman, *Architecture Decisions: Demystifying Architecture*, IEEE Software 22(2), 2005 | <https://doi.org/10.1109/MS.2005.27> | FT |
| Nygard11 | Nygard, *Documenting Architecture Decisions*, blog, 2011-11-15 | <https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions> | FT |
| Zimmermann20 | Zimmermann, *Architectural Significance Criteria and Some Core Decisions Required*, blog, 2020 | <https://ozimmer.ch/practices/2020/09/24/ASRTestECSADecisions.html> | FT |
| Fowler03 | Fowler, *Who Needs an Architect?*, IEEE Software 20(5), 2003 | <https://doi.org/10.1109/MS.2003.1231144>, [author copy](https://martinfowler.com/ieeeSoftware/whoNeedsArchitect.pdf) | FT |
| Booch | Booch, *Handbook of Software Architecture*, front page, undated | <https://handbookofsoftwarearchitecture.com> | one paragraph |
| ISO-template | Hilliard, *Architecture description template for use with ISO/IEC/IEEE 42010:2011*, v2.2 | <http://www.iso-architecture.org/ieee-1471/templates/42010-ad-template.pdf> | §1.3.3, App. A |
| MADR | *Markdown Architectural Decision Records*, home page and 4.0.0 template | <https://adr.github.io/madr/> | three passages; template FT |
| Jansen08 | Jansen, Bosch, Avgeriou, *Documenting after the fact: Recovering architectural design decisions*, JSS 81(4), 2008 | <https://doi.org/10.1016/j.jss.2007.08.025> | abstract |
| Shahbazian18 | Shahbazian, Lee, Lu, Brun, Medvidovic, *Recovering Architectural Design Decisions*, ICSA 2018 | <https://doi.org/10.1109/ICSA.2018.00019>, [author copy](https://people.cs.umass.edu/~brun/pubs/pubs/Shahbazian18icsa.pdf) | FT |
| Bhat17 | Bhat, Shumaiev, Biesdorf, Hohenstein, Matthes, *Automatic Extraction of Design Decisions from Issue Management Systems*, ECSA 2017 | <https://doi.org/10.1007/978-3-319-65831-5_10> | §2–4, §6 |
| Bi21 | Bi, Ding, Liang, Tang, *Architecture information communication in two OSS projects*, JSS 2021 | <https://doi.org/10.1016/j.jss.2021.111035>, <https://arxiv.org/abs/2107.01446> | abstract, §1, §3, §4.2–4.4 |
| Brunet14 | Brunet, Murphy, Terra, Figueiredo, Serey, *Do developers discuss design?*, MSR 2014 | <https://doi.org/10.1145/2597073.2597115> | FT |
| Tian22 | Tian, Zhang, Stol, Jiang, Liu, *What Makes a Good Commit Message?*, ICSE 2022 | <https://doi.org/10.1145/3510003.3510205>, <https://arxiv.org/abs/2202.02974> | §1, §3.2, §4.1 |
| LiAhmed23 | Li, Ahmed, *Commit Message Matters*, ICSE 2023 | <https://doi.org/10.1109/ICSE48619.2023.00076> | abstract |
| Dhaouadi24 | Dhaouadi, Oakes, Famelis, *Rationale Dataset and Analysis for the Commit Messages of the Linux Kernel Out-of-Memory Killer*, ICPC 2024 | <https://doi.org/10.1145/3643916.3644413>, <https://arxiv.org/abs/2403.18832> | §3, §4.1–4.2, §5 |
| Pascarella17 | Pascarella, Bacchelli, *Classifying Code Comments in Java Open-Source Software Systems*, MSR 2017 | <https://doi.org/10.1109/MSR.2017.63> | taxonomy, RQ2, Fig. 2 |
| Rani21 | Rani, Panichella, Leuenberger, Di Sorbo, Nierstrasz, *How to identify class comment types?*, JSS 2021 | <https://doi.org/10.1016/j.jss.2021.111047>, <https://arxiv.org/abs/2107.04521> | §3.1, Table 4 |
| Karan26 | Karan, Dhar, Soliman, Vaidhyanathan, *Can LLMs Extract Architectural Design Decisions from Source Code Commits?*, preprint 2026 | <https://arxiv.org/abs/2609.03721> | FT (short paper) |
| Parnas86 | Parnas, Clements, *A Rational Design Process: How and Why to Fake It*, TSE SE-12(2), 1986 | <https://doi.org/10.1109/TSE.1986.6312940>, [copy](https://users.ece.utexas.edu/~perry/education/SE-Intro/fakeit.pdf) | FT |
| Tang06-TR | Tang, Babar, Gorton, Han, *A survey of architecture design rationale*, Swinburne report SUTICT-TR2005.02 (journal: JSS 79(12), 2006) | <https://doi.org/10.1016/j.jss.2006.04.029> (journal, not read) | report §4 and tables |
| TangThesis | Tang, *A rationale-based model for architecture design reasoning*, PhD thesis, Swinburne | <https://doi.org/10.25916/sut.26284492> (not in Crossref) | §5.3.5–5.3.7 |
| Lee97 | Lee, *Design rationale systems: understanding the issues*, IEEE Expert 12(3), 1997 | <https://doi.org/10.1109/64.592267> | "How to produce rationales" |
| Nisbett77 | Nisbett, Wilson, *Telling more than we can know*, Psychological Review 84(3), 1977 | <https://doi.org/10.1037/0033-295X.84.3.231> | abstract, opening; rest skimmed |
| Wen19 | Wen, Nagy, Bavota, Lanza, *A large-scale empirical study on code-comment inconsistencies*, ICPC 2019 | <https://doi.org/10.1109/ICPC.2019.00019> | abstract, §IV.A, §IV.B in part |
| LaToza06 | LaToza, Venolia, DeLine, *Maintaining mental models: a study of developer work habits*, ICSE 2006 | <https://doi.org/10.1145/1134285.1134355> | §3.3, §6, Table 2 |
| Ko07 | Ko, DeLine, Venolia, *Information needs in collocated software development teams*, ICSE 2007 | <https://doi.org/10.1109/ICSE.2007.45> | §6.3, §7.1 prose; digits lost |
| Falessi13 | Falessi, Briand, Cantone, Capilla, Kruchten, *The value of design rationale information*, TOSEM 22(3), 2013 | <https://doi.org/10.1145/2491509.2491515> | abstract |
| Zannier07 | Zannier, Chiasson, Maurer, *A model of design decision making based on empirical results of interviews with software designers*, IST 49(6), 2007 | <https://doi.org/10.1016/j.infsof.2007.02.010> | snippet |
| MaipraditEMSE | Maipradit, Treude, Hata, Matsumoto, *Wait for it: identifying "On-Hold" self-admitted technical debt*, EMSE 25, 2020 | <https://doi.org/10.1007/s10664-020-09854-3>, <https://arxiv.org/abs/1901.09511> | §1, §3.4, §3.7, §5, §6 |
| MaipraditSCAM | Maipradit, Lin, Nagy, Bavota, Lanza, Hata, Matsumoto, *Automated identification of on-hold self-admitted technical debt*, SCAM 2020 | <https://doi.org/10.1109/SCAM51674.2020.00011>, <https://arxiv.org/abs/2009.13113> | §III–V |
| Zampetti18 | Zampetti, Serebrenik, Di Penta, *Was self-admitted technical debt removal a real removal?*, MSR 2018 | <https://doi.org/10.1145/3196398.3196423> | abstract |
| Kula18 | Kula, German, Ouni, Ishio, Inoue, *Do developers update their library dependencies?*, EMSE 23, 2018 | <https://doi.org/10.1007/s10664-017-9521-5>, <https://arxiv.org/abs/1709.04621> | abstract, §5, §6 |
| Jafari21 | Jafari, Costa, Abdalkareem, Shihab, Tsantalis, *Dependency smells in JavaScript projects*, TSE 48(10), 2022 (online 2021) | <https://doi.org/10.1109/TSE.2021.3106247>, <https://arxiv.org/abs/2010.14573> | abstract, Tables 3, 4, 7, §6 |
| Rahman16 | Rahman, Querel, Rigby, Adams, *Feature toggles: practitioner practices and a case study*, MSR 2016 | <https://doi.org/10.1145/2901739.2901745> | abstract, §4.2, §4.5, §5 |
| Piranha20 | Ramanathan, Clapp, Barik, Sridharan, *Piranha: reducing feature flag debt at Uber*, ICSE-SEIP 2020 | <https://doi.org/10.1145/3377813.3381350> | abstract, §1–3, §5, §6 in part |
| Ernst15 | Ernst, Bellomo, Ozkaya, Nord, Gorton, *Measure it? Manage it? Ignore it? Software practitioners and technical debt*, ESEC/FSE 2015 | <https://doi.org/10.1145/2786805.2786848> | §4–6.2 |
| Garlan95 | Garlan, Allen, Ockerbloom, *Architectural mismatch or why it's hard to build systems out of existing parts*, ICSE 1995 | <https://doi.org/10.1145/225014.225031> | abstract, §1, §5 item 1 |
| Lago05 | Lago, van Vliet, *Explicit assumptions enrich architectural models*, ICSE 2005 | <https://doi.org/10.1145/1062455.1062503> | snippet |
| Yang16, Yang18 | Yang, Liang, Avgeriou, *A survey on software architectural assumptions*, JSS 2016; *Assumptions and their management in software development: a systematic mapping study*, IST 94, 2018 | <https://doi.org/10.1016/j.jss.2015.12.016>, <https://doi.org/10.1016/j.infsof.2017.10.003> | snippets |
| Chesterton29 | Chesterton, *The Thing*, 1929, ch. IV "The Drift from Domesticity" | [transcription](https://gist.github.com/austintaylor/90c9b867ca949d7ffb748549a76422bb), cross-checked with Wikiquote | the passage |
| Hyrum | *Hyrum's Law* | <https://www.hyrumslaw.com> | FT |
| PerryWolf92 | Perry, Wolf, *Foundations for the study of software architecture*, SIGSOFT SEN 17(4), 1992 | <https://doi.org/10.1145/141874.141884>, [author copy](https://users.ece.utexas.edu/~perry/work/papers/swa-sen.pdf) | §2.3, §3.1, §3.2 (extracted with broken spacing, re-spaced) |
| deSilva12 | de Silva, Balasubramaniam, *Controlling software architecture erosion: a survey*, JSS 85(1), 2012 | <https://doi.org/10.1016/j.jss.2011.07.036>; read via [de Silva's thesis](https://discovery.ucl.ac.uk/10216681/1/LakshithadeSilvaPhDThesis.pdf) ch. 2 | thesis ch. 2 in part; paper not read |
| LiSMS22 | Li, Liang, Soliman, Avgeriou, *Understanding software architecture erosion: a systematic mapping study*, JSEP 34(3), 2022 | <https://doi.org/10.1002/smr.2423>, <https://arxiv.org/abs/2112.10934> | Tables 10, 11, §5.1.3, §6 |
| LiPract21 | Li, Liang, Soliman, Avgeriou, *Understanding architecture erosion: the practitioners' perceptive*, ICPC 2021 | <https://doi.org/10.1109/ICPC52881.2021.00037>, <https://arxiv.org/abs/2103.11392> | abstract, §IV.B, Table V |
| Feilkas09 | Feilkas, Ratiu, Jürgens, *The loss of architectural knowledge during system evolution: an industrial case study*, ICPC 2009 | <https://doi.org/10.1109/ICPC.2009.5090042> | abstract, §6, Table 5, §8 |
| Karsenty96 | Karsenty, *An empirical evaluation of design rationale documents*, CHI 1996 | <https://doi.org/10.1145/238386.238462> | §2–5 (archived proceedings page) |
| TofanSMS14 | Tofan, Galster, Avgeriou, Schuitema, *Past and future of software architectural decisions: a systematic mapping study*, IST 56(8), 2014 | <https://doi.org/10.1016/j.infsof.2014.03.009> | abstract, §4.1.1, §4.2, §5.1.2 (third-party copy) |
| Buchgeher23 | Buchgeher, Schöberl, Geist, Dorninger, Haindl, Weinreich, *Using architecture decision records in open source projects: an MSR study on GitHub*, IEEE Access 11, 2023 | <https://doi.org/10.1109/ACCESS.2023.3287654> | abstract, §IV, §V, §VIII |
| Ahmeti24 | Ahmeti, Linder, Groner, Wohlrab, *Architecture decision records in practice: an action research study*, ECSA 2024 | <https://doi.org/10.1007/978-3-031-70797-1_22> | abstract, §4–6 in part |
| git docs | git 2.56.1 documentation: `diff-options`, `gitdiffcore`, `git-log`, `git-blame`, `blame-options`, `rev-list-options`, `line-range-format`, `config/blame`, `technical/shallow` | <https://github.com/git/git/tree/v2.56.1/Documentation> | the passages on `-S`, `-G`, `--follow`, `-L`, `--diff-filter`, blame options, merge diffs, history simplification, shallow commits |
| GitHub docs | GitHub documentation: merge methods, squash and merge-commit settings, pull request merges, blame view, REST "List pull requests associated with a commit" | <https://github.com/github/docs>, <https://docs.github.com/en/rest/commits/commits> | Markdown sources of the first four; the REST page via fetch |
