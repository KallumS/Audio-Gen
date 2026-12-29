# 0019. What is heard plays as loud as it was

Taken 2026-12-29, version 1.4.1. Stands.

## Context

Some loops dropped on the window came back far too loud: of 159 made to
test, 49 by over 6 dB, one by 66 dB; a high ping followed by a kick, by 100 dB.
Two causes, both in fitting how hard each hit is (0007):

- A pitched sound is tried at every note an octave either way (0015). At another
  note its bands move, and its faint edges could be all of it that lay over a
  kick's; to make those edges as loud as the kick, it was turned up thousands of
  times.
- A sound misread as rising slowly (as when a louder one comes in under it) is
  faint in the first 30 ms the fit looks at. It was turned up to make up, and
  then rose to that.

## Decision

- A sound at another note is hit no harder than what is new in the band where
  it is then loudest, and those beside it.
  If that leaves no hit at all, it is fitted again without it: heard roughly
  is better than not heard.
- No sound stands higher than the audio did between its hits and the next.
- A gain over 2 goes in the heights of its parts: over 4, `snd_tidy` cut it at
  the next Undo or when the project opened, and the sound changed level.

Not simply a limit of 4 on the gain: that leaves a wrong fit loud (12 dB), and
a faint fit that needs a big gain (hats read as a tone) nearly silent.

## Consequences

- The same loops: none over 6 dB too loud, the worst 5.2. The worst of any
  tried, 8 dB. The match is better on average (61% to 64%, and 70% to 75%), as
  hits that weren't there are gone.
- 21 come back more than 6 dB too quiet, 12 before: some that were too loud, and
  still aren't fitted well.
- The slow rise is still misread; only its loudness is put right.
