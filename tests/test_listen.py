"""Listening: audio in, equations out. Sounds made from known equations are
listened to, and what comes back is checked against what made them: the
pitch, its fall, every sine's ratio, height and fade, the noise's band,
height and fade. Then loops: the tempo, the steps, which sound is on
which step, and how close the whole comes (the match).

    python3 tests/test_listen.py
"""

import math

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
C.ok(call(fx, "match_score", SR) >= 0.9, "...matching the loop 90% or more")

# two bars
heard = hear_loop(110, bars=2, pats=[{0: 1, 10: 1, 16: 1, 26: 1, 30: 1}, {8: 1, 24: 1}, {i: 0.7 for i in range(0, 32, 4)}])
C.near(vm["heard_bpm"], 110, 0.1, "Two bars at 110 BPM: the tempo")
C.eq(vm["steps"], 32, "Two bars: 32 steps")

# a loop that isn't the original's: what listen gives Play Original and
# Insert is the equation, not the audio
C.ok(int(vm["olen"]) > 0, "The audio listened to stays in memory to compare (Play Original)")

C.done()
