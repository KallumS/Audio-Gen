# 0006. Sixteen lanes: a generative drum machine

Taken 2026-12-04. Stands.

## Context

The first version had four sounds. "Can it have 16 sounds/lanes so that it
acts like a generative drum machine?"

## Decision

Sixteen lanes, laid out as a drum machine's pads: kick, snare, closed hat,
open hat, clap, rim, three toms, cymbal, shaker, cowbell, bass, pluck or
keys, bell or pad, zap. On Any a lane makes its role (now and then
something near it). The kick and snare always play; every other lane rests
in some loops (`lane_chance`), about six lanes a loop. The closed hat
stops the open one (choke groups). MIDI notes 36-51 play the sixteen as
pads, or every note plays the chosen sound at pitch. A Mute per lane.

The window became the drum machine: sixteen rows of steps, each row's name
choosing its sound, whose wave and equation sit on the right.

## Consequences

- Listening can hear up to sixteen sounds; what it hears fills the first
  lanes.
- The memory map and the history's snapshots grew (2048 numbers a step).
