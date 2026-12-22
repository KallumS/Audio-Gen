# Review against Apple's Human Interface Guidelines: Foundations

Audio Gen's window checked against the Foundations, as Good Idea's and
Audio Drawer's were (their `apple-hig-review.md`), with the family's
choices ([0009](decisions/0009-apples-hig-in-a-jsfx-window.md)). A JSFX
draws every pixel itself, so each guideline is built, not switched on, and
`tests/test_ui.py` checks it on every state it draws: first open, each kind
of line chosen (the pitch, a sine, the noise), 32 steps, playing, a
tooltip, a warning, after listening, 125%, 150%, 200%, and windows of
800x600, 640x480, 1100x720 at 200%, 900x700 at 150% and 1600x1000 at 200%.

## Met

| Guideline | How |
| --- | --- |
| **Accessibility, Dark Mode: contrast** | Every line of text at least 7:1 on what is under it, measured in the test from the pixels behind each line: body `#DDE1E7`, secondary `#B0B6C0`, warnings `#FF9E96`, the ink `#14171C` on every button. Disabled labels `#8A919C`, which Apple exempts. |
| **Accessibility, Typography: larger text** | View > Text Size, 100% to 200%, and Cmd+= / Cmd+- / Cmd+0 (Ctrl on Windows). Saved with the project. Every size goes through `px()`. |
| **Typography: default size** | 13 points. |
| **Accessibility: control size and spacing** | Every control 28 points tall (every step too), 12 apart where they are buttons; a button never narrower than its label. |
| **Accessibility: the keyboard alone** | Tab and Shift+Tab round every control in the order drawn - every step included; Return or Space presses; Left and Right move a slider; Up and Down the equation's lines; [ and ] the lanes. The ring is the near-white `#F2F4F7`, never the yellow. |
| **Accessibility, Color: more than colour alone** | A chosen button is told by its yellow (the bar under its label went on 2026-12-22, by choice, 0016); a hit on a step is a filled bar whose height is its velocity, an empty step is an outline. |
| **Layout: nothing important at the bottom** | The message sits at the top, under the menu bar; the status line over the lanes. |
| **Layout: adapting to the window** | Buttons wrap. Below a width the chosen sound goes under the lanes; both scroll. Nothing runs off the window at any tested size (the test fails if it does). |
| **Accessibility: avoid time-boxed elements** | A message stays until Dismiss or a newer one. |
| **Feedback** | Controls change on hover and press; the step the loop is on is outlined; the wave is redrawn as you change a number, and heard at once. |
| **Playing sound** | Nothing plays by itself. Whenever anything plays, a Stop sits in the menu bar; Play Loop becomes Stop Loop; Esc stops. |
| **Writing** | Title-style capitals on buttons and menu items; "…" on Capture from Track…, which asks for more; hints and messages in sentence case with full stops; curly quotes; an em dash between phrases; each line of the equation said in words. Messages say what happened, then what to do. |
| **Menus** | The system's own (`gfx_showmenu`), shortcuts after a tab, greyed where they can't act, choices ticked. Cmd on a Mac, Ctrl elsewhere. |
| **Undo** | Every change is one named step ("Undo Change Fade"); a slider's drag is one step; Cmd+Z and Cmd+Shift+Z. |
| **Esc** | Lets go of the focus first, then stops what plays, then the message. |
| **Dark Mode** | Always dark: allowed for media apps, and the house scheme. |
| **Privacy** | Nothing is collected or sent. Audio listened to is not kept with the project: only the equations. |

## Not met, because a JSFX can't

- VoiceOver, Voice Control, Switch Control: a JSFX window is a picture to the system.
- Dynamic Type, Increase Contrast, Reduce Motion: cannot be read. Text Size and the 7:1 colours stand in.
- The system font: Arial everywhere.
- The window's title and smallest size are REAPER's.

## Not relevant

Materials, app icons, SF Symbols, images, spatial layout, immersive experiences.

## Unverified in REAPER

- Whether REAPER hands Cmd+= and Cmd+- to the window (View > Text Size does the same).
- How LICE draws "−", "φ", "∫" and "π" in Arial at 13 (the test's Liberation Sans has them).
- Where Insert in Project puts the item on the track.
