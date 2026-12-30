# Locality rows: where one file's changes reach

Read this when the request asks where a file's changes reach, or how far
the changes to one part go. The figures of step 7 answer "how local were
the changes"; these rows answer it for single files. They seldom find what
the pairs have not, so they are judged on request only.

`rows --locality` adds the first ten files of each run's locality table to
the listing, as `L1` ..., each with its newest commits that reached beyond
and what they reached. A row that says "most of its reach is the tie of
`G9`" is one row with `G9`: note its file beside that row, as a place where
the tie shows. `(is H2)` says the file is that hotspot.

Judge the rows whose reach no pair or cluster names. The highest
`recent` first, five per run at most; the rest are reported as not
judged. The listing gives a row's newest commits that reached beyond,
each with what it reached. Sort them by what was reached and why; where
the subjects do not say why, read the hunks of two commits on both
sides (`git show <commit> -- <file> <what it reached>`). For a row
marked `(is H2)`, start from the reasons you sorted for that hotspot:
where they explain the reach, the row is one row with `H2` and gets no
second verdict. Else the first line that holds:

| The commits show | Verdict |
|---|---|
| the reach comes with commits marked `[broad]`, in a run where the mark counts (step 5) | `common cause`, or `noise` for sweeps; nothing more to read |
| the others changed because what this file offers changed | `unstable interface` |
| this file changed because a thing was added that it lists or sets up | `registry` or `wiring`, as in steps 5 and 6 |
| this file changed because something it uses changed | `follows others` |
| each reach has its own reason, in another part of the file | `several reasons` |
| one file or group takes most of the reach after all | judge that pair by step 5 |

A row that becomes a candidate gets its answer to "What tells you?", as
in step 5.

Done when every locality row has a verdict, is noted beside the row that
names its tie, or is reported as not judged. In the ranking of step 9 a
locality row goes in the list of the table its verdict came from, with its
`recent` as the number.
