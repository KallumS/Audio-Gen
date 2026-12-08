# 0003. A sound is an equation: a few sines with fades, and a band of noise

Taken 2026-12-04. Stands.

## Context

"Audio is a measure of time and amplitude ... we would need to work out a
way to convert audio files to a mathematical equation, so we can random
generate equations that will formulate new audio files." And: a .wav is a
list of amplitudes; any sound is a sum of sines (Fourier).

## Decision

A sound is

    f(t) = f0 (1 + g e^(-t/G));  φ(t) = 2π ∫ f dt
    y(t) = Σ a_k min(1, t/A_k) e^(-t/D_k) sin(r_k φ)   (up to eight)
         + n min(1, t/An) e^(-t/Dn) noise(centre, width)

- **A sum of sines**, as Fourier says: the pitch and its overtones as
  ratios to it.
- **Each sine fades on its own** (e^(-t/D)): every struck or plucked thing
  rings that way, its higher modes sooner.
- **One pitch that may fall** (g, G): a kick, a tom, a zap.
- **One band of noise**: what no handful of sines can be - a snare's wires,
  a hat, a clap. Its edges are exactly where it is half as loud, and it is
  as loud as a sine of its height.
- **Eight sines.** A few dozen numbers in all.

## Consequences

- Random numbers in this form are still drums and notes; edited by hand,
  each number means something a musician can hear (which overtone, how
  loud, how long it rings).
- Listening finds these numbers; it can't rebuild a sound exactly (what is
  left after eight sines and a band is lost). It says how close it came.
- The equation is written out in the window and said in words.

## Alternatives

**A Fourier transform kept whole** (every bin of every frame): rebuilds
any file exactly, but is as many numbers as the file has samples, and
random numbers in that form are noise. **Wavetables or samples**: not an
equation. **More terms (32, 64)**: closer to a recording, but no longer
something to read or edit by hand; left open.
