# 0005. Every kind is calculated from how such a sound is made

Taken 2026-12-04. Stands.

## Context

Good Idea's 0003 ("calculated from the maths of music") and Audio Drawer's
0005 (a calculated library). "My DAW Kalibre may have devices that can
help": Instrument Creator (a Kalibre device) models instruments from their
physics, with its tables in `docs/PARTS-AND-MATERIALS.md`.

## Decision

The dice only ever choose among what physics or a classic machine gives:
a drum skin's modes are Bessel zeros (1, 1.593, 2.136, 2.295, 2.653 times
the first); a church bell's partials (0.5, 1, 1.183, 1.506, 2, 2.514,
2.662, 3.011); a free bar's (1, 2.756, 5.404, 8.933); a marimba's tuned
bar (1, 4, 10); a tine's second mode (6.267); Hammond's drawbars; the
808's cowbell (540 and 800 Hz) and hats; a plucked string's harmonics,
higher ones shorter, every m-th missing for a pluck at 1/m. Bars and bells
ring as their material does: Instrument Creator's law, `T60 = 1 / (1/t_max
+ f η(f) / 2.2)`, with its table's η, q and t_max for steel, brass, bronze,
aluminium, glass, crystal, rosewood, bamboo, marble and handpan steel.
Every pitched sound is a note of the loop's minor pentatonic.

## Consequences

- Tested against the formulas themselves, not only "sounds plausible".
