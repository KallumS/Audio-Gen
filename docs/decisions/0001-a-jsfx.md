# 0001. A JSFX, as Audio Drawer

Taken 2026-12-04. Stands.

## Context

"I would like this generator to be a Reaper JSFX." The sound has to play
live, from MIDI and in time with the project, and be edited while it plays.

## Decision

A JSFX in five files: the effect and four imports (the equation, the
voices, listening, the window), as Audio Drawer is built. Its window is
drawn with `gfx_`, its settings that REAPER should automate are sliders
(Volume, Release, Loop with Project, MIDI Plays).

## Consequences

- Audio Drawer's harness, widgets and rules apply unchanged.
- A JSFX can't write files or open a file dialogue: audio comes in by
  dropping it on the window or capturing the track, and goes out by Insert
  in Project.
