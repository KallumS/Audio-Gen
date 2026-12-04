# 0004. A loop is a number, its parts each from their own stream

Taken 2026-12-04. Stands.

## Context

Good Idea's 0002: an idea is a number; the same number gives the same idea,
and each part draws from its own stream so changing one leaves the others.

## Decision

`gen_loop(seed)`: the key from stream 1; each lane's sound from stream
10 + lane, its steps from 20 + lane, its rest from 60 + lane; Vary from
40 + lane. The dice are Park-Miller, exact in doubles. Generate picks a new
number; the loop shows it ("Loop 2718, in F minor").

## Consequences

- Keep works: a kept lane is left, and the others are exactly what the
  number makes anyway (tested).
- New draws go in new streams, never between old ones, or every saved
  number changes.
