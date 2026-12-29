---
name: comment-review
description: Review every comment in a service with the user and remove, reword or code away the ones that restate the code, prop up a workaround or have gone stale.
disable-model-invocation: true
metadata:
  status: experimental
---

# Comment review

Go through every comment in a scope (usually one service), decide per comment
whether it earns its place, and change it with the user, asking per comment
or per group as agreed in a plan. A comment earns its place by saying **why**: what the code cannot say. The
interesting finds are rarely the restatements; they are the **crutches**, where
the comment explains around code that should change, and the **stale** ones,
whose reason no longer holds.

Commands run from the service directory. Review the working tree as it is.
Changes go on a new branch from the commit it is on; when files in scope have
uncommitted changes, say so in the plan and ask where the changes should go.
Commit only when the user asks.

## Steps

### 1. Inventory

List the files in scope first (`git ls-files`, which also shows the hidden
ones): the source, tests and scripts, and the files that build and configure
the service (manifests, recipes, container and chart files, shaders). Leave
out generated and lock files. Then list every comment, trailing ones
included, with one search per kind of file that leaves out tool pragmas (lint,
type checker and formatter directives). For Python, with the source in `src`
and the tests in `tests`:

    rg -n -A2 --pcre2 '(^|\s)#(?![!:])(?! (type|pyrefly|noqa|fmt|ruff))' --type py src tests

For Rust, list the `//` line comments; doc comments (`///`, `//!`) are
docstrings and stay out of scope:

    rg -n -A2 --pcre2 '(^|\s)//(?![/!])' --type rust src

Adapt the comment marker, the pragma list and the paths to each kind of file.
Docstrings and doc comments stay out of scope in every language; one you find
to be false goes in the summary, as a note. Adjacent comment lines are one
comment: count, classify and ask per comment. Done when every file in scope
was searched and every comment line belongs to a comment in the list.

### 2. Investigate each comment

Read the repository's own rules for comments first (a code style document, a
section in the contributing guide): a rule there turns a judgement into a
fact you can point to. Then, per comment, read the code and the comments
around it and answer three questions. Done for a comment when all three have
an answer backed by something you read or ran.

- **Is it true?** Check each claim the comment makes against the code and its
  consumers: grep the dependency it blames (is it still in the dependency
  manifest?), the service it names (does it still exist?), the reader it
  protects (who reads this field now?). Test a claim about a library by
  running a three-line snippet, or where that takes a build, by reading the
  library's source at the locked version. Look outside the service for what
  the comment names: the repository's recipes, its CI, the other services.
  The same comment in a sibling service is a reason copied in; check it
  holds here. Comments go stale most often when a dependency or a service
  they name is removed.
- **What does it explain around?** Duplicated branches, unnamed positional
  arguments, a magic number, a hand-kept ignore list, a reshape the library
  can already do, an unused function. Name the code change that would
  make the comment unnecessary.
- **What would a reader lose without it?** A why that lives nowhere else
  (a hardware quirk, a protocol limit, a physical constant, why a setting
  has the value it has) stays.

### 3. Classify

- **Restatement**: says what the next line says, what a docstring or comment
  elsewhere already says, or how the code came to be. Delete it.
- **Crutch**: explains around a smell. Propose the code change; the comment goes
  with it. Prefer a better name over a comment (a test named after what it
  verifies, a parameter named after what it holds).
- **Stale**: its reason no longer holds. Delete it, and propose removing the
  workaround it justified when that is now dead too. When only a part is
  false, reword it to the fact you verified and keep the rest.
- **Why**: keep it. Reword only a typo, a garbled sentence, a detail shown
  false, or a long trailing comment that belongs above its statement.

Done when every comment has one class.

### 4. Summarize and agree the plan

Before the first question, give the user a summary: per file, the comments in
each class with their line numbers, and a proposed handling per class:

- **Per comment**: one question each; the default for crutches and stale
  comments, since each brings its own code change.
- **Grouped**: one question for a set that takes the same change, such as the
  restatements in one file.
- **Blanket**: handled without a question, such as the keeps the Calibration
  below lists.

Propose the order of the questions too: restatements first, then crutches,
stale comments, and the keeps last, unless the service calls for another.
Done when the user has agreed to the plan or changed it.

### 5. Ask

Use the question tool, in the order the plan sets.

- **One question per comment or group**, as the plan sets; at most four
  questions per call.
- **One change per question**: a follow-up change, such as a rename, gets its
  own question.
- **The question stands alone**: the comment's text, its file and line, and in
  one sentence why you classify it so.
- **The preview is a real diff of this question's change alone**: copy the
  file to a scratch directory, apply only this question's change to the copy
  (formatted as the service's formatter would), and run
  `diff -U6 --label a/<path> --label b/<path> <file> <copy>` with the
  repo-relative path. Paste the output unchanged, header lines included,
  inside a ```` ```diff ```` fence: the preview box renders markdown, and the
  fence keeps the `-` lines and the colour. A copy per question keeps another
  question's change out of the hunk. When the question's own changed lines
  number more than ten or sit in more than two hunks, describe the change
  instead and show the new code.
- **A code change is checked before it is asked**: run the service's checks on
  a scratch copy of the service with the change applied. When they cannot
  run there, say in the question that the change is unchecked.
- **A question that builds on another's answer waits for it**: put it in a
  later call, the other one first, and write it from the answer given.
- **Options**: Keep; your proposed change, labelled by what it does (Remove,
  Reword, Rename `x`); Chat. For a why you keep as it is, the second option
  is Remove.

On **Chat**, dig further before answering. First check the comment's claim,
by reading or running it; then read the consumers and look at what the
comment's neighbours depend on. Come back with what you found
and two or three options with a recommendation. A Chat answer turned up the
best changes in the session this skill came from.

Done when every comment in the inventory has an answer or is handled as the
plan sets.

### 6. Apply and recheck

Once a file's questions are answered, apply the accepted changes to the file
with edits, and what a Chat answer settled on. The scratch copies are for
previews only.

After a batch, reread the deletions: a deleted comment can leave a misleading
name behind (a parameter named after inputs that now also gets outputs), and
the honest fix is then the rename.

A change that reaches generated artifacts or other services (a crutch's fix
that changes an API specification, say) goes in a commit of its own, after
the comment commit.

Done when every accepted change is applied and every deletion reread.

### 7. Verify

Done when all of these hold:

- the service's checks pass (tests, lint, types and formatting), also for
  scripts outside the source and test directories;
- generated artifacts (API specifications, generated code or definitions) are
  regenerated and either unchanged or their change is explained to the user;
- a documentation check that fails because the code changed (a fingerprint,
  a snapshot) is updated only after checking the document still describes the
  code.

## Calibration

How the user this skill was built with decided, as a starting point for your
recommendations; follow the user you work with where they decide otherwise:

- **Kept**: section labels and test banners, even where a name prefix repeats
  them; TODOs, whose conditions are for the domain owner to change; commented-out
  reference code; scenario comments in tests.
- **Removed**: step narration, template leftovers, reasons that name a removed
  dependency or service, a claim shown false.
- **Preferred**: facts you verified over a reason you inferred. Reword a TODO
  or a reason only with a condition you can point to in code.
