# 0007. Steps found by fitting the loop's equation, not by hits alone

Taken 2026-12-04. Stands.

## Context

A loop is `Σ v_i S_c(t - t_i)`. Finding hits by loudness alone misses a
hat under a kick's tail and can't split a kick and a hat on the same beat.

## Decision

After each sound is fitted, every step's new sound (its spectrum just
after, less just before, in 24 bands) is solved as a sum of each sound's
first 30 ms times how hard it was hit, by non-negative least squares.
Bands count only where some sound has a hundredth of its loudest.

## Consequences

- Hats on every eighth come back, under kicks and snares (tested at three
  tempos).
- A sound that is never heard alone can't be fitted, and so can't be found
  this way.

## Alternatives

**Subtracting each fitted sound and fitting again** (analysis by
synthesis): tried; a poor first fit fed garbage into the next and it was
slow. Dropped for counting only what is new since each hit.
