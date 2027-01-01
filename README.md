# Audio Gen

A generative drum machine for REAPER, made of maths. Every sound in it is an
equation - a few sine waves that rise, ring and fall in pitch, and a band of
noise - and a loop is sixteen of them on a pattern of steps. Press
**Generate** for a new loop; change any number of any equation and hear it
at once; or drop an audio file on the window and Audio Gen finds the
equations that come closest to it. No audio files are kept: only numbers.

![Audio Gen: sixteen lanes of steps on the left, the chosen sound's wave and equation on the right](docs/images/audio-gen.png)

## A sound is an equation

A `.wav` file is a long list of numbers: how far the speaker is pushed, tens
of thousands of times a second. Any sound can also be written as a sum of
sine waves (Fourier): a note is its pitch plus quieter overtones. Audio Gen
writes every sound as a short sum of that kind, with each sine's loudness
changing over time:

    f(t) = f0 × (1 + g·e^(−t/G))              the pitch, falling by g over G
    φ(t) = 2π ∫ f dt                          the phase every sine turns by
    y(t) = Σ  a·min(1, t/A)·e^(−t/D)·sin(r·φ + β)  up to eight sines
         + n·min(1, t/An)·e^(−t/Dn)·noise(centre, width)
    β(t) = I·e^(−t/Dβ)·sin(m·φ)               FM, if the sound has it
    each part · LP                            a low-pass, if it has one

Each sine has four numbers: **r** (which overtone: 1 is the pitch, 2 an
octave up, 1.59 a drum skin's second mode), **a** (how loud), **A** (how
long it takes to rise) and **D** (how long it rings: it falls to a third of
its height in that time). The noise has a centre and a width in octaves. A
kick is one sine falling fast from five times its pitch; a snare is a
skin's first modes and a burst of noise; a bell is a church bell's
partials, each ringing as long as bronze does at its frequency.

Two more parts (1.1) can be added to any sound. **FM** pushes every
sine's phase back and forth with another wave `m` times the pitch, by an
amount that fades: Chowning's FM bells and electric pianos. **A filter**
turns each sine down by a low-pass's gain at its frequency, its cutoff
sweeping down from octaves above: an acid bass. Both are still part of the
closed form: the voices and the window work out exactly the same sound.

The window writes each sound's equation out, a line to a part, and says
every line in words ("Sine 2: 1.59 times the pitch (282 Hz, near C#4), 66%
as loud as the first; it rises in 1 ms and halves every 64 ms"). Click a
line and its numbers have sliders. What you hear is that equation, worked
out sample by sample.

Why not keep every sine a Fourier transform finds? Because that rebuilds a
file exactly but needs as many numbers as the file has samples - and random
numbers in that form are only noise. Eight sines and a noise band, each
with a fade, is a few dozen numbers: few enough to generate at random and
still get a drum, and close enough to rebuild one ([0003](docs/decisions/0003-a-sound-is-an-equation.md)).

## Generate: a loop is a number

**Generate** makes a loop from a number (shown: "Loop 2718, in F minor").
The same number gives the same loop every time: press **Loop Number…** (or N),
type it and press Return, and a loop you liked is back (1.5). What you keep and
what you choose in Makes count too. Each of the sixteen lanes
has its place in the kit, as a drum machine's pads do:

| Lane | | Lane | | Lane | |
| --- | --- | --- | --- | --- | --- |
| 1 | Kick | 7-9 | Low, mid and high tom | 13 | Bass |
| 2 | Snare | 10 | Cymbal (crash or ride) | 14 | Pluck or keys |
| 3 | Closed hi-hat | 11 | Shaker | 15 | Bell or pad |
| 4 | Open hi-hat | 12 | Cowbell | 16 | Zap |
| 5 | Clap | | | | |
| 6 | Rim | | | | |

Not every lane plays every time - the kick and snare always do, the others
now and then - so a loop is a groove, not a wall of sixteen sounds. Every
pitched sound (toms, bass, pluck, keys, bell, pad, zap) is a note of the
loop's key (its minor pentatonic), never a random pitch, and a bass, a
pluck, keys or a bell walks a melody over that key from step to step
(1.1). A bass may get a sweeping filter, keys or a bell FM. The closed
hat stops the open one, as on a real machine.

Each sound is calculated from how such a sound is made, not recorded:

- **Kick**: a sine at 42-62 Hz falling from 3-7 times that in 25-60 ms,
  and a click of noise.
- **Snare, toms, rim**: a drum skin's modes, the zeros of Bessel's
  functions (1, 1.593, 2.136, 2.295 times the first), tuned to the key for
  the toms; noise for the snare's wires.
- **Hi-hats, cymbal**: clashing metal tones and bright noise, short, open
  or ringing.
- **Clap, shaker**: bands of noise that swell for a few milliseconds.
- **Cowbell**: the 808's two square-ish tones (540 and 800 Hz), odd
  harmonics each.
- **Pluck**: a string's harmonics, the higher ones dying sooner, every m-th
  missing when it is plucked at 1/m of its length.
- **Bell**: a church bell's hum, prime, tierce, quint and nominal, or a
  glockenspiel's or marimba's bar (1 : 2.756 : 5.404), each partial ringing
  as long as its bronze, steel, glass or rosewood would (Instrument
  Creator's decay law).
- **Keys**: an organ's drawbars, or an electric piano with its tine at
  6.267 times the pitch (a clamped bar's second mode).
- **Bass, pad, zap**: saw, square or round harmonics; slow detuned pairs
  that beat; a long fast fall.

**Makes** (beside **Keep**) chooses what Generate puts in the chosen lane:
Any, or one of the sixteen kinds. **Keep** leaves a lane as it is when
the rest are made new. **Vary** nudges every number of the chosen sound a
little (whole-number harmonics stay whole; a pitched sound keeps its note).
Every change is one step of **Undo**.

## Listen: an equation from audio

Drop a WAV, AIFF, FLAC, MP3 or OGG on the window (or **File > Capture from
Track…** and play the project). Audio Gen:

1. finds the hits (where the sound gets suddenly louder - also above 2 kHz,
   where a hi-hat shows over a kick's tail);
2. finds the tempo whose sixteenths they fall on (and, for a loop cut to
   whole bars, the tempo that makes them exactly whole);
3. groups the hits that sound alike, up to sixteen sounds;
4. takes each sound's clearest hit apart: its pitch's fall (a curve fitted
   to the length of every cycle), its sines (the peaks of its spectrum that
   stand out, only what is new since the hit), each sine's fade (a straight
   line through the log of its level), and the noise that is left, its
   band and fade;
5. puts each hit on its step, as hard as it was hit - by least squares,
   so a kick and a hat on the same beat come apart;
6. (1.1) hears each step's note for a pitched sound (a bassline comes back
   as one sound with its notes), the swing, and where each sound sits,
   left to right, in a stereo file.

Up to 87 seconds at 48 kHz are listened to (a recording of the same bar
over and over comes back as that bar).

Then it renders its equations where the hits were and tells you how close
they come: "Heard “loop.wav” as 3 sounds on 16 steps, at 118.0 BPM: their
equations match the original 92%". The line under the buttons says where it is
close and where it isn't (1.5): its **rhythm**, **pitch**, **tone** and
**stereo**, each on its own. **Play Original** plays what it heard,
to compare. The audio itself is not kept with the project - only the
equations. If nothing in it can be heard as a sound, your loop stays as it was.

![After listening to a drum loop: a kick, a snare and a hi-hat, with the kick's equation](docs/images/audio-gen-heard.png)

Measured on sounds made from known equations (`tests/test_listen.py`): a
pluck's three harmonics come back to within 0.5% in pitch and 5% in height
and fade; a kick's 50 Hz and its fall from five times that to within 5% and
15%; a snare's two skin modes, its noise's centre within a third of an
octave; three-sound loops at 97, 120 and 140 BPM come back at their tempo
(within 0.1 BPM), every hit on its step, matching 85% or more; a six-note
bassline with every note to the semitone; swing of a third and a half of a
step within 3%; sounds panned 40% left and 60% right within 8%.

Full loops come back closer since 1.6: what the first sounds heard don't explain
is listened to again. On 96 loops made by Generate (3, 6 and 16 lanes) the match
is 80% on average, where 1.5 got 66%: rhythm 65% (58%), pitch 51% (40%), tone 75%
(58%), stereo 67% (60%). It takes longer: about 2 seconds for a loop, 10 for 85
seconds of audio.

What it can't yet do: two sounds always struck together, such as a kick and a
bass on the same steps, mostly come back as one.

## Playing it

- **Play Sound** (Space) plays the chosen sound; **Play Loop** (L) plays
  the loop at the project's tempo; whenever anything plays there is a
  **Stop** in the menu bar (and Esc).
- **Loop with Project** (a slider): the loop plays in time with REAPER
  while the project plays.
- **MIDI Plays**: **Pads** - notes 36 to 51 play the sixteen sounds, like a
  pad sampler (a closed and an open hat stop each other, as in the loop); or **Chosen Sound** - every
  note plays the chosen sound at its pitch, with the sustain pedal and
  **Release**.
- **Insert Loop** puts the loop on this track as an audio item at the
  project's tempo, made seamless (it is rendered twice round and the second
  kept, so what rings over the end is heard at the start). **Insert Sound**
  puts the chosen sound. Both go in as loud as they play, at **Volume**.
- Click a step to put a hit on it or take it off; Shift-click for a soft
  one. **M** mutes a lane. **16 Steps** or **32 Steps** in the Loop menu.
- **Notes** (1.1), under the lanes: the chosen lane's note on each step.
  Click a step for a menu of notes an octave either way, or use the
  scroll wheel a semitone at a time.
- **Swing** (1.1), under the notes: every second sixteenth late, up to
  three quarters of a step.
- **Lane volume, Pan and Width** (1.1), for the chosen lane, on the right.
  Width spreads its noise: at 100% each speaker has a noise of its own.
  Everything plays in stereo, and Insert Loop puts a stereo item.

- **View → Theme**: the window in any of Kalibre's twenty colour themes:
  Midnight Yellow (as it always was), Violet Lime, Crimson Night, Obsidian,
  Silver Lagoon, Cobalt Flare, Emerald Glow, Ember Gold, Frostbite, Copper
  Tide, Plum Gold, Pebble Lemon, Graphite Tangerine, Gunmetal Blue, Slate
  Mint, Ink Azure, Chalk Apricot, Concrete Green, Steel Turquoise and Linen
  Meadow. Silver Lagoon, Pebble Lemon, Chalk Apricot, Concrete Green and Linen
  Meadow are the light ones.
- What a click changes in the window passes from how it was to how it is,
  instead of jumping. **Fades** in the same menu turns them off.

Keys: G Generate, V Vary, K Keep, M Mute, [ and ] the previous and next
lane, 1-9 and 0 lanes 1-10, Up and Down the equation's lines, Cmd+Z and
Cmd+Shift+Z (Ctrl on Windows), Cmd+= and Cmd+- the text size, Tab round
every control.

## Installing

Needs REAPER 7.

With ReaPack: **Extensions > ReaPack > Import repositories…**, paste

    https://raw.githubusercontent.com/KallumS/Audio-Gen/main/index.xml

then **Extensions > ReaPack > Browse packages**, find **Audio Gen** and
install it. (That address works once this repository's work is on its main
branch.)

By hand: copy the five files in `effects/` into one folder in REAPER's
`Effects` folder (Options > Show REAPER resource path), then add **JS:
Audio Gen** to a track's FX.

## How it is made

A JSFX (REAPER's own effect language, EEL2), in five files: the equation
(`ag_eq.jsfx-inc`: the sounds' numbers, the generator, the closed form, the
history), the voices (`ag_voice.jsfx-inc`), listening (`ag_listen.jsfx-inc`),
the window (`ag_ui.jsfx-inc`) and the effect that joins them. In the house
style of Good Idea and the Drawers: the same colours, Apple's Human
Interface Guidelines, decision records (`docs/decisions/`), tests that are
proved to bite.

The tests run the real effect outside REAPER, in the EEL2 interpreter
written for Audio Drawer: `tools/test.sh` (Python 3 with numpy and Pillow),
911 checks.

## Status

Version 1.6. It has passed every test outside REAPER, and loads and plays
in REAPER's own EEL2 as Kalibre runs it, but has not yet been run inside
REAPER: if anything doesn't load or behave as described here,
that is the first thing to fix. Projects saved with 1.0 open in it.
Kalibre's themes and what a click changes fading came in 1.2 (22 December 2026), and its twenty themes in 1.4 (28 December). 1.4.1 (29 December) fixes MIDI timing, Insert's level, a loop lost to a silent file, sounds heard in a recording cutting each other off, and some coming back far too loud. 1.5 (31 December) makes a loop from a number you type, and scores what it hears in parts. 1.6 (1 January 2027) hears more of the sounds in a full loop.

## Licence

GPL 3.0, as Good Idea and Kalibre.
