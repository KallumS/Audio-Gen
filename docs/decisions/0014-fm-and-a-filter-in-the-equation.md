# 0014. FM and a filter in the equation, still closed form

Taken 2026-12-04, version 1.1. Stands.

## Context

Left open in 1.0: "FM or filters in the equation".

## Decision

Both as terms of the same closed form, so the voices and the window still
agree exactly:

- **FM**: every sine's phase pushed by `β(t) sin(m φ)`, `β = I
  e^(-t/Dβ)` (Chowning's FM, with its index fading). The index is held
  where its sidebands would pass half the sample rate. Tested against
  Bessel's functions: the first and second sidebands stand to the
  carrier as J1(2)/J0(2) and J2(2)/J1(2).
- **A low-pass**: each sine (and the noise, at its centre) turned down by
  a two-pole low-pass's gain at its frequency, `1 / sqrt((1 - x^2)^2 +
  (x/Q)^2)`, the cutoff sweeping down from `2^E` times itself over `De`.
  It is the filter's magnitude only, which is what is heard of it on
  sines; its phase, which would need the sound worked out step by step,
  is left out.

Generate gives them where their real makers do, from a stream of their
own (80 + lane): a bass an acid filter, a pluck or pad a softening one,
keys an FM electric piano (1 : 1), a bell an FM bell (1 : 3.5), a zap a
growl; never the drums. Add FM and Add Filter put them on any sound.

## Consequences

- Loops made from 1.0's numbers are the same but for these lanes.
- Listening doesn't fit FM or a filter: what it hears is written as
  plain sines, which a filter's effect on sines already is.
