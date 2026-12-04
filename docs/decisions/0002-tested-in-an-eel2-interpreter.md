# 0002. Tested in Audio Drawer's EEL2 interpreter

Taken 2026-12-04. Stands.

## Context

The family tests everything and proves each test bites. Nothing in the
container runs EEL2; building ysfx (REAPER's EEL2, as Kalibre uses it) was
refused here, as it was for Audio Drawer.

## Decision

Audio Drawer's `tests/eel.py` and `tests/gfx_mock.py` (its 0002), with EQ
Drawer's additions (`slider()`, the slider shapes, a timeout in
`bite.sh`) and its `tools/case_check.py`, run first by `tools/test.sh`.

## Consequences

- The tests run the real files, unchanged. The interpreter's FFT is
  numpy's; its loops are fast enough (about 600,000 a second) to render
  real audio and listen to it in the tests, at 16 and 32 kHz.
- Not checked here: REAPER's compiler itself, LICE's drawing, the audio
  thread's timing. The user's first run in REAPER is that check.
