# After the verdict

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
