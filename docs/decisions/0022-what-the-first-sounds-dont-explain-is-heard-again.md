# 0022. What the first sounds don't explain is heard again

Taken 2027-01-01, version 1.6. Stands.

## Context

The match in parts (0021) showed where listening fell short: full loops. 1.5
heard two or three sounds in a loop of sixteen lanes. Hits that land together
were fitted as one blurred sound, and a quiet or held sound under others was
never looked for.

## Decision

- Hits are told apart more finely (0.3 in `group_hits`, was 1.0).
- Then `listen_again`, once round the loop: what the sounds so far play is taken
  out of the audio, the loudest new thing left is fitted, and it stays only if
  the loop comes closer with it; until three in a row don't. Each sound is then
  fitted again with the others taken out; one that isn't needed, or is another
  again, goes; every hit is tried softer, harder, and not at all.
- Each try is scored by `again_score`, like `match_score` but from a picture kept
  of each sound, drawn by a quick renderer (`again_render`).
- A lane is placed left to right by the bands that are mostly its own.

Measured on 96 loops made by Generate and never used in the work, in REAPER's
EEL2: 3, 6 or 16 lanes, half of them roughened:

| Mean of 96 | 1.5 | 1.6 | Closer | Further |
| --- | --- | --- | --- | --- |
| Overall | 66% | 80% | 95 | 0 |
| Rhythm | 58% | 65% | 69 | 25 |
| Pitch (69 with one) | 40% | 51% | 46 | 17 |
| Tone | 58% | 75% | 85 | 7 |
| Stereo (95) | 60% | 67% | 63 | 23 |
| Sounds heard | 2.7 | 4.4 | | |
| Time taken | 0.6 s | 1.9 s, 4.5 s at most | | |

(Closer and further: by more than half a percent.)

## Consequences

- The score steers by the whole, so a part can lose while the whole gains:
  rhythm did in 25 of the 96, by 26 points at worst.
- Two sounds always struck together still mostly come back as one.
- Listening takes about three times as long; 85 seconds of audio, 10 s (was 6).
- The tests would have taken over an hour in Python: the scripts' pure functions
  now run as C made from them (`tests/eelc.py`), proved the same to the last bit.

Tried and left out: refusing any sound like one heard already (tone 77% to 73%
on the loops tuned on); starting from the coarser grouping when it scored better
(no difference).
