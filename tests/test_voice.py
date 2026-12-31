"""The voices: the equation played live. They agree with the closed form;
MIDI pads and the chosen sound at pitch; release and the sustain pedal;
the loop on its own clock and with REAPER's; choke groups and mute;
MIDI and audio through; capture; what a project keeps.

    python3 tests/test_voice.py
"""

import math

import numpy as np

import check as C
from check import call, snd, set_snd, set_pattern

SR = 16000.0
fx = C.load(srate=SR)
vm = fx.vm
B = 64


def run(seconds, midi=(), inputs=None):
    out = []
    n = int(seconds * SR)
    first = True
    for i in range(0, n, B):
        l, r = fx.block(B, inputs=inputs, midi=midi if first else ())
        first = False
        out += l
    return np.array(out)


def silence_all():
    for s in range(16):
        call(fx, "snd_clear", s)
        set_pattern(fx, s, {})
    vm["aud_stop"] = 1
    run(0.02)
    call(fx, "voice_kill")


def onsets(x, thr=0.05):
    """Where the output starts sounding again after near-silence (samples)."""
    out, quiet = [], True
    for i, v in enumerate(np.abs(x)):
        if quiet and v > thr:
            out.append(i)
            quiet = False
        elif not quiet and v < thr * 0.2:
            # quiet for 2 ms
            if np.all(np.abs(x[i:i + 32]) < thr * 0.2):
                quiet = True
    return out


vm["slider1"] = 0      # 0 dB: levels as made
fx.run("slider")
silence_all()

# --------------------------------------------------------------------------
# The voices work out the same sum as the closed form

set_snd(fx, 0, f0=110, glide=2, gtime=0.03, terms=[(1, 0.7, 0.003, 0.3), (2.5, 0.3, 0.001, 0.1), (3, 0.2, 0.05, 30)])
vm["cur"] = 0
want = np.array(C.render(fx, 0, 0.3))
vm["aud_sound"] = 1
got = run(0.3)
C.near(float(np.max(np.abs(got - want))), 0, 1e-9, "Play Sound is the equation exactly (the closed form, sample for sample)")
silence_all()
set_snd(fx, 0, f0=300, terms=[(1, 0.5, 0.002, 0.2)], noise=0.6, nctr=3000, nwid=2, natt=0.001, ndec=0.05)
want = np.array(C.render(fx, 0, 0.2, nseed=7))
vm["aud_sound"] = 1
got = run(0.2)
C.near(float(np.max(np.abs(got - want))), 0, 1e-9, "...noise and all")
run(0.5)

# --------------------------------------------------------------------------
# MIDI: pads (notes 36 to 51 play sounds 1 to 16)

silence_all()
for s in range(16):
    set_snd(fx, s, f0=100 * (s + 1), terms=[(1, 0.5, 0, 0.05)])
x = run(0.1, midi=[(0, 0x90, 36 + 4, 127)])
f = np.argmax(np.abs(np.fft.rfft(x[:1024] * np.hanning(1024)))) * SR / 1024
C.near(f, 500, 16, "Pads: note 40 plays sound 5, at its own pitch")
run(0.3)
x = run(0.1, midi=[(0, 0x90, 35, 127), (0, 0x90, 52, 127)])
C.ok(np.max(np.abs(x)) < 1e-9, "Pads: notes outside 36-51 play nothing")
x = run(0.04, midi=[(0, 0x90, 36, 64)])
run(0.6)
x2 = run(0.04, midi=[(0, 0x90, 36, 127)])
C.near(np.max(np.abs(x)) / np.max(np.abs(x2)), 64 / 127, 0.01, "Pads: as loud as the hit (velocity)")
run(0.3, midi=[(0, 0x90, 36, 127)])
silence_all()
set_snd(fx, 0, f0=200, terms=[(1, 0.5, 0, 0.5)])
run(0.01, midi=[(0, 0x90, 36, 127)])
x = run(0.1, midi=[(0, 0x80, 36, 0)])
C.ok(np.max(np.abs(x[-200:])) > 0.2, "Pads: a note off doesn't cut a hit short - a drum rings out")

# the chosen sound at the note's pitch
vm["slider4"] = 1
fx.run("slider")
silence_all()
set_snd(fx, 2, f0=220, terms=[(1, 0.5, 0, 30)])
vm["cur"] = 2
x = run(0.4, midi=[(0, 0x90, 69, 100)])
f = np.argmax(np.abs(np.fft.rfft(x[1024:5120] * np.hanning(4096)))) * SR / 4096
C.near(f, 440, 4, "Chosen Sound: A4 plays the sound (made at A3) an octave up")
x = run(0.3, midi=[(0, 0x90, 57 - 12, 100)])
y = run(0.3, midi=[(0, 0x80, 69, 0), (0, 0x80, 45, 0)])
C.ok(np.max(np.abs(y[-400:])) < 1e-6, "A note off lets go: it fades over Release and stops")
vm["slider2"] = 1000
fx.run("slider")
run(0.05, midi=[(0, 0x90, 60, 100)])
y = run(0.5, midi=[(0, 0x80, 60, 0)])
C.near(np.max(np.abs(y[-1600:])) / np.max(np.abs(y[:1600])), 0.5, 0.15, "Release 1000 ms: half way down after half a second")
vm["slider2"] = 150
fx.run("slider")
run(0.4)
# the sustain pedal
run(0.05, midi=[(0, 0xB0, 64, 127), (0, 0x90, 60, 100)])
y = run(0.3, midi=[(0, 0x80, 60, 0)])
C.ok(np.max(np.abs(y[-400:])) > 0.2, "With the sustain pedal down, a note let go keeps sounding")
y = run(0.4, midi=[(0, 0xB0, 64, 0)])
C.ok(np.max(np.abs(y[-400:])) < 1e-6, "...until the pedal comes up")
run(0.05, midi=[(0, 0x90, 60, 100), (0, 0x90, 64, 100)])
y = run(0.4, midi=[(0, 0xB0, 123, 0)])
C.ok(np.max(np.abs(y[-400:])) < 1e-6, "All Notes Off stops everything")
vm["slider4"] = 0
fx.run("slider")

# each message at its own sample in the block, not at the block's start
silence_all()
set_snd(fx, 0, f0=200, terms=[(1, 0.5, 0, 0.5)])
set_snd(fx, 1, f0=300, terms=[(1, 0.5, 0, 0.5)])


def first(x):
    return int(np.argmax(np.abs(np.array(x)) > 1e-9))


l, r = fx.block(512, midi=[(480, 0x90, 36, 127)])
C.eq(first(l), 481, "A note at sample 480 of a block of 512 starts there (a sine's first sample is 0)")
silence_all()
set_snd(fx, 0, f0=200, terms=[(1, 0.5, 0, 0.5)])
want = np.array(C.render(fx, 0, 400 / SR))
l, r = fx.block(512, midi=[(100, 0x90, 36, 127), (300, 0x90, 36, 127)])
C.near(float(np.max(np.abs(np.array(l[100:300]) - want[:200]))), 0, 1e-9, "Two in one block: the first plays alone until the second")
C.ok(max(abs(v) for v in l[:100]) < 1e-9, "...and nothing before it")
C.near(l[400], want[100], 1e-9, "...then the second, from its own sample, the first stopped")
vm["slider4"] = 1
fx.run("slider")
silence_all()
set_snd(fx, 0, f0=220, terms=[(1, 0.5, 0, 30)])
vm["cur"] = 0
vm["slider2"] = 0
l, r = fx.block(512, midi=[(100, 0x90, 57, 127), (200, 0x80, 57, 0)])
C.ok(max(abs(v) for v in l[100:200]) > 0.4 and max(abs(v) for v in l[202:]) < 1e-9, "A note on and off in one block lasts from one to the other")
fx.block(64, midi=[(200, 0x90, 57, 127)])
l, r = fx.block(64)
C.ok(max(abs(v) for v in l) > 0.4, "A note past its block's end isn't lost: it plays as the next begins")
fx.block(64, midi=[(0, 0x80, 57, 0)])
C.ok(max(abs(v) for v in run(0.05)) < 1e-9, "...and its note off stops it")
# more in a block than there is room to keep waiting
fx.midi_out = []
fx.block(512, midi=[(0, 0x90, 57, 100)] + [(i, 0xB0, 1, i % 128) for i in range(1, 450)])
C.ok(np.max(np.abs(run(0.05))) > 0.3, "450 messages in one block: the note among them is played")
C.eq(len(fx.midi_out), 450, "...and all of them pass through")
fx.block(64, midi=[(0, 0x80, 57, 0)])
vm["slider2"] = 150
vm["slider4"] = 0
fx.run("slider")

# MIDI and audio pass through
fx.midi_out = []
run(0.01, midi=[(3, 0x90, 70, 90)])
C.ok((3, 0x90, 70, 90) in fx.midi_out, "MIDI passes through")
silence_all()
ins = [np.sin(np.arange(160) * 0.1).tolist()] * 2
l, r = fx.block(160, inputs=ins)
C.near(max(abs(a - b) for a, b in zip(l, ins[0])), 0, 1e-12, "The track's audio passes through")

# --------------------------------------------------------------------------
# The loop

silence_all()
vm["tempo"] = 120
vm["steps"] = 16
set_snd(fx, 0, f0=200, terms=[(1, 0.8, 0, 0.01)])
set_pattern(fx, 0, {0: 1, 4: 1, 6: 0.5, 12: 1})
vm["aud_loop"] = 1
x = run(2.3)
on = onsets(x, 0.03)
sd = SR * 15 / 120
C.eq([round(o / sd, 2) for o in on[:5]], [0.0, 4.0, 6.0, 12.0, 16.0], "Play Loop: each hit on its step at the project's tempo (120 BPM: 125 ms a step), round again at 16")
C.near(np.max(np.abs(x[int(6 * sd):int(6 * sd) + 200])) / np.max(np.abs(x[:200])), 0.5, 0.02, "A soft step plays at its velocity")
vm["aud_loop"] = 3
run(0.1)
x = run(0.5)
C.ok(np.max(np.abs(x)) < 1e-9, "Stop Loop stops it")
vm["tempo"] = 90
vm["aud_loop"] = 1
x = run(1.0)
on = onsets(x, 0.03)
C.near((on[1] - on[0]) / (SR * 15 / 90), 4, 0.01, "At 90 BPM the steps are longer")
vm["aud_stop"] = 1
run(0.05)
vm["tempo"] = 120

# with the project: Loop with Project, following beat_position
vm["slider3"] = 1
fx.run("slider")
vm["play_state"] = 1
vm["beat_position"] = 1.0     # beat 2: step 4
x = []
for i in range(40):
    l, r = fx.block(B)
    x += l
    vm["beat_position"] += B / SR * 2
x = np.array(x)
C.ok(np.max(np.abs(x[:64])) > 0.3, "With the project: starting at beat 2, step 4 plays at once")
vm["play_state"] = 0
run(0.05)
x = run(0.3)
C.ok(np.max(np.abs(x)) < 1e-9, "When the project stops, the loop stops")
vm["slider3"] = 0
fx.run("slider")
vm["play_state"] = 1
vm["beat_position"] = 0
x = run(0.3)
C.ok(np.max(np.abs(x)) < 1e-9, "With Loop with Project off, playing the project doesn't start the loop")
vm["play_state"] = 0

# a step's next hit stops the last one (5 ms); choke groups; mute
silence_all()
set_snd(fx, 0, f0=200, terms=[(1, 0.8, 0, 30)])
set_pattern(fx, 0, {0: 1, 2: 1})
vm["aud_loop"] = 1
x = run(0.4)
vm["aud_stop"] = 1
run(0.05)
C.ok(np.max(np.abs(x[int(2 * sd) + 100:int(2 * sd) + 400])) < 0.85, "The next hit of a sound stops the last one (no pile-up)")
silence_all()
set_snd(fx, 3, kind=vm["K_OPENHAT"], f0=300, terms=[(1, 0.8, 0, 30)])
set_snd(fx, 2, kind=vm["K_HAT"], f0=500, terms=[(1, 0.2, 0, 0.002)])
set_pattern(fx, 3, {0: 1})
set_pattern(fx, 2, {4: 1})
vm["aud_loop"] = 1
x = run(1.0)
vm["aud_stop"] = 1
run(0.05)
C.ok(np.max(np.abs(x[int(4 * sd) + 200:int(4 * sd) + 1200])) < 0.01, "The closed hat stops the open one (a choke group)")
for ring, hit, stops, what in (((3, "K_OPENHAT"), (4, "K_CLAP"), False, "...but a sound that isn't a hat doesn't"),
                               ((2, "K_BELL"), (3, "K_SNARE"), False, "Lanes 3 and 4 holding other sounds (as listening can fill them) don't stop each other"),
                               ((9, "K_OPENHAT"), (1, "K_HAT"), True, "The hats stop each other in any lanes"),
                               ((2, "K_HAT"), (3, "K_HAT"), False, "Two closed hats don't")):
    silence_all()
    set_snd(fx, ring[0], kind=vm[ring[1]], f0=300, terms=[(1, 0.8, 0, 30)])
    set_snd(fx, hit[0], kind=vm[hit[1]], f0=500, terms=[(1, 0.2, 0, 0.002)])
    set_pattern(fx, ring[0], {0: 1})
    set_pattern(fx, hit[0], {4: 1})
    vm["aud_loop"] = 1
    x = run(0.65)
    vm["aud_stop"] = 1
    run(0.05)
    after = np.max(np.abs(x[int(4 * sd) + 200:int(4 * sd) + 1200]))
    C.ok(after < 0.01 if stops else after > 0.5, what)
silence_all()
set_snd(fx, 0, f0=200, terms=[(1, 0.8, 0, 0.05)])
set_pattern(fx, 0, {0: 1, 4: 1, 8: 1, 12: 1})
vm.mem[int(vm["MUTE"])] = 1
vm["aud_loop"] = 1
x = run(0.6)
C.ok(np.max(np.abs(x)) < 1e-9, "A muted sound is left out of the loop")
vm.mem[int(vm["MUTE"])] = 0
x = run(0.6)
C.ok(np.max(np.abs(x)) > 0.3, "...and heard again when unmuted")
vm["aud_stop"] = 1
run(0.05)

# Volume
silence_all()
set_snd(fx, 0, f0=200, terms=[(1, 0.8, 0, 0.5)])
vm["slider1"] = -6
fx.run("slider")
vm["cur"] = 0
vm["aud_sound"] = 1
x = run(0.05)
C.near(np.max(np.abs(x)), 0.8 * 10 ** (-6 / 20), 0.01, "Volume -6 dB plays at half the height")
vm["slider1"] = 0
fx.run("slider")
run(0.6)

# --------------------------------------------------------------------------
# Capture

silence_all()
vm["cap_state"] = 1
run(0.05, inputs=None)
C.eq(vm["cap_state"], 1, "Capture waits for the project to play")
vm["play_state"] = 1
tone = [0.5 * math.sin(2 * math.pi * 300 * i / SR) for i in range(1600)]
for i in range(0, 1600, 160):
    fx.block(160, inputs=[tone[i:i + 160], tone[i:i + 160]])
C.eq(vm["cap_state"], 2, "...records while it plays")
vm["play_state"] = 0
fx.block(64)
C.eq(vm["cap_state"], 3, "...and stops when it stops")
C.eq(int(vm["cap_pos"]), 1600, "Every sample that came in is kept")
C.near(vm.mem[int(vm["ORIG"]) + 100], tone[100], 1e-12, "...as it came in")
vm["cap_state"] = 0

# --------------------------------------------------------------------------
# What a project keeps

call(fx, "gen_loop", 321)
vm["steps"] = 32
vm.mem[int(vm["MUTE"]) + 5] = 1
vm.mem[int(vm["KEEP"]) + 2] = 1
vm.mem[int(vm["WANT"]) + 7] = int(vm["K_BELL"])
vm["cur"] = 9
data = fx.save()
before = ([snd(fx, s) for s in range(16)], [C.pattern(fx, s) for s in range(16)])
fx2 = C.load(srate=SR)
fx2.load(data)
after = ([snd(fx2, s) for s in range(16)], [C.pattern(fx2, s) for s in range(16)])
C.ok(after == before or all(abs(a - b) < 1e-5 for x, y in zip(before[1], after[1]) for a, b in zip(x, y)),
     "A project keeps all sixteen sounds and their steps")
C.ok(all(abs(x["f0"] - y["f0"]) < 1e-3 * x["f0"] for x, y in zip(before[0], after[0])), "...the sounds' numbers (as 32-bit floats)")
C.eq((fx2.vm["steps"], fx2.vm["cur"], fx2.vm.mem[int(fx2.vm["MUTE"]) + 5], fx2.vm.mem[int(fx2.vm["KEEP"]) + 2], fx2.vm.mem[int(fx2.vm["WANT"]) + 7]),
     (32.0, 9.0, 1.0, 1.0, float(vm["K_BELL"])), "...and the steps, the chosen sound, mutes, keeps and kinds")
C.ok(len(data) < 4000, f"Only numbers are kept: {len(data)} of them, no audio")
# nonsense from a damaged project is clamped
bad = list(data)
bad[1] = 7      # steps
fx3 = C.load(srate=SR)
fx3.load(bad)
C.eq(fx3.vm["steps"], 16, "A damaged project's steps come back as 16 or 32")
# @init again (a new sample rate) keeps the sounds
keep = snd(fx, 0)
fx.vm["srate"] = 44100
fx.run("init")
C.eq(snd(fx, 0), keep, "A new sample rate keeps the sounds")

# --------------------------------------------------------------------------
# 1.1: FM and the filter live; the mixer; stereo; notes; swing


def run2(seconds, midi=()):
    L, R = [], []
    first = True
    for i in range(0, int(seconds * SR), B):
        l, r = fx.block(B, midi=midi if first else ())
        first = False
        L += l
        R += r
    return np.array(L), np.array(R)


fx.vm["srate"] = SR
fx.run("init")
silence_all()
for k in range(16):
    vm.mem[int(vm["LVOL"]) + k] = 0
    vm.mem[int(vm["LPAN"]) + k] = 0
    vm.mem[int(vm["LWID"]) + k] = 0
vm["swing"] = 0
set_snd(fx, 0, f0=150, glide=1, gtime=0.03, terms=[(1, 0.6, 0.002, 0.3), (2, 0.3, 0.001, 0.2), (3.5, 0.2, 0, 0.5)])
b0 = int(vm["SND"])
for f, v in (("F_FMI", 2.5), ("F_FMR", 1.5), ("F_FMD", 0.1), ("F_LPF", 600), ("F_LPQ", 3), ("F_LPE", 2), ("F_LPD", 0.08)):
    vm.mem[b0 + int(vm[f])] = v
vm["cur"] = 0
want = np.array(C.render(fx, 0, 0.3))
vm["aud_sound"] = 1
L, R = run2(0.3)
C.near(float(np.max(np.abs(L - want))), 0, 1e-9, "With FM and a sweeping filter, the voice is still the equation exactly")
C.near(float(np.max(np.abs(R - want))), 0, 1e-9, "...in both speakers, in the middle")
silence_all()
set_snd(fx, 0, f0=200, terms=[(1, 0.8, 0, 0.5)])
vm.mem[int(vm["LPAN"])] = -0.5
vm.mem[int(vm["LVOL"])] = -6
vm["aud_sound"] = 1
fx.block(B)        # the block works the lane's gains out
silence_all()
set_snd(fx, 0, f0=200, terms=[(1, 0.8, 0, 0.5)])
vm.mem[int(vm["LPAN"])] = -0.5
vm.mem[int(vm["LVOL"])] = -6
set_pattern(fx, 0, {0: 1})
vm["aud_loop"] = 1
L, R = run2(0.05)
vm["aud_stop"] = 1
run2(0.3)
C.near(np.max(np.abs(L)), 0.8 * 10 ** (-6 / 20), 0.01, "Lane volume -6 dB: the near side at half height")
C.near(np.max(np.abs(R)) / np.max(np.abs(L)), 0.5, 0.01, "Pan half left: the right at half the left")
vm.mem[int(vm["LPAN"])] = 0
vm.mem[int(vm["LVOL"])] = 0
silence_all()
set_snd(fx, 0, f0=200, terms=[], noise=0.6, nctr=3000, nwid=2, natt=0, ndec=30)
vm.mem[int(vm["LWID"])] = 1
set_pattern(fx, 0, {0: 1})
vm["aud_loop"] = 1
L, R = run2(0.5)
vm["aud_stop"] = 1
run2(0.3)
C.near(float(np.corrcoef(L[800:], R[800:])[0, 1]), 0, 0.1, "Width 100%: each speaker's noise its own")
vm.mem[int(vm["LWID"])] = 0
want = np.array(C.render(fx, 0, 0.5, nseed=1))
C.near(float(np.max(np.abs(L - want[:len(L)]))), 0, 1e-9, "...and the left is the equation's noise exactly (the loop's step 1 seed)")

# each step's note
silence_all()
set_snd(fx, 0, f0=220, terms=[(1, 0.5, 0, 0.08)])
set_pattern(fx, 0, {0: 1, 4: 1}, notes={4: 12})
vm["aud_loop"] = 1
L, R = run2(0.6)
vm["aud_stop"] = 1
run2(0.3)
sd = int(SR * 15 / 120)
f1 = np.argmax(np.abs(np.fft.rfft(L[:1024] * np.hanning(1024)))) * SR / 1024
f2 = np.argmax(np.abs(np.fft.rfft(L[4 * sd:4 * sd + 1024] * np.hanning(1024)))) * SR / 1024
C.near(f1, 220, 16, "Step 1 plays the sound on its own note")
C.near(f2, 440, 16, "Step 5, a note an octave up (+12), plays an octave up")

# swing
silence_all()
set_snd(fx, 0, f0=200, terms=[(1, 0.8, 0, 0.01)])
set_pattern(fx, 0, {0: 1, 1: 1, 2: 1, 3: 1})
vm["swing"] = 0.5
vm["aud_loop"] = 1
L, R = run2(0.6)
vm["aud_stop"] = 1
run2(0.3)
on = onsets(L, 0.03)
C.eq([round(o / sd, 2) for o in on[:4]], [0.0, 1.5, 2.0, 3.5], "Swing 50%: the second sixteenth of each eighth half a step late, the first on time")
vm["swing"] = 0

# the original, as it was: left and right from its middle and side
silence_all()
vm["olen"] = 200
vm["orate"] = SR
for i in range(200):
    vm.mem[int(vm["ORIG"]) + i] = 0.3
    vm.mem[int(vm["SIDE"]) + i] = 0.1
vm["aud_orig"] = 1
L, R = run2(0.004)
C.near(L[10], 0.4, 1e-9, "Play Original: the left is its middle plus its side")
C.near(R[10], 0.2, 1e-9, "...the right its middle less its side")
vm["aud_stop"] = 1
run2(0.01)

# capture keeps the side
vm["cap_state"] = 1
vm["play_state"] = 1
fx.block(64, inputs=[[0.5] * 64, [0.1] * 64])
vm["play_state"] = 0
fx.block(64)
C.near(vm.mem[int(vm["SIDE"]) + 10], 0.2, 1e-12, "Capture keeps the side, (L - R) / 2, for where each sound sits")
vm["cap_state"] = 0

# what a project keeps, 1.1: notes, mixer, swing; a 1.0 project opens
vm.mem[int(vm["PITCH"]) + 35] = 7
vm.mem[int(vm["LVOL"]) + 4] = -3
vm.mem[int(vm["LPAN"]) + 4] = 0.25
vm.mem[int(vm["LWID"]) + 4] = 0.6
vm["swing"] = 0.2
data = fx.save()
fx2 = C.load(srate=SR)
fx2.load(data)
v2 = fx2.vm
C.near(v2.mem[int(v2["PITCH"]) + 35], 7, 1e-6, "A project keeps each step's note")
C.ok(abs(v2.mem[int(v2["LVOL"]) + 4] + 3) < 1e-6 and abs(v2.mem[int(v2["LPAN"]) + 4] - 0.25) < 1e-6 and abs(v2.mem[int(v2["LWID"]) + 4] - 0.6) < 1e-6,
     "...each lane's volume, pan and width")
C.near(v2["swing"], 0.2, 1e-6, "...and swing")
old = list(data)
old[0] = 1                                  # what 1.0 wrote: version 1, nothing after the pattern
n10 = 7 + 3 * 16 + 16 * 64 + 16 * 32
old = old[:n10]
fx3 = C.load(srate=SR)
fx3.load(old)
v3 = fx3.vm
C.ok(all(v3.mem[int(v3["PITCH"]) + i] == 0 for i in range(512)) and v3["swing"] == 0, "A 1.0 project opens: every step on its sound's note, straight")
C.eq(snd(fx3, 0)["f0"], snd(fx, 0)["f0"], "...its sounds as they were")
C.eq(v3.mem[int(v3["SND"]) + int(v3["F_FMR"])], 1, "...with FM and the filter off, ready (ratio 1)")

C.done()
