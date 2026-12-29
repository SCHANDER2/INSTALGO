# Give each post a job

Build a contact sheet of opening frames and endings. For each piece record the POV, concrete reveal, first source, final source, dominant sound and why someone might send it to a particular person. Let a repeated visual motif identify a series when the creator wants it.

1. Group similar takes before assigning clips. Choose the take with readable action and a clean exit. In a group move, check the slowest person.
2. Reserve rare reactions for the strongest story. Treat repeated footage as a deliberate callback. A shared location alone does not make two edits duplicates.
3. Compare neighbours. If they share the same surprise, first frame or song cue, alter the story before changing fonts.
4. For each post run the mute test and the generic-caption test in [formats](formats.md). If the files cannot support the requested count, separate strong concepts from speculative ideas.

## Audit a plan

From the skill folder run `python scripts/insta.py audit assets/album.json`. The [example](../assets/album.json) shows the input contract. Each row needs unique id, pov, payoff, audio and ordered shots. Each shot has a source ID and duration in seconds. The optional overlays count is informational. Use working IDs without private links.

Read warnings as discussion points. The tool detects repeated opening and closing source IDs, matching wording, recurring audio and heavy source overlap. It cannot see semantic duplicates or tell whether a callback is funny. Invalid input exits 2, a valid report exits 0, or use `--strict` for exit 1 when editorial warnings appear.

For a timed render, give the editor precise selects including source, start, duration and intended focus. The audit file measures a slate of ideas and does not contain enough information to cut footage by itself.

If approved timelines are available, the companion editing skill can generate this audit input via its handoff script. It groups paths, so repeated uses of a long clip can still represent different actions. Review flagged pairs visually.
