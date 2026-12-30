# Architecture skills

Skills for agents that work on the architecture and quality of code: drawing
what a service does, comparing that with how its code is organised, and
judging what to change.

| Skill | What it does | Status |
|---|---|---|
| [functional-architecture-diagram](skills/functional-architecture-diagram/SKILL.md) | Draws a service as Functional Architecture Diagrams (functions, information flows, scenarios), records where the code and the functions differ, and tells a reader how to get refactoring candidates from a finished diagram. | beta |
| [clean-room-rebuild](skills/clean-room-rebuild/SKILL.md) | Rebuilds an overgrown feature from a spec of its intent, proven on samples: removes it, has a fresh agent build it again without seeing the old code, compares the two and lands the better design. | experimental |
| [comment-review](skills/comment-review/SKILL.md) | Reviews every comment in a service with the user, following a plan agreed first, and removes, rewords or codes away the ones that restate the code, prop up a workaround or have gone stale. | experimental |
| [change-coupling-review](skills/change-coupling-review/SKILL.md) | Mines the git history for files and modules that keep changing together and for hotspots, has the agent read the commits behind each row, and gives each a verdict: a copy, a hidden dependency, an unstable interface, a boundary in the wrong place, or nothing to do. Also counts how local past changes were: how many stayed in one file, one directory, one module. Run again after a restructuring, it says what became of the earlier candidates. | experimental |
| [module-dependency-review](skills/module-dependency-review/SKILL.md) | Extracts which module imports which (Rust, Python, TypeScript and Vue), compares that with the layers the team intends, judges every cycle and upward dependency by what it has cost, and names the check that keeps a rule in place. | experimental |
| [decision-recovery](skills/decision-recovery/SKILL.md) | Finds the design decisions a codebase is built on that nobody wrote down, recovers each one's reason from the history, grades how sure that reason is, and checks whether it still holds. | experimental |

## Status

Every skill says how far to trust it, as `metadata.status` in its
`SKILL.md`:

- **experimental**: new. Its steps and its output may still change, and what
  it finds needs checking by someone who knows the code before anyone acts
  on it.
- **beta**: used on real services more than once. Its steps are settled, and
  what is still rough is listed as open work in its development notes.
- **stable**: its results have held up in use over time. No skill is there
  yet.

## Installing

In Claude Code, as a plugin with all six skills:

    /plugin marketplace add hmvp/architecture-skills
    /plugin install architecture-skills@hmvp

The skills are then named `architecture-skills:<name>`. For another agent,
or for one skill only: a skill is the directory `skills/<name>/`, so copy or
link it to wherever your agent looks for skills. It holds everything it
needs and assumes nothing about where it is installed or which repository it
is used on.

What a skill needs on the machine:

| Skill | Needs |
|---|---|
| functional-architecture-diagram | Python 3; a headless Chromium for the screenshots (`npx playwright install chromium-headless-shell` gets one) |
| change-coupling-review, decision-recovery | Python 3 and git |
| module-dependency-review | Python 3 and git; the language's own tool where the skill names one (for Rust, `cargo-modules`) |
| clean-room-rebuild, comment-review | nothing of their own |

## Which skill when

- **To see what a service does**, before judging its code: the functional
  architecture diagram.
- **To find what to refactor**: the change coupling review first, since it
  reads what past changes cost. Then the module dependency review of the
  same scope, with the coupling run passed in (`--cochange`): it shows which
  dependencies changed together with their users.
- **Before changing something that looks odd**: decision recovery, for why
  it is the way it is and whether that still holds.
- **To act on one finding**: the clean-room rebuild for a feature that has
  overgrown, the comment review for comments. The comment review starts only
  when you ask for it by name.

The three reviews end at candidates and change no code. Ask for one in
plain words ("what changes together in this service?"), or by the skill's
name.

## Layout

- `skills/<name>/`: one skill, what an agent loads: `SKILL.md` plus the
  references, assets and scripts it names. Nothing else goes here.
- `examples/`: sample services the skills are tried on. `examples/greenhouse`
  is a small greenhouse climate service with the ordinary flaws of grown
  code.
- `dev/<name>/`: what you need to work on a skill and an agent using it does
  not: research notes and development notes.
- `.claude-plugin/`: what makes the repository installable as a plugin.
- `justfile`: checks to run before a commit (`just` lists them).

## Working on a skill

Read `dev/<name>/DEVELOPMENT.md` first: how to test a change, the decisions
taken so far and why, and the open work.

## Licence

MIT, see [LICENSE](LICENSE).
