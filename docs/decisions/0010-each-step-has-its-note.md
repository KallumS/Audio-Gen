# 0010. Each step has its note

Taken 2026-12-04, version 1.1. Stands.

## Context

Left open in 1.0: "a pitch per step (a bassline's notes)".

## Decision

`PITCH`: a number of semitones for every step of every lane, against the
sound's own note, an octave either way. The voices play a step at
`2^(n/12)` of the sound's pitch; Insert and listening's renders the same.

- **Generate** walks a bass, a pluck, keys or a bell over the loop's minor
  pentatonic, never further than a fifth from its own note (a bass
  sometimes an octave), half its steps, from a stream of its own (90 +
  lane). Drums and pads stay on their note.
- **The window**: a row of the chosen lane's notes under the lanes. A
  click opens a menu of notes by name; the scroll wheel moves one a
  semitone. Each step's note is drawn as a short line high or low in it.
- **Listening**: a sound whose pitch doesn't fall and whose sines are
  louder than its noise is read at every step: each note an octave either
  way is scored by how much new energy lies where its sines would be,
  each sine weighted by its height; the best is the note. Tested on a
  six-note bassline: every note to the semitone. (Reading only the
  loudest sine was a semitone out at 55 Hz, where a semitone is 3 Hz;
  reading the highest strong one was fooled by other notes' harmonics.)
  The sound's step velocities are solved with its bands moved to that
  note.

## Consequences

- One instrument at several notes is one lane, not several: two pitched
  sounds with the same overtones, ringing alike, within an octave, are
  merged as one.
