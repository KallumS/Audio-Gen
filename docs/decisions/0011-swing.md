# 0011. Swing

Taken 2026-12-04, version 1.1. Stands.

## Context

Left open in 1.0. A drum machine's swing: every second sixteenth late.

## Decision

`swing`, 0 to 0.75 of a step, for the loop: the voices' clock, Insert and
listening's renders play an odd step that much late. A slider under the
lanes; kept in the history and the project.

Listening hears it: each tempo is scored with the swing (straight, or a
sixth to two thirds of a step) its hits fit best, a little in favour of
straight. Without it, a swing of a third of a step - a triplet feel -
reads as straight sixteenths half as fast again (110 BPM swung as 165
straight). Then the swing is the median lateness of the hits between the
eighths, if most agree.

## Consequences

- Swung 33% and 50% at 110 BPM: the tempo, the swing (within 3%) and
  every sixteenth on its step. The match is lower (about 75%) with hats on
  every sixteenth: 90 ms is little to read a hat's fade from.
