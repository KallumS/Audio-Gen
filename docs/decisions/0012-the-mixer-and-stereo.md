# 0012. A mixer for each lane, and stereo

Taken 2026-12-04, version 1.1. Stands.

## Context

Left open in 1.0: per-lane volume and pan; stereo.

## Decision

Each lane has a **volume** (-36 to +12 dB), a **pan** and a **width**. Pan
turns the far side down and leaves the near side at 1 (a balance, not a
-3 dB law), so a sound in the middle plays exactly as its equation. Width
gives the right speaker a noise of its own: at 0 the same noise both
sides, at 100% two unrelated ones (the sines stay where the pan puts
them). The voices, Insert Loop (now stereo) and the history all keep
them; they are the mixer's, so moving them doesn't mark a sound edited.
The hats, cymbal and shaker start 40% wide.

The audio listened to is kept as its middle and its side, so Play
Original plays it in stereo, and listening hears where each sound sits:
what is new at its hits, left against right, bin by bin (a kick ringing
in the middle doesn't pull a hat to the centre).

## Consequences

- Insert Sound stays mono: one sound, at its own pitch.
