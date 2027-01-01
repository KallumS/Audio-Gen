# Audio Gen

A JSFX for REAPER: a generative drum machine whose sixteen sounds are
equations - sines that rise, ring and fall in pitch, and a band of noise -
on a pattern of steps. Generate makes a loop from a number; every number of
every equation can be edited; audio dropped on the window is listened to
and turned into the equations that come closest. **The user is a musician,
not a programmer - explain in those terms, with numbers you've measured.**

Built in the house style of Good Idea (KallumS/Good-Idea) and its sister
repos, closest to Audio Drawer (KallumS/Audio-Drawer), whose test harness,
widgets and window rules it took: the colours, Apple's HIG as they read it,
decision records, session logs, tests that are proved to bite, a ReaPack
index pinned to commits. When in doubt, do what Audio Drawer does.

## Shape of it

| | |
| --- | --- |
| `effects/Audio Gen.jsfx` | The effect: sliders (Volume, Release, Loop with Project, MIDI Plays), `@init`, `@block`, `@sample` (stereo: `vo_l`, `vo_r`), `@gfx`, `@serialize` (version 2; reads 1.0's). Joins the four below. |
| `effects/ag_eq.jsfx-inc` | The equation: the memory map, a sound's fields, the dice (Park-Miller), the kinds (`gen_*`), the lanes (`lane_role`, `lane_chance`), the pattern (`gen_bar`, Euclid), `gen_loop`, Vary, the history, the closed form (`eq_tonal`, `noise_coefs`, `snd_render_add`), the equation as text (`eq_text`). **No `gfx_`, no `spl`.** |
| `effects/ag_voice.jsfx-inc` | The voices: 24, the equation worked out sample by sample; MIDI (pads or the chosen sound), the loop's clock, choke groups, mute, capture. **No `gfx_`; calls nothing the window calls.** |
| `effects/ag_listen.jsfx-inc` | Listening: hits, the grid, grouping, the fit (`fit_sound`, `fit_glide`, `find_peaks`, `fit_line`), merging the same sound, least-squares steps (`step_hits`), `render_loop`, `match_score`, `match_parts` (0021). **No `gfx_`, no `spl`.** |
| `effects/ag_ui.jsfx-inc` | The window: colours, `px()`, `button`, `ui_slider`, menus, keys, the lanes and steps, the wave, the equation's lines and sliders, the message, import and capture, Insert in Project. |
| `tests/eel.py`, `tests/gfx_mock.py` | The EEL2 interpreter and `@gfx` mock, from Audio Drawer and EQ Drawer (0002). |
| `tests/check.py` | `ok`, `eq`, `near`, `ratio`, `done`; `load`, `call`, `snd`, `set_snd`, `pattern`, `set_pattern`, `put_orig`, `render`. |
| `tools/test.sh` | The case check, then every suite, all at once; ends with 1 if any fails, crashes or is missing. |
| `.github/workflows/check.yml` | GitHub runs `tools/test.sh` on every pull request and every push to `main`. |
| `tools/case_check.py` | EQ Drawer's: names that differ only in case (EEL2 ignores case). |
| `tools/bite.sh` | Breaks the code on purpose in a copy and runs a suite. |
| `tools/shot.py` | The README's screenshots, at 200%. |
| `tools/backup.py` | The chat as an `.odt` in `docs/`. |

An import carries only `@init`. REAPER runs the imports' `@init` before
the main file's, in import order: ag_eq, ag_voice, ag_listen, ag_ui.

## EEL2, as REAPER reads it

Audio Drawer's list holds (its CLAUDE.md, "EEL2, as REAPER reads it").
The ones that bit here:

- **Names ignore case.** `g` and `G`, `a` and `A`, `n` and `N`, `W` and
  `w`, `P` and `p`, `TW` and `tw()`, `hold` and `HOLD` were one name each
  in the first drafts. `tools/case_check.py` finds them; `tools/test.sh`
  runs it first. Globals are long names; a sine's field width is `TERMW`.
- **`while (cond) ( body );`** - the body needs brackets, or `while (c)
  x += 1;` is a do-while of `c` (an endless loop).
- **A function must be defined before it is called**: `mat_dec` before the
  generators that use it, `render_loop` before `listen`, the menus before
  `do_action`. **Nor can it call itself**: WDL adds a function once it is
  compiled, so a call from its own body is "'name' undefined". 1.1's
  `do_action` did, for `[`, `]` and Makes, and 1.1 didn't load in REAPER
  (Kalibre found it with REAPER's own EEL2); 1.1.1 works out the action
  those choose first, then does it. The interpreter refuses it now.
- **`@gfx` and `@sample` run on different threads**, and a function's
  parameters and locals are shared storage. The voices have their own copy
  of the noise filter's design and of a sound's length (`vx_len`) rather
  than calling ag_eq's; the window and the voices share only the sounds,
  the pattern, `steps`, `cur`, `MUTE` and the `aud_` requests.
- `str_setlen` isn't in the interpreter; nothing here needs it.
- No exponents in numbers (`10^-12`, never `1e-12`).

## The memory map (`eq_setup`)

| | | |
| --- | --- | --- |
| `SND` | 0 | sixteen sounds, `SNDW` (64) fields each |
| `PAT` | 1024 | the pattern: `STEPMAX` (32) velocities a sound |
| `WANT`, `KEEP`, `MUTE`, (16 spare), `EQLT`, `LVOL`, `LPAN`, `LWID` | 1600.. | 16 each |
| `PITCH` | 2048 | each step's note, semitones: 512 |
| `VOX` | 135168 | 24 voices of 48, then `LANEG` (each lane's gains, a block's) and `EVQ` (a block's MIDI, 200 messages of 4) |
| `HITS` (1024), `PEAKS` (+ clusters), `FTAB` | 137216.. | listening's tables |
| `FFTA`, `FFTB` | 196608, 262144 | on 65536 boundaries |
| `MAG`, `MAG2`, `TRACK`, `ENV`, `DISP`, `PREP`, `MAGN` | 327680.. | |
| `TMP` | 1048576 | reading a file |
| `REN` | 2097152 | renders (2^21: a stereo loop, twice round) |
| `HIST` | 4194304 | 64 snapshots of 4096, then `BEFORE`: the loop as it was before listening |
| `UIMEM` | 7864320 | the window's: `CTL`, `CTLP`, `MENUACT` |
| `ORIG`, `SIDE` | 8388608, 12582912 | the audio listened to, its middle and side, 2^22 samples each (87 s at 48 kHz) |

`options:maxmem=16777216` (0013).

## A sound

Fields: `F_USED, F_KIND, F_F0, F_GLIDE (g), F_GTIME (G), F_NOISE, F_NCTR,
F_NWID (octaves), F_NATT, F_NDEC, F_GAIN, F_ROOT, F_SEED, F_SRC` (made,
heard, edited), then eight sines of `TERMW` (5): `T_RATIO, T_AMP, T_ATT,
T_DEC`; then (1.1, 0014) `F_FMI, F_FMR, F_FMD` (FM: index, ratio, the
index's fade) and `F_LPF` (0: no filter), `F_LPQ, F_LPE` (octaves of sweep),
`F_LPD`. A fade of `HOLD` (20 s) or more holds while a note does (30 is
"Holds"). `snd_tidy` clamps everything.

The equation, closed form (`eq_tonal`): `P = f0 (t + g G (1 - e^(-t/G)))`,
each sine `a min(1, t/A) e^(-t/D) LP(r f(t)) sin(2π r P + β sin(2π m P))`,
left out where `r f(t)` is over 0.49 of the sample rate, `β = I
e^(-t/Dβ)` held where its sidebands would pass it, `LP(f) = lp_gain(f /
fc(t), Q)`, `fc(t) = fc 2^(E e^(-t/De))`. The noise: white (Park-Miller, seeded) through
a state-variable band-pass whose half-power edges are exactly `ctr /
2^(wid/2)` and `ctr * 2^(wid/2)` after pre-warping; `nz_comp` from the
filter's impulse-response energy makes it as loud as a sine of its height
(rms `n/√2`). **The voices work out the same sum step by step; a test holds
they agree to 1e-9, noise, FM and filter and all.** Change one, change
both. `snd_render_core` renders mono or stereo (pan gains, width: the
right's noise `(1 - w)` the left's and the rest its own); `pan_l`, `pan_r`
are the balance (the near side at 1).

## Generate (0004, 0005, 0006)

`gen_loop(seed)`: the key from stream 1; for each lane not kept,
`gen_sound(s, WANT[s], seed, key)` (stream 10 + s), `gen_pattern` (stream
20 + s), FM and filters (`gen_extras`, stream 80 + s), each step's note
(`gen_notes`, stream 90 + s), and a rest (stream 60 + s, `lane_chance`)
when the lane is on Any. **Each part draws from its own stream** (Good Idea's 0002), so
keeping a lane leaves every other lane what the number makes anyway. A new
kind, lane or setting gets a stream of its own; never reorder draws.

Kinds are calculated (0005): Bessel-zero membrane modes, a church bell's
partials, a free bar's (1 : 2.756 : 5.404 : 8.933), a tine's 6.267,
Hammond drawbars, the 808 cowbell's 1 : 1.4815, plucked strings' missing
harmonics; bells' fades by Instrument Creator's law `T60 = 1 / (1/t_max
+ f η(f) / 2.2)`, `D = T60 / 6.9078` (`mat_dec`, ten of its materials). A
pitched kind's note is always from the loop's minor pentatonic
(`key_note`).

## Listening (0007, 0008, 0022)

`listen(sr, fallback_bpm)` on `ORIG`:

1. `find_hits`: 5 ms levels, full band and above 2 kHz, summed into 20 ms
   windows (`LV`, `LVH`: a low note's cycle isn't a hit); a hit where the
   20 ms from a step is 4 dB over the 20 ms before (9 dB above 2 kHz), the
   most of the steps around, 50 ms apart; its start a quarter of the way
   from the loudest of the 20 ms before to the loudest of the 20 ms after.
2. `find_grid`: every whole BPM 60-200 with eight swings (`swing_try`),
   then a quarter BPM around the best, leaning to 120, to straight and to
   whole bars; snapped to exactly whole bars when it fits about as well.
   16 or 32 steps. `find_swing`: the median lateness of the hits between
   the eighths.
3. `group_hits`: brightness of what is new at the hit, noisiness of its
   spectrum; within 0.3 of a group's mean joins it.
4. `fit_sound` on each group's clearest hit (`rep_hit`: least sounding
   before it, most room after, up to 0.5 s), **counting only what is new
   since the hit** (`PREP`, the power just before, spread a bin or two):
   - `fit_glide`: cycles of the sound band-passed around where its pitch
     settles (the hit's second half; its high-pass four poles only if a
     lower sound rings under a quarter of that: `fit_hp4`); the curve `f0 (1 + g e^(-t/G))`
     fitted by least squares over 60 values of G, accepted if it leaves
     under 30% of the variance; else the short-fall estimate (log of
     `f/f_end - 1` against time);
   - `find_peaks`: local maxima 10 dB over their neighbours' median, from
     frames after the fall (3G), put back by the fall; the pitch is the
     lowest strong one; ratios to it;
   - `fit_line` per sine and for the noise: log level against time from
     the loudest frame, frames far below the line dropped, twice; the
     slope is `-1/D`, where it starts is `a`; only to where the sound stops
     (a gated sound's silence trimmed);
   - the noise: what isn't near a sine, its band where it is half as loud
     each side (smoothed over a third of an octave, up to eight frames).
5. Sounds whose equations agree (`same_sound`) are one: the fit from the
   most room is kept. They agree if both are mostly noise around the same
   centre, both pitched alike, one instrument at two notes (same
   overtones, ringing alike, within an octave), or their first 30 ms
   within 4 dB a band.
6. `step_hits`: at every step, what is new in 24 bands = Σ (velocity² ×
   each sound's first 30 ms) - coordinate descent, non-negative; bands only
   where some sound has a hundredth of its loudest. Velocities over 0.2 are
   hits; each sound's loudest is 1, its height goes in its gain. A pitched
   sound's note at each step first (`TONAL`, `NOFF`): every note an octave
   either way scored by the new energy where its sines would be; its bands
   moved by the note (4.5 semitones a band), and hit no harder than what is
   new where it is then loudest; no sound higher than the audio was while it
   played (0019).
7. `listen_again` (0022), once round the loop (`leftn`): `left_over` takes
   what the sounds play out of the audio, the loudest new step left is
   fitted (`again_fit`, as 4.) and stays if `again_score` gains `AG_NEW`,
   until three don't; each sound fitted again with the others out; those not
   needed go; `again_touch` tries every hit softer, harder, gone or new.
   Each sound's picture at each note is kept (`CT`, its loudness in `CR`).
8. `hear_pan`: what is new at a sound's hits, left (`ORIG + SIDE`)
   against right, each band counted by how much of it is this sound's; its
   gain put back by the pan.
9. The sounds heard fill the first lanes with their notes and pans;
   `fold_bars` makes a repeated second bar one bar; `guess_kind` names them.

`match_score`: the loop rendered where the hits were, 24 bands a frame,
1 - mean |dB difference|/30, weighted by loudness.

## The window

As Audio Drawer's (0009, and Good Idea's 0030 and 0031). Rules for new code:

- **Every size through `px()`** (`u_s`: text size × retina). Controls 28
  tall, 12 apart.
- **Every control through `button` or `ui_slider`**, or listed with
  `ctl_add` (ids: 100+ lanes, 140+ their M, 170 Keep, 171 Makes, 600+ the
  bar, 700+ menus, 710 Stop, 800+ the message, 900+ the equation's lines,
  950+ its sliders, 960 Add Sine, 961 Remove, 962 Add FM, 963 Add Filter,
  980-982 the lane's volume, pan and width, 983 Swing, 1000+ steps, 1600+
  the notes row). **Ids never collide**:
  Keep and Makes once had 110 and 111 - lanes 11 and 12.
- **Every colour a `C_` name** from `docs/COLOUR.md`; text 7:1.
- **Messages through `say`**, at the top until Dismiss.
- **Every action through `do_action(A_...)`**.
- An edit is one history step: `changed(name)`. A slider's drag is one
  step when it ends (`sl_pending`, `sl_done`).
- Layout: wide - the lanes (then the notes row and Swing), the chosen
  sound on the right; narrow (`stacked`) - the lanes over the chosen sound.
  Both panels scroll.
- A slider whose number is the mixer's (`part_slider` kinds 7-9) doesn't
  mark the sound edited.

## Tests

```
tools/test.sh
AUDIO_GEN_SAY=1 python3 tests/test_eq.py    # passing checks too
```

| | |
| --- | --- |
| `test_eelc.py` (52) | The tests' two ways of running the scripts, closures (`eel.py`) and C made from them (`eelc.py`), agree to the last bit: every operator, Generate, a loop heard, the match, a pad. |
| `test_eq.py` (126) | A loop is a number; keep; the kit's lanes, rests, choke; every kind as calculated (Bessel modes, bells, bars, tine, cowbell, missing harmonics, the decay law against Instrument Creator's formula); patterns; Euclid; Vary; the history; the closed form measured (height, pitch, e^(-t/D), rise, ratio, the fall, no aliasing); the noise's loudness and band edges; lengths; tidying; the equation's text. 1.1: FM against Bessel's J1(2)/J0(2), the index's fade, the filter's resonance and slope and sweep, FM and filters from Generate (never drums, their own stream), notes in the key, the history's notes, mixer and swing, stereo pan and width. |
| `test_voice.py` (68) | Voices = closed form; pads; chosen sound at pitch; release, sustain, All Notes Off; MIDI and audio through; the loop's timing, tempo, velocity, stop; with the project; choke groups; mute; volume; capture; what a project keeps. 1.1: voices = closed form with FM and a sweeping filter, both sides; lane volume and pan; width; step notes; swing; the original in stereo; capture's side; a project's notes, mixer and swing; a 1.0 project opens. 1.4.1: each MIDI message at its own sample. |
| `test_listen.py` (186) | Pluck, kick, snare, hi-hat, pad recovered; silence; a gated sound; loops at 97, 120, 140 BPM (tempo, steps, which sound where, match); played by hand; one sound alone; a deep kick with a snare; a kick heard alone and under a hat; two bars. 1.1: a six-note bassline (one sound, every note), swing 33% and 50%, straight not swung, pans, 24 seconds, one sound heard two ways. 1.5: the match in parts, one thing changed at a time. 1.6: thirteen full loops from Generate (match, sounds heard, the search's own score against the loop afresh), a bell under a snare, the quick renderer against the real one, pans of sounds struck together. 32 kHz, about half a minute as C. |
| `test_ui.py` (386) | Apple's HIG on every state and size; lanes, steps, mute, playhead; Generate, Keep, Makes, Vary; the equation's lines and sliders, Holds, one step a drag; Play, Stop, Insert; dropping audio, warnings, capture; menus, Cmd and Ctrl, steps, text size, keys, Tab, Return, Esc. 1.1: the notes row, its menu and wheel, Swing, the mixer (Centre, not edited), Add FM and Add Filter and their sliders, Remove, HIG on those states and small windows, stereo Insert with pan, mute and notes, a stereo file, a file too long. 1.4.1: audio nothing is heard in leaves the loop; Insert is what Play plays (Volume, chokes on one step); 32 Steps copies the notes. 1.5: a loop by its number, typed; a muted lane plays what is heard; the match goes and comes with Undo and Redo. |

**Prove a test bites** (`tools/bite.sh "what" test_x.py "r(path, old,
new)"`). 1.0: 63 sabotages; 1.1: 35 more - two misses were safeguards a
later fix had made unneeded (hits only on the grid, the noise's band by
energy: removed), one a sabotage that didn't break what it meant to
(redone: the swing in the tempo search bites). A MISSED is a gap or dead code: five gaps were
closed with tests (a gated sound, a loop played by hand, the focus ring
round its control, a deep kick, empty lanes named); three safeguards that no case needed
were removed.

## Releasing

As Audio Drawer: tests pass, sabotages bite, `version:` in `Audio
Gen.jsfx`, a decision record where a choice was made, this file, the
README, the session log; commit the code; a `<version>` in `index.xml`
pinned to that commit with a changelog in the musician's words; commit;
push. Never edit a published `<version>`. Don't rename `Audio Gen.jsfx`.

## What has been learned

- **The case check pays for itself**: it found nine clashes in the first
  drafts and a tenth (`W` and `w`) that broke the FFT size.
- **Another sound's tail is the listener's enemy**: a hat under a kick's
  ring, a snare after a deep kick. Counting only what is new since a hit,
  in the spectrum and in the level, fixed most of it.
- **A long fall smears the start of a hit**: the pitch's reference comes
  from its second half.
- **One sound can be heard twice**: a kick alone and a kick under a hat
  grouped apart, and the worse fit won. Equations that agree are merged.
- **Read the stale frame**: the test's `click` reads where controls were
  last frame; after a message closes, everything moves. `press()` draws a
  frame first.
- **Dead code shows as a sabotage that changes nothing** (EQ Drawer's
  lesson, again).
- Building ysfx was refused in this container, as for Audio Drawer.
- **A test can leave its state behind**: notes and swing heard by one
  listening test shifted the next test's own rendered input. `set_pattern`
  clears a lane's notes; the tests clear swing.
- **A table not cleared is garbage**: the per-step notes table kept the
  fit's frame table when no sound was pitched, and moved the kick's
  template. Clear what you read.
- **A low note's cycle is longer than 5 ms** (Kalibre knew): hits from
  20 ms.
- **The interpreter must be as strict as REAPER** (Audio Drawer's lesson,
  again): it let a function call itself, and 1.1 passed 667 checks here and
  didn't load anywhere else. Kalibre, which runs REAPER's own EEL2, caught
  it the first time it opened Audio Gen.
- **A rule about a sound goes by its kind, not its lane**: listening fills
  the lanes in its own order (0018). `chokes` (ag_listen) and `voice_choke`
  are two copies of one rule: change both.
- **A least-squares fit has no idea what is loud**: a sound matched by its
  faint edges is turned up without limit. Hold it to what the audio had (0019).
- **Every message goes through `say`, and `say` ends typing a loop's number**
  (0020): `num_on` is only ever on under its own message.
- **A line more in the message or the status is a lane fewer in the window**:
  `test_ui` looks for lane 16 after listening.
- **A score that a wrong loop does well in says nothing**: before trusting
  one, score the loop against itself, against one thing changed, and against
  another loop (0021).
- **A pipe's exit code is its last command's**: `suite | tail -1` in
  `tools/test.sh` hid every failure until 1.4.1.
- **`midirecv`'s offset is when the message is due**: `@block` only queues
  MIDI (`EVQ`); `voice_tick` plays it at its sample.
- **Listening writes over the loop**: `do_listen` keeps it in `BEFORE` and
  puts it back when nothing is heard. Hits found don't mean a sound was.
- **What a search believes must be checked against what plays** (0022): a
  refused fit's loudness stayed on the sound's old picture (`CR`), and a loop
  scored 79% played at 58%. Whatever `again_save` keeps, `again_back` puts back.
- **Listening runs as C in the tests** (`tests/eelc.py`): only functions of
  numbers, memory and the FFT; `AUDIO_GEN_PY=1` runs the closures.
- **A filter's delay bends a fall**: a four-pole high-pass so close under
  a deep kick distorted its cycle lengths; it is used only when a lower
  sound rings.

**Not yet run in REAPER.** When the user does, what they report comes
first. 1.1.1 loads in REAPER's own EEL2 (ysfx, in Kalibre), plays its
pads, follows the project's tempo, keeps a project and listens to a
dropped loop there (Kalibre's tests); maxmem of 16 million is fine there.

**Left open**: two sounds always struck together (a kick and a bass on the
same steps) mostly come back as one: fitted together, they leave too little
to hear again. In full loops pitch (51%) and rhythm (65%) are the weakest. Swung hats on every sixteenth match about 75%: 90 ms is
little to read a hat's fade from. A sound with a louder one coming in under
it can be misread as rising slowly. Listening doesn't fit FM or a filter
(it writes what it hears as plain sines). Not yet opened in REAPER itself
(only in its EEL2, through Kalibre): the window's drawing (LICE) and
REAPER's handling of keys are unchecked.

## Themes and fades

The window is drawn in one of twenty themes, chosen in View → Theme (0016),
and what a click changes fades. The `kt_…` functions hold both. Colours stay
written in the house scheme and are turned as they're set, so **every new
`gfx_set` or `gfx_r = …` goes through the function that ends with
`kt_turn()`**. `kt_begin()` starts a frame and `kt_end()` ends it; images 126
and 127 are theirs. New sliders go after Theme and Fades. `kt_host` set by the
host (Kalibre) means it does both itself. The code is the same in the whole
family: change it everywhere or nowhere.
