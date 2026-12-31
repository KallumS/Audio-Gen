# 0021. The match in parts: rhythm, pitch, tone, stereo

Taken 2026-12-31, version 1.5. Stands.

## Context

One number, 24 bands in 40 ms frames, says how close a loop came and not where.
An unrelated loop gets about 60% of it.

## Decision

`match_parts`, after `match_score`, over the first ten seconds, against the loop
as it plays. Rhythm is how far the two curves of new sound overlap, less what
chance gives; pitch, which notes stand out, semitone by semitone; tone, the
balance of low and high over the whole; stereo, each band's place and width. A
part with nothing to compare isn't shown. The overall number is as it was.

Tested by changing one thing at a time in made loops, on REAPER's EEL2 (means of
8 loops, busy ones, all sixteen lanes at once):

| | Rhythm | Pitch | Tone | Stereo |
| --- | --- | --- | --- | --- |
| The same loop | 100% | 100% | 100% | 100% |
| A step late | 24% | 75% | 97% | 96% |
| A fourth up | 66% | 11% | 72% | 60% |
| Duller | 83% | 100% | 58% | 94% |
| Left and right swapped | 100% | 100% | 100% | 38% |
| Quieter | 100% | 100% | 100% | 100% |
| Another loop | 42% | 11% | 63% | 44% |

## Consequences

- They aren't wholly apart: moving the notes moves the rhythm and the stereo
  some, as sounds change band.
- The scores are kept with the loop in the history: Undo no longer leaves a
  match said of a loop that heard nothing.
- They go in the status line, not the message: a line more hid lane 16.
