# 0008. Listening counts only what is new since a hit

Taken 2026-12-04. Stands.

## Context

The first loops came back wrong: a hat "found" the kick's 50 Hz tail as
its pitch; a snare's pitch fall was the kick's ringing; brightness put
hats with snares.

## Decision

Everything a hit is judged by is what is new since it: the spectrum less
the power just before (spread a bin or two either side, for a falling
tail), its brightness, its start (a quarter of the way from what sounded
before to its loudest), its pitch's band (where the second half settles).
Sounds whose equations then agree are one sound, fitted from the hit with
the most room.

## Consequences

- Three-sound loops match 85-95%; tempos to 0.1 BPM.
