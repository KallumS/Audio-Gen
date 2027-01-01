"""Listening: audio in, equations out. Sounds made from known equations are
listened to, and what comes back is checked against what made them: the
pitch, its fall, every sine's ratio, height and fade, the noise's band,
height and fade. Then loops: the tempo, the steps, which sound is on
which step, and how close the whole comes (the match).

    python3 tests/test_listen.py
"""

import math

import numpy as np

import check as C
from check import call, snd, set_snd, set_pattern, pattern, put_orig

SR = 32000.0
fx = C.load(srate=SR)
vm = fx.vm
K = {n: int(vm[f"K_{n}"]) for n in ("KICK", "SNARE", "HAT", "PAD", "PLUCK", "HEARD")}


def clear_all():
    vm["swing"] = 0          # (what the last listen heard; the next render must be straight)
    for s in range(16):
        call(fx, "snd_clear", s)
        vm.mem[int(vm["SND"]) + s * 64] = 0
        set_pattern(fx, s, {})


def hear_one(name, **kw):
    """Renders one sound from its equation, listens, returns (want, got)."""
    clear_all()
    set_snd(fx, 0, **kw)
    want = snd(fx, 0)
    x = C.render(fx, 0, min(3.0, call(fx, "snd_len", 0)))
    put_orig(fx, x + [0.0] * int(0.1 * SR))
    n = call(fx, "listen", SR, 120)
    C.eq(n, 1, f"{name}: heard as one sound")
    return want, snd(fx, 0)


def rel(got, want, tol, what):
    C.near(got / want, 1, tol, what)


def octaves(got, want, tol, what):
    C.near(math.log2(got / want), 0, tol, what)


# --------------------------------------------------------------------------
# One sound at a time

want, got = hear_one("A pluck", f0=220, terms=[(1, 0.8, 0.002, 0.5), (2, 0.4, 0.002, 0.3), (3, 0.2, 0.002, 0.2)])
rel(got["f0"], 220, 0.005, "Pluck: its pitch, 220 Hz")
C.eq(len(got["terms"]), 3, "Pluck: three sines, no more")
for (r, a, _, d), (gr, ga, gatt, gd) in zip(want["terms"], got["terms"]):
    C.near(gr, r, 0.005, f"Pluck: a harmonic at {r:g} times the pitch")
    rel(ga, a, 0.05, f"Pluck: harmonic {r:g}'s height, {a}")
    rel(gd, d, 0.05, f"Pluck: harmonic {r:g}'s fade, {d} s")
    C.ok(gatt < 0.01, f"Pluck: harmonic {r:g} starts at once (within 10 ms)")
C.eq(got["noise"], 0, "Pluck: no noise where there was none")
C.eq(got["glide"], 0, "Pluck: no fall where there was none")
C.eq(int(got["kind"]), K["PLUCK"], "Pluck: named a pluck")
C.eq(int(got["src"]), 1, "Pluck: marked as heard")

want, got = hear_one("A kick", f0=50, glide=4, gtime=0.04, terms=[(1, 1, 0.0015, 0.3)])
rel(got["f0"], 50, 0.05, "Kick: it settles at 50 Hz")
rel(got["glide"], 4, 0.15, "Kick: it falls from five times that (g = 4)")
rel(got["gtime"], 0.04, 0.15, "Kick: over 40 ms (G)")
C.eq(len(got["terms"]), 1, "Kick: one sine")
rel(got["terms"][0][1], 1, 0.05, "Kick: its height")
rel(got["terms"][0][3], 0.3, 0.05, "Kick: its fade")
C.eq(int(got["kind"]), K["KICK"], "Kick: named a kick")

want, got = hear_one("A snare", f0=200, glide=0.4, gtime=0.02, terms=[(1, 1, 0.001, 0.1), (1.5933, 0.4, 0.001, 0.08)],
                     noise=0.8, nctr=4000, nwid=2.5, natt=0.0005, ndec=0.15)
rel(got["f0"], 200, 0.02, "Snare: its pitch")
C.near(got["terms"][1][0], 1.5933, 0.01, "Snare: its skin's second mode, 1.593 times the first")
rel(got["terms"][0][3], 0.1, 0.1, "Snare: the first mode's fade")
rel(got["terms"][1][3], 0.08, 0.1, "Snare: the second mode's fade")
rel(got["noise"], 0.8, 0.12, "Snare: the noise's height")
octaves(got["nctr"], 4000, 0.33, "Snare: the noise's centre, within a third of an octave")
C.ok(1.6 <= got["nwid"] <= 3.6, f"Snare: the noise's width, 2.5 octaves give or take ({got['nwid']:.2f})")
rel(got["ndec"], 0.15, 0.05, "Snare: the noise's fade")
C.eq(int(got["kind"]), K["SNARE"], "Snare: named a snare")

want, got = hear_one("A hi-hat", f0=4000, terms=[(1, 0.2, 0.0005, 0.04)], noise=0.9, nctr=7000, nwid=1.5, natt=0.0005, ndec=0.05)
rel(got["f0"], 4000, 0.01, "Hi-hat: its metal tone at 4 kHz")
rel(got["noise"], 0.9, 0.15, "Hi-hat: the noise's height")
octaves(got["nctr"], 7000, 0.25, "Hi-hat: the noise's centre")
C.ok(1.0 <= got["nwid"] <= 2.1, f"Hi-hat: the noise's width ({got['nwid']:.2f} of 1.5 octaves)")
rel(got["ndec"], 0.05, 0.1, "Hi-hat: the noise's fade")
C.eq(int(got["kind"]), K["HAT"], "Hi-hat: named a hi-hat")

want, got = hear_one("A pad", f0=261.6, terms=[(1, 0.5, 0.4, 30), (2, 0.3, 0.4, 30)])
C.ok(all(t[3] >= 20 for t in got["terms"]), "Pad: its sines hold")
for (r, a, att, d), (gr, ga, gatt, gd) in zip(want["terms"], got["terms"]):
    rel(gatt, 0.4, 0.15, f"Pad: harmonic {r:g} rises over 0.4 s")
    rel(ga, a, 0.1, f"Pad: harmonic {r:g}'s height")
C.eq(int(got["kind"]), K["PAD"], "Pad: named a pad")

# a sound gated while it still rings (cut, then silence): where it was cut
# is not where it fades
clear_all()
set_snd(fx, 0, f0=220, terms=[(1, 0.8, 0.002, 2.0), (2, 0.4, 0.002, 1.0)])
put_orig(fx, C.render(fx, 0, 0.6) + [0.0] * int(0.3 * SR))
call(fx, "listen", SR, 120)
got = snd(fx, 0)
rel(got["terms"][0][3], 2.0, 0.05, "Gated at 0.6 s: a fade of 2 s is still heard as 2 s")
rel(got["terms"][1][3], 1.0, 0.05, "...and 1 s as 1 s")

# nothing to hear
clear_all()
put_orig(fx, [0.0] * 16000)
C.eq(call(fx, "listen", SR, 120), 0, "Silence: nothing heard")

# --------------------------------------------------------------------------
# Loops: a kick, a snare and a hat on a pattern, at several tempos

KICK = dict(f0=50, glide=4, gtime=0.04, terms=[(1, 1, 0.0015, 0.3)])
SNARE = dict(f0=200, glide=0.4, gtime=0.02, terms=[(1, 0.6, 0.001, 0.1), (1.5933, 0.3, 0.001, 0.08)], noise=0.7, nctr=4000, nwid=2.5, natt=0.0005, ndec=0.12)
HAT = dict(f0=4000, terms=[(1, 0.1, 0.0005, 0.03)], noise=0.5, nctr=8000, nwid=1.5, natt=0.0005, ndec=0.03)
PATS = [{0: 1, 6: 0.8, 8: 1}, {4: 1, 12: 1}, {i: (0.9 if i % 4 == 0 else 0.6) for i in range(0, 16, 2)}]


def hear_loop(bpm, bars=1, pats=PATS):
    clear_all()
    for s, d in enumerate((KICK, SNARE, HAT)):
        set_snd(fx, s, **d)
        set_pattern(fx, s, pats[s])
    vm["steps"] = 16 * bars
    n = int(240 * bars / bpm * SR)
    call(fx, "render_loop", int(vm["REN"]), n, SR, 0, bpm, 2, -1)
    put_orig(fx, list(vm.mem[int(vm["REN"]):int(vm["REN"]) + n]))
    heard = call(fx, "listen", SR, 100)
    return heard


def steps_of(s, thr=0.3):
    return {i for i, v in enumerate(pattern(fx, s)) if v >= thr}


for bpm in (120, 97, 140):
    heard = hear_loop(bpm)
    C.eq(heard, 3, f"{bpm} BPM: three sounds heard")
    C.near(vm["heard_bpm"], bpm, 0.1, f"{bpm} BPM: the tempo")
    C.eq(vm["steps"], 16, f"{bpm} BPM: one bar, 16 steps")
    sounds = [snd(fx, s) for s in range(16)]
    kick = [s for s in range(16) if sounds[s]["used"] and sounds[s]["glide"] > 2 and sounds[s]["f0"] < 80]
    snare = [s for s in range(16) if sounds[s]["used"] and 150 < sounds[s]["f0"] < 250]
    hats = [s for s in range(16) if sounds[s]["used"] and (sounds[s]["nctr"] > 6000 or sounds[s]["f0"] > 1000) and s not in kick + snare]
    C.eq(len(kick), 1, f"{bpm} BPM: one kick, falling from high")
    C.eq(len(snare), 1, f"{bpm} BPM: one snare, at about 200 Hz")
    if kick:
        C.eq(steps_of(kick[0]), {0, 6, 8}, f"{bpm} BPM: the kick on steps 1, 7 and 9")
        rel(sounds[kick[0]]["f0"], 50, 0.15, f"{bpm} BPM: the kick at 50 Hz")
        rel(sounds[kick[0]]["glide"], 4, 0.2, f"{bpm} BPM: the kick's fall")
    if snare:
        C.eq(steps_of(snare[0]), {4, 12}, f"{bpm} BPM: the snare on the backbeat")
        C.ok(sounds[snare[0]]["noise"] > 0.4, f"{bpm} BPM: the snare's noise")
    got = set()
    for h in hats:
        got |= steps_of(h)
    C.ok({2, 10, 14} <= got and got <= set(range(0, 16, 2)), f"{bpm} BPM: the hats on the eighths, and nowhere else {sorted(got)}")
    C.ok(len(set(range(0, 16, 2)) - got) <= 1, f"{bpm} BPM: the hats on (nearly) every eighth, even under the kick and snare {sorted(got)}")
    score = call(fx, "match_score", SR)
    C.ok(score >= 0.85, f"{bpm} BPM: the equations match the loop {score:.2f} (at least 0.85)")

# played by hand: each hit up to 8 ms early or late
import random
random.seed(3)
clear_all()
set_snd(fx, 0, **KICK)
set_snd(fx, 1, **SNARE)
bpm = 120
sd = 15 / bpm * SR
n = int(240 / bpm * SR)
buf = int(vm["REN"])
for i in range(n):
    vm.mem[buf + i] = 0.0
for s, sts in ((0, [0, 6, 8, 10]), (1, [4, 12])):
    for st in sts:
        at = int(st * sd + random.uniform(-0.008, 0.008) * SR) if st else 0
        call(fx, "snd_render_add", s, buf + at, min(n - at, int(0.5 * SR)), 1, 1, 7, SR, n)
put_orig(fx, list(vm.mem[buf:buf + n]))
vm["steps"] = 16
call(fx, "listen", SR, 100)
C.near(vm["heard_bpm"], 120, 0.1, "Played by hand (up to 8 ms out): the tempo is still 120, from the loop's whole bar")
C.eq(steps_of(0), {0, 6, 8, 10}, "...and every hit on its step")

# a loop of one sound keeps its steps
clear_all()
set_snd(fx, 0, f0=45, glide=6, gtime=0.08, terms=[(1, 1, 0.0015, 0.4)])
set_pattern(fx, 0, {0: 1, 8: 1, 11: 0.7})
vm["steps"] = 16
n = int(240 / 140 * SR)
call(fx, "render_loop", int(vm["REN"]), n, SR, 0, 140, 2, -1)
put_orig(fx, list(vm.mem[int(vm["REN"]):int(vm["REN"]) + n]))
C.eq(call(fx, "listen", SR, 100), 1, "A kick alone: one sound")
C.eq(steps_of(0), {0, 8, 11}, "...on all its steps, not just the first")
rel(snd(fx, 0)["glide"], 6, 0.1, "...a deep fall (g = 6 over 80 ms) heard as it is")
rel(snd(fx, 0)["gtime"], 0.08, 0.1, "...and its time")

# a deep kick and a snare: its long fall moves its sound down a band
# from one step to the next, which isn't a new hit
for bpm in (140, 120):
    clear_all()
    set_snd(fx, 0, f0=45, glide=6, gtime=0.08 if bpm == 140 else 0.12, terms=[(1, 1, 0.0015, 0.4)])
    set_snd(fx, 1, f0=200, terms=[(1, 0.6, 0.001, 0.1)], noise=0.7, nctr=4000, nwid=2.5, natt=0.0005, ndec=0.12)
    set_pattern(fx, 0, {0: 1, 8: 1})
    set_pattern(fx, 1, {4: 1, 12: 1})
    vm["steps"] = 16
    n = int(240 / bpm * SR)
    call(fx, "render_loop", int(vm["REN"]), n, SR, 0, bpm, 2, -1)
    put_orig(fx, list(vm.mem[int(vm["REN"]):int(vm["REN"]) + n]))
    call(fx, "listen", SR, 100)
    k = [s for s in range(16) if snd(fx, s)["used"] and snd(fx, s)["glide"] > 3]
    C.eq(len(k), 1, f"A deep kick with a snare, {bpm} BPM: the kick heard falling")
    if k:
        # (at 140 BPM only 0.43 s is clear before the snare, for a fall of 80 ms)
        rel(snd(fx, k[0])["f0"], 45, 0.15, f"...settling at 45 Hz, within 15%, {bpm} BPM")
        C.eq(steps_of(k[0]), {0, 8}, f"...on its two steps only, {bpm} BPM")

# a kick on its own on one step and under a hat on others sounds a little
# different, but it is one sound: one equation, from its clearest hit
clear_all()
set_snd(fx, 0, f0=52, glide=4.5, gtime=0.035, terms=[(1, 1, 0.0015, 0.32)], noise=0.1, nctr=3500, nwid=2, natt=0.0005, ndec=0.006)
set_snd(fx, 1, **SNARE)
set_snd(fx, 2, **HAT)
set_pattern(fx, 0, {0: 1, 7: 0.8, 8: 1, 10: 0.7})
set_pattern(fx, 1, {4: 1, 12: 1, 15: 0.4})
set_pattern(fx, 2, PATS[2])
vm["steps"] = 16
n = int(240 / 118 * SR)
call(fx, "render_loop", int(vm["REN"]), n, SR, 0, 118, 2, -1)
put_orig(fx, list(vm.mem[int(vm["REN"]):int(vm["REN"]) + n]))
C.eq(call(fx, "listen", SR, 100), 3, "A kick alone and under a hat: still three sounds")
C.eq(steps_of(0), {0, 7, 8, 10}, "...the kick on all four of its steps")
rel(snd(fx, 0)["f0"], 52, 0.1, "...at its pitch")
C.eq(steps_of(1), {4, 12, 15}, "...the snare and its ghost note")
C.eq([snd(fx, s)["used"] for s in range(4)], [1, 1, 1, 0], "The sounds heard fill the first lanes, no gaps")
C.eq([int(snd(fx, s)["kind"]) for s in range(3)], [K["KICK"], K["SNARE"], K["HAT"]], "...named a kick, a snare and a hi-hat")
ms = call(fx, "match_score", SR)
C.ok(ms >= 0.9, f"...matching the loop 90% or more ({ms:.3f})")

# four sounds, none an open hat: the third and fourth heard (lanes 3 and 4)
# ring on through each other
clear_all()
set_snd(fx, 0, f0=50, glide=4, gtime=0.04, terms=[(1, 1, 0.0015, 0.15)])
set_snd(fx, 1, f0=200, glide=0.4, gtime=0.02, terms=[(1, 0.6, 0.001, 0.08)], noise=0.7, nctr=4000, nwid=2.5, natt=0.0005, ndec=0.08)
set_snd(fx, 5, f0=880, terms=[(1, 0.6, 0.001, 1.2), (2.756, 0.3, 0.001, 0.8)])
set_snd(fx, 6, f0=392, terms=[(1, 0.6, 0.001, 0.1), (2, 0.3, 0.001, 0.08), (3, 0.2, 0.001, 0.06)])
for s, p in ((0, 0), (1, 4), (5, 8), (6, 12)):
    set_pattern(fx, s, {p: 1})
vm["steps"] = 16
n = int(2 * SR)
call(fx, "render_loop", int(vm["REN"]), n, SR, 0, 120, 1, -1)
put_orig(fx, list(vm.mem[int(vm["REN"]):int(vm["REN"]) + n]))
C.eq(call(fx, "listen", SR, 100), 4, "A kick, a snare, a bell and a pluck: four sounds")
C.eq([call(fx, "chokes", a, b) for a, b in ((2, 3), (3, 2))], [0, 0], "...and those in lanes 3 and 4 don't stop each other")

# never much louder than the audio: a high ringing sound, then a kick. The
# ping, tried at other notes, was fitted by its faint edges to the kick, and
# came back up to 100 dB too loud
PING = dict(f0=2500, terms=[(1, 0.5, 0.0005, 0.3)])
SHORT = dict(f0=50, glide=4, gtime=0.04, terms=[(1, 1, 0.0015, 0.12)])


def level(buf, n):
    return math.sqrt(sum(v * v for v in vm.mem[buf:buf + n]) / n)


# (the bell, with a louder kick coming in under it, is misread as rising
# slowly: faint in its first 30 ms, it was turned up to make up, then
# swelled to 11 dB too loud)
BELL = dict(f0=880, terms=[(1, 0.1, 0.0005, 0.5), (2.756, 0.05, 0.0005, 0.5)])
for name, first, a, b, within, match in (("ping", PING, 0, 8, 3, 0.92), ("quiet bell", BELL, 4, 6, 6, 0.87)):
    clear_all()
    set_snd(fx, 0, **first)
    set_snd(fx, 1, **SHORT)
    set_pattern(fx, 0, {a: 1})
    set_pattern(fx, 1, {b: 1})
    vm["steps"] = 16
    n = int(2 * SR)
    call(fx, "render_loop", int(vm["REN"]), n, SR, 0, 120, 1, -1)
    put_orig(fx, list(vm.mem[int(vm["REN"]):int(vm["REN"]) + n]))
    call(fx, "listen", SR, 100)
    ms = call(fx, "match_score", SR)       # (leaves the loop as heard in REN)
    db = 20 * math.log10(level(int(vm["REN"]), n) / level(int(vm["ORIG"]), n))
    C.near(db, 0, within, f"A {name} on step {a + 1} and a kick on {b + 1}: heard as loud as they were, within {within} dB ({db:.1f})")
    C.ok(ms >= match, f"...matching {match * 100:.0f}% or more ({ms:.3f})")
    C.ok(all(snd(fx, s)["gain"] <= 4 for s in range(16)), "...no gain over what Undo and a project keep (4)")

# a bell with a louder snare a step later, fitted poorly as one sound: held to
# what is new, it has no hit at all. Heard roughly is better than not heard
clear_all()
n = int(2 * SR)
t = np.arange(n) / SR
F = np.fft.rfft(np.random.default_rng(10).normal(size=n))
f = np.fft.rfftfreq(n, 1 / SR)
F[(f < 1500) | (f > 7000)] = 0
hiss = np.fft.irfft(F, n)
snare = (0.6 * hiss / np.abs(hiss).max() + 0.5 * np.sin(2 * np.pi * 200 * t)) * np.exp(-t / 0.08)
bell = 0.25 * (np.sin(2 * np.pi * 880 * t) + 0.5 * np.sin(2 * np.pi * 880 * 2.756 * t)) * np.exp(-t / 0.5)
x = np.zeros(n)
x[16000:] += bell[:n - 16000]
x[20000:] += snare[:n - 20000]
put_orig(fx, x.tolist())
C.ok(call(fx, "listen", SR, 100) >= 1, "A bell and a louder snare just after it: something is heard")

# two bars
heard = hear_loop(110, bars=2, pats=[{0: 1, 10: 1, 16: 1, 26: 1, 30: 1}, {8: 1, 24: 1}, {i: 0.7 for i in range(0, 32, 4)}])
C.near(vm["heard_bpm"], 110, 0.1, "Two bars at 110 BPM: the tempo")
C.eq(vm["steps"], 32, "Two bars: 32 steps")

# a loop that isn't the original's: what listen gives Play Original and
# Insert is the equation, not the audio
C.ok(int(vm["olen"]) > 0, "The audio listened to stays in memory to compare (Play Original)")

# --------------------------------------------------------------------------
# 1.1: a bassline's notes, swing, where each sound sits, long recordings,
# one sound heard as two


def render_to_orig(bpm, bars=1, stereo=False, sr=SR):
    vm["steps"] = 16 * bars
    n = int(240 * bars / bpm * sr)
    if stereo:
        call(fx, "render_loop_st", int(vm["REN"]), n, sr, 0, bpm, 2)
        st = list(vm.mem[int(vm["REN"]):int(vm["REN"]) + 2 * n])
        L, R = st[0::2], st[1::2]
        put_orig(fx, [(a + b) / 2 for a, b in zip(L, R)])
        side = int(vm["SIDE"])
        for i, (a, b) in enumerate(zip(L, R)):
            vm.mem[side + i] = (a - b) / 2
    else:
        call(fx, "render_loop", int(vm["REN"]), n, sr, 0, bpm, 2, -1)
        put_orig(fx, list(vm.mem[int(vm["REN"]):int(vm["REN"]) + n]))
        side = int(vm["SIDE"])
        for i in range(n):
            vm.mem[side + i] = 0.0


# a bassline: one sound at six notes, with a hi-hat on the eighths
clear_all()
BASS = dict(f0=55, terms=[(1, 0.8, 0.003, 0.25), (2, 0.4, 0.003, 0.15), (3, 0.25, 0.003, 0.1)])
set_snd(fx, 0, **BASS)
set_snd(fx, 1, **HAT)
NOTES = {0: 0, 3: 3, 6: 7, 8: -2, 11: 5, 14: 10}
set_pattern(fx, 0, {i: 1 for i in NOTES}, notes=NOTES)
set_pattern(fx, 1, {i: 1 for i in range(0, 16, 2)})
render_to_orig(120)
call(fx, "listen", SR, 100)
bass = [s for s in range(16) if snd(fx, s)["used"] and snd(fx, s)["glide"] < 0.1 and snd(fx, s)["noise"] == 0]
C.eq(len(bass), 1, "A bassline at six notes: one sound, not six")
if bass:
    b = bass[0]
    got = {i: C.notes(fx, b)[i] + round(12 * math.log2(snd(fx, b)["f0"] / 55)) for i in steps_of(b, 0.15)}
    C.eq(sorted(steps_of(b, 0.15)), sorted(NOTES), "...on its six steps")
    C.eq(got, {i: float(v) for i, v in NOTES.items()}, "...each at its note, to the semitone")
h = [s for s in range(16) if snd(fx, s)["used"] and snd(fx, s)["f0"] > 1000]
C.ok(h and not any(C.notes(fx, h[0])), "The hat (more noise than tone) keeps one note")

# swing: a hat on every sixteenth, swung
for sw in (0.33, 0.5):
    clear_all()
    set_snd(fx, 0, **KICK)
    set_snd(fx, 1, **HAT)
    set_pattern(fx, 0, {0: 1, 8: 1})
    set_pattern(fx, 1, {i: (0.9 if i % 2 == 0 else 0.6) for i in range(16)})
    vm["swing"] = sw
    render_to_orig(110)
    vm["swing"] = 0
    call(fx, "listen", SR, 100)
    C.near(vm["swing"], sw, 0.03, f"Swung {int(sw * 100)}%: the swing heard")
    C.near(vm["heard_bpm"], 110, 0.1, f"...the tempo still")
    h = [s for s in range(16) if snd(fx, s)["used"] and (snd(fx, s)["nctr"] > 6000 or snd(fx, s)["f0"] > 1000)]
    C.ok(h and steps_of(h[0]) == set(range(16)), f"...every sixteenth on its step, swung ones too")
    # (hats on every sixteenth leave each hat 90 ms: its own fade is the hard
    # part, so the match is lower than for eighths; the steps and swing are exact)
    ms = call(fx, "match_score", SR)
    C.ok(ms >= 0.7, f"...and the equations, swung, match 70% or more ({ms:.3f})")
vm["swing"] = 0
clear_all()
set_snd(fx, 0, **KICK)
set_snd(fx, 1, **HAT)
set_pattern(fx, 0, {0: 1, 8: 1})
set_pattern(fx, 1, {i: 0.8 for i in range(16)})
render_to_orig(110)
call(fx, "listen", SR, 100)
C.eq(vm["swing"], 0, "Straight sixteenths: no swing heard")

# the match in parts: each says one thing, and only that. The loop against
# itself, then with one thing changed
PSR = 16000.0          # (a lower rate and a quick bar: this is a lot of sums)
PARTS = ("heard_rhythm", "heard_pitch", "heard_tone", "heard_stereo")
TONE = dict(f0=440, terms=[(1, 0.6, 0.002, 0.3), (2, 0.2, 0.002, 0.2)])


def parts():
    call(fx, "match_parts", PSR)
    return [vm[k] for k in PARTS]


def parts_loop():
    clear_all()
    vm["steps"] = 16
    vm["swing"] = 0
    for s, d in enumerate((KICK, SNARE, dict(HAT, nctr=5500), TONE)):
        set_snd(fx, s, **d)
    for s in range(3):
        set_pattern(fx, s, PATS[s])
    set_pattern(fx, 3, {0: 1, 6: 1, 10: 1}, notes={0: 0, 6: 3, 10: 7})
    for k, p in enumerate((0, -0.4, 0.6, 0.5)):
        vm.mem[int(vm["LPAN"]) + k] = p


parts_loop()
render_to_orig(240, stereo=True, sr=PSR)
vm["heard_bpm"], vm["heard_offset"], vm["hits_n"] = 240, 0, 9
same = parts()
C.ok(min(same) >= 0.93, f"The loop against itself: rhythm, pitch, tone and stereo all 93% or more {[round(x, 2) for x in same]}")
for s in range(4):
    b = int(vm["PAT"]) + s * 32
    vm.mem[b:b + 16] = type(vm.mem)("d", list(vm.mem[b + 13:b + 16]) + list(vm.mem[b:b + 13]))
    b = int(vm["PITCH"]) + s * 32
    vm.mem[b:b + 16] = type(vm.mem)("d", list(vm.mem[b + 13:b + 16]) + list(vm.mem[b:b + 13]))
p = parts()
C.ok(p[0] < 0.4, f"Every hit three steps late: the rhythm is wrong ({p[0]:.2f})")
C.ok(p[2] > 0.9 and p[3] > 0.9, f"...the tone and stereo still right ({p[2]:.2f}, {p[3]:.2f})")
parts_loop()
for i in range(16):
    vm.mem[int(vm["PITCH"]) + 96 + i] += 5
p = parts()
C.ok(p[1] < 0.5, f"The tune a fourth up: the pitch is wrong ({p[1]:.2f})")
C.ok(p[0] > 0.85 and p[3] > 0.8, f"...the rhythm and stereo still right ({p[0]:.2f}, {p[3]:.2f})")
parts_loop()
for s in range(4):
    vm.mem[int(vm["SND"]) + s * 64 + 59] = 500
    vm.mem[int(vm["SND"]) + s * 64 + 60] = 0.707
p = parts()
C.ok(p[2] < 0.75, f"Every sound through a low-pass at 500 Hz: the tone is wrong ({p[2]:.2f})")
C.ok(p[1] > 0.85, f"...the pitch still right ({p[1]:.2f})")
parts_loop()
for k in range(4):
    vm.mem[int(vm["LPAN"]) + k] *= -1
p = parts()
C.ok(p[3] < 0.75, f"Left and right swapped: the stereo is wrong ({p[3]:.2f})")
C.ok(all(abs(p[k] - same[k]) < 0.02 for k in range(3)), "...and nothing else changes")
parts_loop()
for k in range(4):
    vm.mem[int(vm["LVOL"]) + k] = -12
p = parts()
C.ok(all(abs(p[k] - same[k]) < 0.02 for k in range(4)), "All of it 12 dB quieter: no part changes")
for k in range(16):
    vm.mem[int(vm["LPAN"]) + k] = 0
    vm.mem[int(vm["LVOL"]) + k] = 0
# two busy patterns overlap a good deal by chance alone
clear_all()
set_snd(fx, 0, **SNARE)
set_pattern(fx, 0, {i: 1 for i in range(16) if i not in (1, 5, 6, 11)})
render_to_orig(240, sr=PSR)
vm["hits_n"] = 12
C.ok(parts()[0] > 0.95, "A busy rhythm against itself: right")
set_pattern(fx, 0, {i: 1 for i in range(16) if i not in (2, 8, 9, 14)})
C.ok(parts()[0] < 0.5, f"...against another as busy: wrong, not half right ({vm['heard_rhythm']:.2f})")
# nothing to compare, nothing said
clear_all()
set_snd(fx, 0, noise=0.6, nctr=5500, nwid=1.0, natt=0.0005, ndec=0.05)
set_pattern(fx, 0, {0: 1})
render_to_orig(240, sr=PSR)
vm["hits_n"] = 1
C.eq(parts()[:2] + parts()[3:], [-1, -1, -1], "One hiss in mono: no rhythm, no pitch, no stereo to score")

# where each sound sits
clear_all()
set_snd(fx, 0, **KICK)
set_snd(fx, 1, **SNARE)
set_snd(fx, 2, **HAT)
for s in range(3):
    set_pattern(fx, s, PATS[s])
for k, p in ((0, 0), (1, -0.4), (2, 0.6)):
    vm.mem[int(vm["LPAN"]) + k] = p
render_to_orig(120, stereo=True)
for k in range(16):
    vm.mem[int(vm["LPAN"]) + k] = 0
call(fx, "listen", SR, 100)
sounds = [snd(fx, s) for s in range(16)]
pans = {}
for s in range(16):
    if not sounds[s]["used"]:
        continue
    kind = "kick" if sounds[s]["glide"] > 2 else "snare" if 150 < sounds[s]["f0"] < 250 else "hat"
    pans[kind] = vm.mem[int(vm["LPAN"]) + s]
C.near(pans.get("kick", 9), 0, 0.06, "Panned: the kick heard in the middle")
C.near(pans.get("snare", 9), -0.4, 0.08, "...the snare 40% left")
C.near(pans.get("hat", 9), 0.6, 0.08, "...the hat 60% right")
vm["olen"] = vm["olen"]

# a long recording (more than 1.0's 20 seconds): the same bar, 12 times
clear_all()
set_snd(fx, 0, **KICK)
set_snd(fx, 1, **SNARE)
for s in range(2):
    set_pattern(fx, s, PATS[s])
vm["steps"] = 16
n = int(2.0 * SR)
call(fx, "render_loop", int(vm["REN"]), n, SR, 0, 120, 2, -1)
bar = list(vm.mem[int(vm["REN"]):int(vm["REN"]) + n])
put_orig(fx, bar * 12)
side = int(vm["SIDE"])
call(fx, "listen", SR, 100)
C.eq(int(vm["olen"]), 24 * int(SR), "24 seconds heard, all of it")
C.near(vm["heard_bpm"], 120, 0.1, "...its tempo")
k = [s for s in range(16) if snd(fx, s)["used"] and snd(fx, s)["glide"] > 2]
C.ok(k and steps_of(k[0]) == {0, 6, 8}, "...its bar's steps, from twelve times round")
C.ok(int(vm["ORIGMAX"]) / 48000 >= 85, "Up to 87 seconds at 48 kHz can be listened to")

# one sound heard two ways is one sound
set_snd(fx, 0, f0=4000, terms=[(1, 0.3, 0.0005, 0.04), (1.342, 0.25, 0.0005, 0.04), (1.783, 0.25, 0.0005, 0.04)], noise=0.25, nctr=8000, nwid=1.5, natt=0.0005, ndec=0.05)
set_snd(fx, 1, f0=4000, terms=[(1, 0.2, 0.0005, 0.04), (1.342, 0.15, 0.0005, 0.04), (1.783, 0.15, 0.0005, 0.04)], noise=0.3, nctr=8000, nwid=1.5, natt=0.0005, ndec=0.05)
C.eq(call(fx, "same_sound", 0, 1, SR), 1, "A hat fitted once with its tones louder, once its noise: one sound")
set_snd(fx, 0, **BASS)
set_snd(fx, 1, f0=82.4, terms=BASS["terms"])
C.eq(call(fx, "same_sound", 0, 1, SR), 1, "A bass at two notes (A1 and E2): one sound")
set_snd(fx, 1, f0=110, terms=[(1, 0.8, 0.003, 1.5), (2, 0.4, 0.003, 1.2), (3, 0.25, 0.003, 1.0)])
C.eq(call(fx, "same_sound", 0, 1, SR), 0, "...but not a sound that rings six times as long")
set_snd(fx, 0, **KICK)
set_snd(fx, 1, **SNARE)
C.eq(call(fx, "same_sound", 0, 1, SR), 0, "A kick and a snare: two")
set_snd(fx, 0, **SNARE)
set_snd(fx, 1, **HAT)
C.eq(call(fx, "same_sound", 0, 1, SR), 0, "A snare and a hat: two")

# 1.6: full loops, as Generate makes them (sixteen lanes): what the first
# sounds don't explain is listened to again. 1.5 heard 2.3 sounds in these and
# matched them 65%, the worst 50%
scores, heard, drift = [], [], []
for seed in range(1, 14):     # (13: one with a fit refused after its picture was made)
    clear_all()
    vm["steps"] = 16
    call(fx, "gen_loop", seed)
    render_to_orig(120)
    call(fx, "listen", SR, 100)
    heard.append(sum(snd(fx, s)["used"] > 0 for s in range(16)))
    # what it scored its tries with is the loop it ends with, worked out afresh
    # (a refused fit's loudness, left on a sound's old picture, played it 12 dB
    # too loud while the score said all was well)
    thought = vm["again_last"]
    call(fx, "again_setup", SR)
    drift.append(abs(call(fx, "again_score", SR) - thought))
    scores.append(call(fx, "match_score", SR))
    C.near(vm["heard_bpm"], 120, 0.1, f"Generate's loop {seed}: its tempo")
C.ok(sum(scores) / 13 >= 0.76, f"Thirteen full loops from Generate: matched 76% or more on average ({sum(scores) / 13:.3f})")
C.ok(min(scores) >= 0.68, f"...none under 68% ({min(scores):.3f})")
C.ok(max(drift) < 0.002, f"...each as close as listening thought it was (within {max(drift):.4f})")
C.ok(sum(heard) / 13 >= 5, f"...five sounds or more heard on average ({sum(heard) / 13:.1f})")

# a bell with a louder snare over it: the bell rings on, and isn't struck again
clear_all()
set_snd(fx, 0, f0=880, terms=[(1, 0.35, 0.001, 1.2), (2.756, 0.15, 0.001, 0.8)])
set_snd(fx, 1, **SNARE)
set_pattern(fx, 0, {0: 1})
set_pattern(fx, 1, {1: 1, 8: 1})
render_to_orig(120)
call(fx, "listen", SR, 100)
b = [s for s in range(16) if snd(fx, s)["used"] and abs(snd(fx, s)["f0"] - 880) < 9]
n = [s for s in range(16) if snd(fx, s)["used"] and 180 < snd(fx, s)["f0"] < 230]
C.ok(len(b) == 1 and steps_of(b[0], 0.01) == {0}, "A bell with a snare over it: struck once, as it was")
C.ok(len(n) == 1 and steps_of(n[0], 0.01) == {1, 8}, "...and the snare twice")
ms = call(fx, "match_score", SR)
C.ok(ms >= 0.88, f"...matching 88% or more ({ms:.3f}; 1.5: 0.818)")

# the quick rendering the second listening is scored with is the sound's own
clear_all()
set_snd(fx, 0, **KICK)
set_snd(fx, 1, **BASS)
for s, name in ((0, "a kick"), (1, "a bass")):
    a, m = int(vm["REN"]), int(SR / 2)
    for i in range(m):
        vm.mem[a + i] = 0.0          # (it adds to what is there)
    call(fx, "again_render", s, a, m, 1, SR)
    quick = list(vm.mem[a:a + m])
    set_pattern(fx, s, {0: 1})
    call(fx, "render_loop", a, m, SR, 0, 30, 1, 1 - s)   # (the other left out)
    full = list(vm.mem[a:a + m])
    off = sum((x - y) ** 2 for x, y in zip(quick, full)) / sum(y * y for y in full)
    C.ok(off < 0.01, f"Rendered quickly, {name} is itself within 20 dB ({10 * math.log10(off + 1e-20):.0f} dB)")

# each sound placed by what is its own, though others land with it
clear_all()
set_snd(fx, 0, **KICK)
set_snd(fx, 1, **HAT)
set_pattern(fx, 0, {0: 1, 8: 1})
set_pattern(fx, 1, {i: 1 for i in range(0, 16, 4)})
for k, v in enumerate((-0.5, 0.7)):
    vm.mem[int(vm["LPAN"]) + k] = v
render_to_orig(120, stereo=True)
for k in range(2):
    vm.mem[int(vm["LPAN"]) + k] = 0
call(fx, "listen", SR, 100)
for what, want, mine in (("kick", -0.5, lambda d: d["f0"] < 80), ("hat", 0.7, lambda d: d["f0"] > 1000 or d["nctr"] > 6000)):
    at = [vm.mem[int(vm["LPAN"]) + s] for s in range(16) if snd(fx, s)["used"] and mine(snd(fx, s))]
    C.ok(at and abs(at[0] - want) < 0.1, f"A kick left and a hat right, struck together: the {what} at {want} {at}")

C.done()
