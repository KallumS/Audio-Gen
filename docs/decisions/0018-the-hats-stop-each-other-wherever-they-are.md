# 0018. The hats stop each other, wherever they are

Taken 2026-12-29, version 1.4.1. Stands. Changes how 0006's choke group is found.

## Context

Lanes 3 and 4 were a choke group by number, since Generate puts the closed and
open hats there. Listening fills the lanes in the order it hears, so a bell and
a snare could land in them and cut each other off; so could anything chosen for
those lanes in Makes. And hats heard into other lanes didn't stop each other.

## Decision

What a sound is decides, not its lane: a closed hat and an open hat stop each
other in any lanes, and nothing else does. Every sound already has its kind,
from Generate or from listening's `guess_kind`. The table of groups is gone.

## Consequences

- Nothing new is saved: projects from any version, and Undo, follow it at once.
- Generate's own kit plays as before: its only hats are in lanes 3 and 4.
- Two closed hats ring together, also in lanes 3 and 4.
- A heard sound named a hat by mistake is stopped as one.
