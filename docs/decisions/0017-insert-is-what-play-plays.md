# 0017. Insert puts in the project what Play plays

Taken 2026-12-29, version 1.4.1. Stands.

## Context

Another service's review found Insert Loop differing from Play Loop in two
ways: it left out the Volume slider, so at its -10 dB the item was 10 dB
louder than what had been played; and when an open and a closed hat landed on
the same step, both rang on, where the voices stop the first (the lanes start
in order, and a hat in a later lane stops the other in an earlier one).

## Decision

What was heard is right, and Insert follows it. Insert Loop and Insert Sound
are turned to the Volume slider as it stands. On one step, the hat in
the later lane stops the other at once (over 5 ms) in the render too, and
steps left in an empty lane stop nothing. The match after listening uses the
same render, so it too is of what plays.

## Consequences

- An item inserted now is 10 dB quieter than 1.4's at the default Volume. Items
  already in a project are audio, and stay as they were.
- Insert Sound still leaves out the lane's own volume and pan (0012).
- A step can start one sample later live than in the render: the voices'
  clock adds up as it goes. The test allows for it.
