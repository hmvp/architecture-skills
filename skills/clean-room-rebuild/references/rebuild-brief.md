# The rebuild brief

The clean-room agent knows only the brief, the spec and the branch it gets.
Give it a fresh context (a new agent, not a fork of yours: a fork carries
what you read of the old code) and its own worktree on the removal branch.

A fresh agent is not an empty one. Depending on the tool that runs it, it
starts with the project's instructions, notes kept from earlier sessions,
and a snapshot of the repository's state: the current branch and recent
commit subjects. Any of these can name the old design, and some are fixed
when the session begins, so editing them later does not change what a new
agent gets. Before step 7, look at what a fresh agent would be shown. Use
an agent that starts without such notes where the tool has one, and a
checkout whose branch and commits say nothing of the design: the branch
without history from step 6. A build directory shared with the old code, a
generated file that lists the old modules and another copy of the repository
on the same machine are old refs too. What
you cannot keep out, ask the agent to list, and report in the comparison as
a limit on how independent the rebuild is.

## What to fill in

- `<spec>`: the clean-room copy of the intent spec.
- `<branch>`: the removal branch; `<worktree>`: a new directory for it.
- `<old refs>`: every branch, commit and path that holds the old code or
  the old surface: the commits before the removal, other worktrees,
  packaged copies, and the out-of-scope places the removal listed (a
  producer or generated file that still holds the old input, a consumer
  the rebuild need not satisfy). Name them as places to leave unread,
  without saying what they held.
- `<consumers to satisfy>`: the consumers whose calls the rebuild must make
  work again, and the failing checks the removal recorded for them. The
  agent reads these; the clean room then covers the internals only.
- `<checks>`: the command that must pass, how to run one test, and what the
  build needs in this environment.
- `<in scope>`: the packages and paths the spec's scope puts in, with how
  each lands (same branch or not).
- `<out of scope>`: the areas the scope leaves out or defers.

## Brief

> Build the feature the spec below describes, in the repository at
> `<worktree>` on a new branch from `<branch>`. Change only `<in scope>`.
> Leave `<out of scope>` untouched, and report what each of those would
> need. `<consumers to satisfy>` must compile and pass again as they are.
> The spec is the only description of the feature you get.
>
> Work in a clean room: read the code on your branch and the spec, and leave
> `<old refs>` and the repository's history unread. When the spec does not
> say what to do, decide from its intent, its samples and the code around
> it, and write the decision down as a gap.
>
> First commit: the feature as the spec says, with a test per example in the
> spec, for every sample, `<checks>` green. Then report, before building
> anything more:
>
> 1. **Gaps**: every point the spec left open, what you decided, and why.
> 2. **Deviations**: where you would rather depart from the spec to make the
>    code simpler, clearer or more consistent with the code around it; per
>    deviation what changes for the consumer and what the code gains.
> 3. **How I worked**: what you read, in order, and what in the spec was
>    unclear or fought you. Say what your starting context showed you about
>    the feature before you read anything, and whether you read anything
>    outside the clean room.
>
> Name things after the rule they follow, never after one of the samples in
> the spec.
>
> `<spec>`

## After the report

- You decide the gaps and deviations; a visible one goes to the user
  first. What is accepted is built as a
  **separate fixup** on the first commit, so each one can be judged against
  the spec version.
- Review comments go to the same agent, by message, as further fixups.
- Check "How I worked" for any read of the old code, and for what the
  starting context showed. One read voids the clean room for what it
  touched; say so in the comparison.
