# 0020. A loop's number can be typed in

Taken 2026-12-31, version 1.5. Stands.

## Context

A loop is a number (0004), and the window shows it, but there was no way back
to a loop but Undo: the number was of no use. REAPER gives a JSFX window keys,
and no text field.

## Decision

**Loop Number…**, beside Generate, in the Loop menu and on N. The button itself
shows what is typed; digits, Backspace, Return and Esc are its own meanwhile, so
no digit chooses a sound and no letter plays. Tab, Cmd, a click elsewhere, or
any other message ends it. It is one step of the history, "Loop 2718".

What a lane keeps, and what Makes says, still count, as with Generate. The
message says so when they are in play, or the number would seem to be wrong.

In a window under 300 points high there's no room for one more row of buttons
(it pushed lane 2 off a 640x480 window at 200%): the button is left out, and
while typing, the number shows where Generate was.

## Consequences

- Only the loop Generate made comes back, not what was edited since.
- Swing and the mixer stay as they are: a number doesn't set them.
