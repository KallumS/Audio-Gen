# 0013. Listening to longer recordings

Taken 2026-12-04, version 1.1. Stands.

## Context

Left open in 1.0: more than 20 seconds.

## Decision

`options:maxmem` from 8 to 16 million slots (REAPER allows up to 32), so
the audio listened to can be 2^22 samples - 87 seconds at 48 kHz - with
its side as long. REAPER gives a JSFX its memory as it is touched, so a
project that listens to nothing pays nothing. Up to 1024 hits and 4096
steps are read; the match is worked out on the first 21 seconds. A
second bar that is the first again is folded: a long recording of one bar
comes back as that bar. A file longer than 87 seconds: its opening is
heard, and the message says so.

## Consequences

- The test interpreter allocates all 16 million at once (128 MB an
  instance); the tests are slower to start.
- Unverified in REAPER: maxmem of 16 million.

(Note, 1.1.1: maxmem of 16 million works in REAPER's own EEL2, as Kalibre
runs it.)
