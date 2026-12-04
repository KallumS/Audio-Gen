# 0015. Listening, 1.1: steadier hits, sounds told apart

Taken 2026-12-04, version 1.1. Stands.

## Context

The 1.1 tests (a bassline, swing, pans, long recordings) found faults that
1.0's didn't reach.

## Decision

- **Hits from 20 ms**, not 5 (Kalibre's tempoOf does the same): a 55 Hz
  note's own cycle, longer than 5 ms, rose and fell 10 dB from step to
  step and read as hits. A hit is where the 20 ms from here is 4 dB over
  the 20 ms before, the most of the frames around it.
- **Sounds that agree are one** (beyond 1.0's rules): one instrument at
  two notes (0010), or any two whose first 30 ms are within 4 dB a band.
  A hat fitted once with its tones louder and once its noise is one hat.
- **A second high-pass stage in the pitch reader only under a lower
  tail**: a snare after a kick's ring needs it; a deep kick's own fall is
  bent by it.

Two more were tried and taken out again once the high-pass fix below had
made them unneeded (their sabotages changed nothing): dropping hits more
than 30% of a step off the grid, and choosing the noise's band by the
hump that carries the most energy.

## Consequences

- A kick and a bass struck together on the same steps are still heard as
  one sound: brightness and noisiness don't tell them apart. Left open.
