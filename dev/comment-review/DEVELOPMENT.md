# Developing comment-review

> Stub: written from the skill and the commit that added it. Fill in what
> the runs taught.

## Where it came from

The skill was taken from the docs of a private repository, where it was
built in one session with one user. That repository's dependencies,
services, recipes and generated files were taken out: the inventory search
is a Python example to adapt, the checks and generated artifacts are
described by kind, and the calibration is that one user's decisions, as a
starting point.

## Testing a change

There is no script to run. A change is tested by a run:

1. Pick a service with grown code and a person at hand who knows why its
   code is as it is. `examples/greenhouse` works for a first try.
2. Have a fresh agent follow the skill, with only the skill's directory as
   instruction, and keep a log of where the skill was unclear, missing
   something or led it wrong.
3. Look at whether the inventory found every comment, whether each class
   is backed by something the agent read or ran, and whether the questions
   stood alone, one comment each.
4. Compare the answers with the calibration: a user who keeps overruling
   the same kind of recommendation points to a rule to change.

## Decisions so far

- **One comment per question**, with the questions asked in a fixed order:
  restatements, crutches, stale comments, then the keeps.
- **A crutch is coded away**, not reworded: a better name or the code
  change makes the comment unnecessary.
- **Chat digs further** before it answers; in the first session it turned up
  the best changes.
- **The calibration is one user's**: a starting point for recommendations,
  overruled by the user the skill works with.

## Open work

- No run since the skill was taken out of its first repository.
- The inventory search is given for Python only.
