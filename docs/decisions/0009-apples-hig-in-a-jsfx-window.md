# 0009. Apple's HIG and writing guidelines, as Audio Drawer builds them

Taken 2026-12-04. Stands.

## Context

"Please use the house colour scheme from my Good Idea repo and follow the
HIG guide." Audio Drawer's 0007 is the family's reading for a JSFX.

## Decision

Audio Drawer's rules unchanged ([`docs/apple-hig-review.md`](../apple-hig-review.md)):
7:1 text, Text Size, 28-point controls, the keyboard with a near-white
ring, an ink bar as well as the yellow, messages at the top until
dismissed, Stop whenever anything plays, the system's menus with Cmd or
Ctrl, Apple's writing. Two additions: every step is a control (Tab reaches
it, it is 28 tall); each line of the equation is said in words.

## Consequences

`tests/test_ui.py` checks it on every state and at every size it draws.
