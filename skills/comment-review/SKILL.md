---
name: comment-review
description: Review every comment in a service, one at a time, and remove, reword or code away the ones that restate the code, prop up a workaround or have gone stale.
disable-model-invocation: true
---

# Comment review

Go through every comment in a scope (usually one service), decide per comment
whether it earns its place, and change it with the user one comment at a time.
A comment earns its place by saying **why**: what the code cannot say. The
interesting finds are rarely the restatements; they are the **crutches**, where
the comment explains around code that should change, and the **stale** ones,
whose reason no longer holds.

Commands run from the service directory. Changes go on a new branch from the
default branch; commit only when the user asks.

## Steps

### 1. Inventory

List every comment in scope, trailing ones included, with one search that
leaves out tool pragmas (lint, type checker and formatter directives). For
Python, with the source in `src` and the tests in `tests`:

    rg -n -A2 --pcre2 '(^|\s)#(?![!:])(?! (type|pyrefly|noqa|fmt|ruff))' --type py src tests

Adapt the comment marker, the pragma list and the paths to the language and
the service. Cover the source, tests and scripts. Done when every comment line
is in the list.

### 2. Investigate each comment

Read the code around the comment, then answer three questions. Done for a
comment when all three have an answer backed by something you read or ran.

- **Is it true?** Check each claim the comment makes against the code and its
  consumers: grep the dependency it blames (is it still in the dependency
  manifest?), the service it names (does it still exist?), the reader it
  protects (who reads this field now?). Test a claim about a library by
  running a three-line snippet. Comments go stale most often when a
  dependency or a service they name is removed.
- **What does it explain around?** Duplicated branches, unnamed positional
  arguments, a magic number, a hand-kept ignore list, a reshape the library
  can already do, an unused function. Name the code change that would
  make the comment unnecessary.
- **What would a reader lose without it?** A why that lives nowhere else
  (a hardware quirk, a protocol limit, a physical constant, why a setting
  has the value it has) stays.

### 3. Classify

- **Restatement**: says what the next line says. Delete it.
- **Crutch**: explains around a smell. Propose the code change; the comment goes
  with it. Prefer a better name over a comment (a test named after what it
  verifies, a parameter named after what it holds).
- **Stale**: its reason no longer holds. Delete it, and propose removing the
  workaround it justified when that is now dead too.
- **Why**: keep it. Reword only a typo, a garbled sentence or a long trailing
  comment that belongs above its statement.

Done when every comment has one class.

### 4. Ask, one comment per question

Use the question tool. Order: restatements first, then crutches, stale
comments, and the keeps last.

- **One comment per question**, even when several look alike; at most four
  questions per call.
- **The question stands alone**: the comment's text, its file and line, and in
  one sentence why you classify it so.
- **The preview is a unified diff** with the repo-relative path, real line
  numbers and about six lines of context on each side. Describe instead of
  diffing when a change spans more than ten lines or several places.
- **Options**: Keep; your proposed change, labelled by what it does (Remove,
  Reword, Rename `x`); Chat. For a why you keep as it is, the second option
  is Remove.

On **Chat**, dig further before answering: read the consumers, run the claim,
look at what the comment's neighbours depend on. Come back with what you found
and two or three options with a recommendation. A Chat answer turned up the
best changes in the session this skill came from.

Done when every comment in the inventory has an answer.

### 5. Apply and recheck

Apply each accepted change with an edit right after the answer. After a batch,
reread the deletions: a deleted comment can leave a misleading name behind
(a parameter named after inputs that now also gets outputs), and
the honest fix is then the rename.

Done when every accepted change is applied and every deletion reread.

### 6. Verify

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
