# Comparing

## Measure

Measure both from the removal commit: what the removal took out is the old
feature, what the rebuild branch adds on top of it is the new one. Per file
and in total:

| | Old feature | Rebuild |
|---|---|---|
| Non-test lines | | |
| Test lines | | |
| Surface items (fields, types, extensions, rules) | | |
| Error cases, and what each does (fails, skips, silent) | | |
| Samples served (of those in the spec) | | |
| The benefit the feature was built for, measured (speed, size, safety) | | |
| Consumers' change (lines, or "out of scope: described in the spec") | | |
| Files outside the feature's own modules that the change touches | | |
| Special cases it adds to shared code | | |
| Rules of its own (naming, clash, error) | | |

- Count **non-test** lines for size, and report them as one measure among
  the others, not as the verdict. Tests usually grow in a rebuild, and more
  tests is not more complexity.
- Count lines the feature owns, including the parts of shared code that
  exist only for it (a special case in a shared builder, a check of its
  own); the diff against the removal commit does that by itself. Count a
  module of test fixtures as test, wherever it lives.
- Diff the **surface** directly where the system can print it (a schema, an
  OpenAPI document, `--help`); a printed surface that is byte-identical
  proves the spec reproduced the old feature, and therefore that the spec
  did not simplify it. A UI feature or a library prints nothing by itself:
  write a probe that dumps what the feature gives for every input it knows
  (every key and what it resolves to, every value it renders) on both
  sides, and diff the two dumps. Every difference is then either a choice
  the spec made or a defect on one side.
- A check that cannot be run where you work (no browser, no database with
  real data) is named in the verdict, with what stood in for it and what
  the real check needs.

## Judge

The rebuild wins when it serves at least the samples the old code served,
and is better in a way a reviewer can check: fewer places that know about
the feature, fewer special cases in shared code, fewer rules of its own, one
place per concern, or a surface the consumers find simpler. It may be
bigger: more lines with a clearer structure can win. Name what makes it
better, per row of the table; "cleaner" is not a reason.

When it does not win, look at the surface diff, not at the code:

- **No better**: the spec still asked for the old surface. Go back to step 3
  of the skill with the items that survived, and ask of each one which
  sample needs it.
- **Fewer samples served**: the spec cut into the intent. Go back to step 2
  and check the samples with the user.

Say in the verdict how independent the clean room was: what the agent's
starting context showed of the old or an earlier design, and whether it had
to read consumers that still call the old interface.

List every regression from the review: what the old feature did that the
rebuild does not, and what fixing it would take. A rebuild can win with
regressions; it cannot win with ones the verdict leaves out.

## Defects found on the way

A rebuild exposes defects in the old code: crashes on inputs the old code
never checked, cases the spec forced to be decided. List each with a
reproduction, from the running list kept since step 1. Fix one in the old
code only when the rebuild keeps the code it lives in; otherwise the fix is
reviewed once and deleted soon after.

## After the verdict

Not part of the skill's steps; notes for what usually follows.

**A pull request that replaces the feature.** The removal and the rebuild
with its fixups, squashed or as two commits, in one change. Best when the
rebuild is clearly better and the old surface goes entirely. The
out-of-scope places follow in their own change; say which of them are
broken in between.

**Moving the old code over in small commits**, when the feature is large or
widely used and a reviewer must follow each step:

1. **Order**: defect fixes and behaviour changes the new design keeps first,
   one per commit; then the structure change; then the surface change,
   with the consumers' change as the spec's scope decided.
2. **Behaviour apart from structure.** A structure commit changes no output;
   prove it with the printed surface and the tests. A behaviour commit says
   in its message what a consumer sees differently.
3. **No churn.** Before writing the series, check each commit against the
   end state: a commit whose code a later commit removes or rewrites (a
   typing rule the surface change drops, a helper the structure change
   replaces) is left out, and the part of it that survives moves to the
   commit that keeps it.
4. **Limit to real improvements.** Match the rebuild where it is better;
   leave the old code where the rebuild is only different.
5. **The last commit lands on the rebuild.** The tree after the series is
   the rebuild's tree, apart from the changes the user decided to keep from
   the old code; diff the two to prove it.
