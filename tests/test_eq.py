"""The equation: the generator (a loop is a number), every kind as it is
calculated, the lanes, Vary, the history, the closed form measured
against what it promises, the noise's band and loudness, and the
equation written out.

    python3 tests/test_eq.py
"""

import math

import numpy as np

import check as C
from check import call, snd, set_snd, pattern

SR = 16000.0
fx = C.load(srate=SR)
vm = fx.vm
K = {n: int(vm[f"K_{n}"]) for n in ("ANY", "KICK", "SNARE", "HAT", "TOM", "PLUCK", "BELL", "BASS", "PAD",
                                      "KEYS", "ZAP", "CLAP", "RIM", "COWBELL", "CYMBAL", "SHAKER", "OPENHAT", "HEARD")}


def state():
    return [snd(fx, s) for s in range(16)], [pattern(fx, s) for s in range(16)]


def dominant(x, sr=SR):
    """The loudest frequency in x, from its spectrum (parabolic)."""
    x = np.asarray(x) * np.hanning(len(x))
    m = np.abs(np.fft.rfft(x, 8 * len(x)))
    b = int(np.argmax(m[1:])) + 1
    a, c, d = np.log(m[b - 1] + 1e-30), np.log(m[b] + 1e-30), np.log(m[b + 1] + 1e-30)
    p = 0.5 * (a - d) / (a - 2 * c + d)
    return (b + p) * sr / (8 * len(x))


# --------------------------------------------------------------------------
# A loop is a number

vm["steps"] = 16
call(fx, "gen_loop", 4242)
a = state()
call(fx, "gen_loop", 777)
b = state()
call(fx, "gen_loop", 4242)
c = state()
C.ok(a == c, "The same number makes the same loop: every sound and every step")
C.ok(a != b, "Another number makes another loop")
C.eq(vm["loop_seed"], 4242, "The loop remembers its number")
C.ok(0 <= vm["loop_key"] <= 11, "The loop has a key")

# the lanes: a drum machine's kit
roles = [int(call(fx, "lane_role", s)) for s in range(16)]
C.eq(roles[:6], [K["KICK"], K["SNARE"], K["HAT"], K["OPENHAT"], K["CLAP"], K["RIM"]],
     "The kit's first six lanes: kick, snare, closed hat, open hat, clap, rim")
C.eq(roles[6:9], [K["TOM"]] * 3, "Three toms")
C.eq(roles[9:12], [K["CYMBAL"], K["SHAKER"], K["COWBELL"]], "Cymbal, shaker, cowbell")
C.eq(roles[12], K["BASS"], "Lane 13 the bass")
C.eq((call(fx, "chokes", 2, 3), call(fx, "chokes", 3, 2)), (1, 1), "The closed and open hats stop each other")
C.eq([(a, b) for a in range(16) for b in range(16) if a != b and call(fx, "chokes", a, b)], [(2, 3), (3, 2)], "...and no other two lanes of the kit do")

# over many numbers: kick and snare always play, others rest now and then,
# never all sixteen
plays = [0] * 16
total = 40
for seed in range(1, total + 1):
    call(fx, "gen_loop", seed)
    for s in range(16):
        if any(pattern(fx, s)):
            plays[s] += 1
C.eq(plays[0], total, "The kick plays in every loop")
C.eq(plays[1], total, "The snare plays in every loop")
C.ok(all(0 < p < total for p in plays[3:]), f"Every other lane rests in some loops and plays in others {plays}")
C.ok(sum(plays) / total < 10, f"About {sum(plays) / total:.1f} lanes play in a loop, never a wall of sixteen")

# kinds: each lane's Any becomes its role (or one near it)
call(fx, "gen_loop", 31)
for s, want in ((0, (K["KICK"], K["TOM"])), (2, (K["HAT"],)), (3, (K["OPENHAT"],)), (9, (K["CYMBAL"],)),
                (12, (K["BASS"],)), (13, (K["PLUCK"], K["KEYS"])), (14, (K["BELL"], K["PAD"]))):
    C.ok(int(snd(fx, s)["kind"]) in want, f"Lane {s + 1} on Any makes its kind")

# Generate Makes: a chosen kind is made, whatever the lane
W = int(vm["WANT"])
vm.mem[W + 5] = K["BELL"]
call(fx, "gen_loop", 31)
C.eq(int(snd(fx, 5)["kind"]), K["BELL"], "A lane set to Bell makes a bell")
vm.mem[W + 5] = 0

# Keep: a kept lane is left alone, and the others still come out the same
call(fx, "gen_loop", 31)
others = [snd(fx, s) for s in range(16) if s != 1]
call(fx, "gen_loop", 50)
held = snd(fx, 1)
vm.mem[int(vm["KEEP"]) + 1] = 1
call(fx, "gen_loop", 31)
C.eq(snd(fx, 1), held, "A kept lane keeps its sound when a new number is generated")
C.eq([snd(fx, s) for s in range(16) if s != 1], others, "...and the other lanes are what that number makes anyway")
vm.mem[int(vm["KEEP"]) + 1] = 0

# --------------------------------------------------------------------------
# The kinds, as they are calculated


def make(kind, seed=5, s=0):
    call(fx, "gen_sound", s, kind, seed, 9)
    return snd(fx, s)


def ratios(d):
    return [round(t[0], 4) for t in d["terms"]]


def note_of(f):
    return 69 + 12 * math.log2(f / 440)


PENT = {0, 3, 5, 7, 10}
for kind in ("TOM", "PLUCK", "BELL", "BASS", "PAD", "KEYS", "ZAP"):
    ok = True
    for seed in range(1, 12):
        d = make(K[kind], seed, s=6 if kind == "TOM" else 0)
        n = note_of(d["f0"])
        ok &= abs(n - round(n)) < 1e-6 and (round(n) - 9) % 12 in PENT
    C.ok(ok, f"{kind.title()}: always a note of the loop's minor pentatonic, never a random pitch")

d = make(K["SNARE"])
C.eq(ratios(d)[:3], [1.0, 1.5933, 2.1355], "Snare: a drum skin's modes, the Bessel zeros 2.4048, 3.8317, 5.1356 as ratios")
C.ok(d["noise"] >= 0.6, "Snare: a burst of noise")
d = make(K["KICK"])
C.ok(2 <= d["glide"] <= 6 and 42 <= d["f0"] <= 62, f"Kick: 42-62 Hz, falling from 3-7 times that ({d['f0']:.1f} Hz, x{1 + d['glide']:.1f})")
church = None
bar = None
for seed in range(1, 30):
    d = make(K["BELL"], seed)
    r = ratios(d)
    if r[:3] == [0.5, 1.0, 1.183]:
        church = d
    if r[:2] == [1.0, 2.756]:
        bar = d
C.ok(church is not None and ratios(church) == [0.5, 1.0, 1.183, 1.506, 2.0, 2.514, 2.662, 3.011],
     "Bell: a church bell's hum, prime, tierce, quint, nominal and above")
C.ok(bar is not None and ratios(bar) == [1.0, 2.756, 5.404, 8.933], "Bell: or a free bar's modes, 1 : 2.756 : 5.404 : 8.933")
# a bell rings as its metal does: bronze, higher partials shorter
fades = [t[3] for t in church["terms"]]
f = church["f0"]
C.near(fades[1], call(fx, "mat_dec", 2, f), 1e-9, "Bell: each partial fades as bronze does at its frequency (Instrument Creator's law)")
C.ok(fades[7] < fades[1], "Bell: the higher partials ring shorter")
# the decay law itself: T60 = 1 / (1/t_max + f eta(f) / 2.2), D = T60 / 6.9078
for m, eta, q, tmax in ((0, 0.0003, 0.1, 16), (2, 0.0004, 0.1, 20), (6, 0.006, 0.4, 3)):
    for fr in (200.0, 1000.0, 4000.0):
        want = 1 / (1 / tmax + fr * eta * (fr / 1000) ** q / 2.2) / 6.9078
        C.near(call(fx, "mat_dec", m, fr), want, 1e-9, f"Material {m} at {fr:.0f} Hz: Instrument Creator's decay law")
keys = [make(K["KEYS"], sd) for sd in range(1, 20)]
ep = [d for d in keys if any(abs(t[0] - 6.267) < 1e-9 for t in d["terms"])]
C.ok(ep, "Keys: an electric piano's tine at 6.267 times the pitch, a clamped bar's second mode")
organ = [d for d in keys if all(t[3] >= 20 for t in d["terms"])]
C.ok(organ and all(t[0] in (0.5, 1, 1.5, 2, 3, 4, 5, 6, 8) for t in organ[0]["terms"]), "Keys: or an organ's drawbars, held")
d = make(K["COWBELL"])
C.eq(ratios(d)[:2], [1.0, 1.4815], "Cowbell: the 808's two tones, 540 and 800 Hz apart in ratio")
# a plucked string's missing harmonics
gaps = False
for seed in range(1, 30):
    d = make(K["PLUCK"], seed)
    r = [int(round(x)) for x in ratios(d)]
    if r and r != list(range(1, len(r) + 1)):
        miss = sorted(set(range(1, r[-1] + 1)) - set(r))
        m0 = miss[0]
        gaps = all(x % m0 == 0 for x in miss) and all(x % m0 != 0 for x in r)
        if gaps:
            break
C.ok(gaps, "Pluck: plucked at 1/m of the string, every m-th harmonic is missing")
d = make(K["PLUCK"], 3)
fades = [t[3] for t in d["terms"]]
C.ok(all(fades[i] > fades[i + 1] for i in range(len(fades) - 1)), "Pluck: the higher harmonics die sooner")
d = make(K["PAD"])
C.ok(all(t[2] >= 0.2 and t[3] >= 20 for t in d["terms"]), "Pad: rises slowly and holds")
d = make(K["HAT"])
C.ok(d["noise"] > 0.5 and d["ndec"] < 0.1, "Closed hat: high noise, short")
d = make(K["OPENHAT"])
C.ok(d["ndec"] > 0.2, "Open hat: rings longer")
d = make(K["CLAP"])
C.ok(not d["terms"] and 1000 <= d["nctr"] <= 1600 and d["natt"] > 0.003, "Clap: a band of noise around 1.2 kHz that swells a little")
d = make(K["SHAKER"])
C.ok(not d["terms"] and d["natt"] > 0.005 and d["nctr"] >= 6000, "Shaker: high noise that swells and stops")
d = make(K["CYMBAL"])
C.ok(len(d["terms"]) == 8 and d["nctr"] >= 6000, "Cymbal: a cloud of metal modes and bright noise")

# patterns
call(fx, "gen_sound", 0, K["KICK"], 8, 0)
for seed in range(1, 20):
    call(fx, "gen_pattern", 0, K["KICK"], seed, 16)
    if not pattern(fx, 0)[0]:
        break
C.ok(all((call(fx, "gen_pattern", 0, K["KICK"], sd, 16), pattern(fx, 0)[0])[1] > 0 for sd in range(1, 20)),
     "A kick always starts the bar")
ok = True
for sd in range(1, 20):
    call(fx, "gen_pattern", 1, K["SNARE"], sd, 16)
    p = pattern(fx, 1)
    ok &= p[4] == 1 and p[12] == 1
C.ok(ok, "A snare is always on the backbeat (beats 2 and 4)")
vm["steps"] = 32
call(fx, "gen_pattern", 1, K["SNARE"], 3, 32)
p = pattern(fx, 1)
C.ok(p[29] > 0 and p[30] > 0 and p[31] > 0, "Over two bars the snare ends with a fill")
vm["steps"] = 16
# Euclid's rhythms
for k, n, want in ((3, 8, [1, 0, 0, 1, 0, 0, 1, 0]), (5, 16, None)):
    got = [int(call(fx, "euclid_on", i, k, n, 0)) for i in range(n)]
    if want:
        C.eq(got, want, f"E({k},{n}) is the tresillo")
    C.eq(sum(got), k, f"E({k},{n}) has {k} hits")

# --------------------------------------------------------------------------
# Vary

set_snd(fx, 0, f0=220, terms=[(1, 1, 0.002, 0.5), (2, 0.5, 0.002, 0.3), (2.76, 0.3, 0.002, 0.2), (3, 0.2, 0.002, 30)], noise=0.2, nctr=3000, nwid=2, ndec=0.1)
vm.mem[int(vm["SND"]) + 1] = K["PLUCK"]
before = snd(fx, 0)
call(fx, "vary_sound", 0, 11)
after = snd(fx, 0)
call(fx, "vary_sound", 0, 11)
C.ok(after != before, "Vary changes the numbers")
C.eq([t[0] for t in after["terms"]][:2] + [after["terms"][3][0]], [1.0, 2.0, 3.0], "Vary keeps whole-number harmonics whole")
C.ok(after["terms"][2][0] != 2.76, "Vary moves an inharmonic ratio")
C.eq(after["f0"], 220, "Vary keeps a pitched sound's note")
C.eq(after["terms"][3][3], 30, "Vary leaves a held part held")
C.eq(after["src"], 2, "A varied sound is marked as edited")
set_snd(fx, 0, f0=220, terms=[(1, 1, 0.002, 0.5), (2, 0.5, 0.002, 0.3), (2.76, 0.3, 0.002, 0.2), (3, 0.2, 0.002, 30)], noise=0.2, nctr=3000, nwid=2, ndec=0.1)
vm.mem[int(vm["SND"]) + 1] = K["PLUCK"]
call(fx, "vary_sound", 0, 11)
C.eq(snd(fx, 0), after, "The same sound varied with the same number gives the same result")

# --------------------------------------------------------------------------
# The history

call(fx, "gen_loop", 1)
call(fx, "hist_reset", '"New"')
one = state()
call(fx, "gen_loop", 2)
call(fx, "hist_push", '"Generate 2"')
two = state()
C.eq(vm.getstr(call(fx, "undo_name")), "Generate 2", "Undo is named for the step")
call(fx, "hist_undo")
C.eq(state(), one, "Undo puts every sound and step back")
call(fx, "hist_redo")
C.eq(state(), two, "Redo brings them again")
for i in range(70):
    call(fx, "gen_loop", 100 + i)
    call(fx, "hist_push", '"G"')
n = 0
while call(fx, "hist_undo"):
    n += 1
C.eq(n, 63, "The history keeps the last 64 steps")

# --------------------------------------------------------------------------
# The closed form, measured

set_snd(fx, 0, f0=440, terms=[(1, 0.8, 0.0, 0.25)])
x = C.render(fx, 0, 0.5)
C.near(max(abs(v) for v in x[:200]), 0.8, 0.02, "A sine starts at its height a")
C.near(dominant(x[:4000]), 440, 1, "...at its pitch f0 (440 Hz)")
# e^(-t/D): at t = D it is a third of where it started
seg = lambda t: max(abs(v) for v in x[int(t * SR):int(t * SR) + 80])
C.near(seg(0.25) / seg(0.0), math.exp(-1), 0.02, "It fades by e^(-t/D): at t = D, 37% of its height")
set_snd(fx, 0, f0=440, terms=[(1, 1, 0.1, 30)])
x = C.render(fx, 0, 0.2)
C.near(max(abs(v) for v in x[int(0.05 * SR) - 40:int(0.05 * SR) + 40]), 0.5, 0.02, "min(1, t/A): half way through its rise, half its height")
set_snd(fx, 0, f0=200, terms=[(1, 1, 0, 30), (3, 0.5, 0, 30)])
x = np.array(C.render(fx, 0, 0.5))
spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
bins = lambda f: spec[int(round(f * len(x) / SR))]
C.near(bins(600) / bins(200), 0.5, 0.03, "A second sine at ratio 3 sounds at three times the pitch, at its height")
# the fall: f(t) = f0 (1 + g e^(-t/G)); its phase is the integral
set_snd(fx, 0, f0=50, glide=4, gtime=0.04, terms=[(1, 1, 0, 30)])
x = C.render(fx, 0, 0.6)
zc = [i for i in range(1, len(x)) if x[i - 1] < 0 <= x[i]]
f_early = SR / (zc[1] - zc[0])
f_late = SR / (zc[-1] - zc[-2])
t_mid = (zc[0] + zc[1]) / 2 / SR
C.near(f_late, 50, 1, "With a fall, it settles at f0")
C.near(f_early / 50 - 1, 4 * math.exp(-t_mid / 0.04), 0.3, "...and starts higher by g e^(-t/G)")
# aliasing: a sine above 0.49 of the sample rate is left out
set_snd(fx, 0, f0=1000, terms=[(1, 0.5, 0, 30), (9, 0.5, 0, 30)])
x = np.array(C.render(fx, 0, 0.25))
spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
C.ok(spec[int(round((SR - 9000) * len(x) / SR))] < 0.01 * spec[int(round(1000 * len(x) / SR))],
     "A sine above the sample rate's half is left out (nothing folds back)")

# --------------------------------------------------------------------------
# The noise: as loud as a sine of its height, its band between its edges

for ctr, wid in ((1000.0, 1.0), (3000.0, 2.0), (500.0, 0.5)):
    set_snd(fx, 0, f0=100, noise=0.5, nctr=ctr, nwid=wid, natt=0, ndec=30)
    x = np.array(C.render(fx, 0, 2.0))[int(0.1 * SR):]
    C.near(np.sqrt(np.mean(x * x)), 0.5 / math.sqrt(2), 0.03,
           f"Noise of height 0.5 is as loud as a sine of height 0.5 (rms 0.354), {ctr:.0f} Hz, {wid} octaves")
    # its band: half power at ctr / 2^(wid/2) and ctr * 2^(wid/2)
    seg = x[:16384]
    psd = np.zeros(1025)
    for i in range(0, len(x) - 2048, 1024):
        psd += np.abs(np.fft.rfft(x[i:i + 2048] * np.hanning(2048))) ** 2
    fr = np.arange(1025) * SR / 2048

    def level(f):
        lo, hi = f / 2 ** (1 / 12), f * 2 ** (1 / 12)
        sel = (fr >= lo) & (fr <= hi)
        return psd[sel].mean()
    centre = math.sqrt(level(ctr / 2 ** 0.1) * level(ctr * 2 ** 0.1))
    C.near(10 * math.log10(level(ctr * 2 ** (wid / 2)) / centre), -3, 1.3, f"...half as loud (-3 dB) at its upper edge, {ctr:.0f} Hz")
    C.near(10 * math.log10(level(ctr / 2 ** (wid / 2)) / centre), -3, 1.3, f"...and at its lower edge")

# --------------------------------------------------------------------------
# How long a sound lasts; tidying

set_snd(fx, 0, f0=100, terms=[(1, 1, 0.01, 0.1)])
C.near(call(fx, "snd_len", 0), 0.01 + 0.1 * math.log(1 / 0.0005), 1e-9, "A sound lasts until it is 66 dB down")
set_snd(fx, 0, f0=100, terms=[(1, 1, 0.01, 30)])
C.near(call(fx, "snd_len", 0), 2.01, 1e-9, "A held part counts as two seconds")
set_snd(fx, 0, f0=-5, glide=99, terms=[(5000, 9, -1, 0)], noise=9, nwid=-3)
call(fx, "snd_tidy", 0)
d = snd(fx, 0)
C.ok(d["f0"] == 8 and d["glide"] == 16 and d["terms"][0] == (1000, 2, 0, 0.002) and d["noise"] == 2 and d["nwid"] == 0.1,
     "Nonsense is clamped to what makes sense")

# --------------------------------------------------------------------------
# The equation, written out

set_snd(fx, 0, f0=55, glide=3, gtime=0.04, terms=[(1, 0.8, 0.002, 0.25), (2, 0.2, 0.0, 0.1)], noise=0.3, nctr=2500, nwid=1.5, natt=0.0005, ndec=0.08)
call(fx, "eq_text", 0)
lines = [vm.getstr(int(vm["S_EQ"]) + i) for i in range(int(vm["eq_lines"]))]
C.eq(lines[0], "f(t) = 55.00 Hz × (1 + 3.00·e^(−t/0.040))", "The pitch line: f0 and its fall")
C.eq(lines[1], "φ(t) = 2π ∫ f dt", "The phase line")
C.eq(lines[2], "y(t) = 0.800 · min(1, t/0.0020) · e^(−t/0.250) · sin φ", "The first sine")
C.eq(lines[3], "+ 0.200 · e^(−t/0.100) · sin(2.00 φ)", "A second, with no rise written when it starts at once")
C.eq(lines[4], "+ 0.300 · e^(−t/0.080) · noise(2.50 kHz, 1.50 octaves wide)", "The noise")
words = vm.getstr(int(vm["S_TERMWORDS"]) + 0)
C.eq(words, "Sine 1: 1.00 times the pitch (55.00 Hz, near A1), 100% as loud as the first; it rises in 2 ms and halves every 0.17 s.",
     "Each sine in words, for the musician")
set_snd(fx, 0, f0=220, terms=[(1, 1, 0, 30)])
call(fx, "eq_text", 0)
C.eq(vm.getstr(int(vm["S_EQ"])), "f = 220.0 Hz (A3)", "With no fall the pitch line names the note")
C.eq(vm.getstr(int(vm["S_TERMWORDS"])).split("; it ")[1], "starts at once and holds while the note does.", "A held sine says so")

# --------------------------------------------------------------------------
# 1.1: FM and the filter, in the closed form

def amp_at(x, f, sr=SR):
    x = np.asarray(x)
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    b = int(round(f * len(x) / sr))
    return spec[b - 2:b + 3].max() / (len(x) / 4)


set_snd(fx, 0, f0=200, terms=[(1, 1, 0, 30)])
b0 = int(vm["SND"])
vm.mem[b0 + int(vm["F_FMI"])] = 2
vm.mem[b0 + int(vm["F_FMR"])] = 4
vm.mem[b0 + int(vm["F_FMD"])] = 10 ** 6     # (an index that doesn't fade, for the measurement)
x = C.render(fx, 0, 1.0)
J0, J1, J2 = 0.22389, 0.57672, 0.35283     # Bessel's J0(2), J1(2), J2(2)
C.near(amp_at(x, 1000) / amp_at(x, 200), J1 / J0, 0.08, "FM: the first sideband (200 + 800 Hz) against the carrier is J1(2)/J0(2), as Chowning's FM gives")
C.near(amp_at(x, 1800) / amp_at(x, 1000), J2 / J1, 0.05, "FM: the second against the first is J2(2)/J1(2)")
vm.mem[b0 + int(vm["F_FMD"])] = 0.1
x = C.render(fx, 0, 1.0)
C.near(amp_at(x[8000:], 1000), 0, 0.01, "FM: the index fades (e^(-t/D)): after 0.5 s the sideband has gone")
C.near(amp_at(x[8000:], 200), 1, 0.03, "...leaving the plain sine")
set_snd(fx, 0, f0=1000, terms=[(1, 1, 0, 30)])
vm.mem[b0 + int(vm["F_LPF"])] = 1000
vm.mem[b0 + int(vm["F_LPQ"])] = 2
x = C.render(fx, 0, 0.5)
C.near(amp_at(x, 1000), 2, 0.05, "Filter: a sine at the cutoff is raised by the resonance (Q 2: twice)")
vm.mem[b0 + int(vm["F_LPF"])] = 500
vm.mem[b0 + int(vm["F_LPQ"])] = 1
x = C.render(fx, 0, 0.5)
C.near(amp_at(x, 1000), 1 / math.sqrt(13), 0.01, "Filter: an octave above the cutoff, a two-pole low-pass's 1/sqrt((1-x^2)^2 + (x/Q)^2)")
vm.mem[b0 + int(vm["F_LPE"])] = 1
vm.mem[b0 + int(vm["F_LPD"])] = 0.05
x = C.render(fx, 0, 0.5)
C.ok(amp_at(x[:800], 1000) > 0.6 and amp_at(x[4000:], 1000) < 0.3, "Filter: the sweep starts it an octave higher (open) and closes it")
call(fx, "eq_text", 0)
lines = [vm.getstr(int(vm["S_EQ"]) + i) for i in range(int(vm["eq_lines"]))]
C.eq(lines[2], "LP: low-pass at 500.0 Hz × 2^(1.00·e^(−t/0.050)), Q 1.00", "The filter written out")
C.ok(lines[3].endswith("sin φ · LP"), "...and on each sine it shapes")
vm.mem[b0 + int(vm["F_FMI"])] = 2
vm.mem[b0 + int(vm["F_FMR"])] = 3.5
vm.mem[b0 + int(vm["F_FMD"])] = 0.4
call(fx, "eq_text", 0)
lines = [vm.getstr(int(vm["S_EQ"]) + i) for i in range(int(vm["eq_lines"]))]
C.eq(lines[2], "β(t) = 2.00·e^(−t/0.400) · sin(3.50 φ)", "FM written out")
C.ok(lines[4].startswith("y(t) = 1.00") and "sin(φ + β)" in lines[4], "...and each sine's phase moved by it")

# Generate: FM and filters where their makers use them, never on drums
hasf = {k: 0 for k in K}
for seed in range(1, 40):
    for kind in ("BASS", "KEYS", "BELL", "KICK", "SNARE", "HAT"):
        call(fx, "gen_sound", 13, K[kind], seed, 9)
        call(fx, "gen_extras", 13, K[kind], seed)
        b = int(vm["SND"]) + 13 * 64
        hasf[kind] += (vm.mem[b + int(vm["F_LPF"])] > 0) + 2 * (vm.mem[b + int(vm["F_FMI"])] > 0)
C.ok(hasf["BASS"] > 0 and hasf["KEYS"] > 0 and hasf["BELL"] > 0, f"Generate gives basses filters and keys and bells FM, sometimes {hasf}")
C.eq((hasf["KICK"], hasf["SNARE"], hasf["HAT"]), (0, 0, 0), "...and the drums neither")
call(fx, "gen_sound", 13, K["BELL"], 7, 9)
before = snd(fx, 13)
call(fx, "gen_extras", 13, K["BELL"], 7)
after = snd(fx, 13)
C.eq({k: v for k, v in after.items()}, before, "FM and filters come from a stream of their own: a sound's other numbers are 1.0's")

# Generate: each step's note
ok_key, walked, drums_still = True, 0, True
for seed in range(1, 30):
    vm["steps"] = 16
    call(fx, "gen_loop", seed)
    key = int(vm["loop_key"])
    for lane in range(16):
        kind = int(snd(fx, lane)["kind"])
        offs = C.notes(fx, lane)
        hits = pattern(fx, lane)
        if kind in (K["BASS"], K["PLUCK"], K["KEYS"], K["BELL"]):
            for o, h in zip(offs, hits):
                if h > 0:
                    walked += o != 0
                    ok_key &= (int(snd(fx, lane)["root"]) + int(o) - key) % 12 in PENT
                    ok_key &= abs(o) <= 7 or (kind == K["BASS"] and abs(o) == 12)
        elif any(offs):
            drums_still = False
C.ok(walked > 0, f"Pitched lanes walk: {walked} steps off their own note")
C.ok(ok_key, "...every note in the loop's minor pentatonic, within a fifth (a bass sometimes an octave)")
C.ok(drums_still, "Drums and pads stay on their note")

# the history keeps the notes, the mixer and swing
call(fx, "gen_loop", 5)
call(fx, "hist_reset", '"New"')
P0 = int(vm["PITCH"])
vm.mem[P0 + 3] = 5
vm.mem[int(vm["LVOL"]) + 2] = -6
vm.mem[int(vm["LPAN"]) + 2] = 0.5
vm.mem[int(vm["LWID"]) + 2] = 0.7
vm["swing"] = 0.3
call(fx, "hist_push", '"Mix"')
vm.mem[P0 + 3] = 0
vm.mem[int(vm["LVOL"]) + 2] = 0
vm["swing"] = 0
call(fx, "hist_push", '"Back"')
call(fx, "hist_undo")
C.eq((vm.mem[P0 + 3], vm.mem[int(vm["LVOL"]) + 2], vm.mem[int(vm["LPAN"]) + 2], vm.mem[int(vm["LWID"]) + 2], vm["swing"]),
     (5.0, -6.0, 0.5, 0.7, 0.3), "Undo brings back each step's note, the lane's volume, pan and width, and swing")

# stereo: pan as two gains, width as the right noise's own share
set_snd(fx, 0, f0=300, terms=[(1, 0.5, 0, 30)], noise=0.5, nctr=3000, nwid=2, natt=0, ndec=30)
n = int(0.5 * SR)
buf = int(vm["REN"])
for i in range(2 * n):
    vm.mem[buf + i] = 0.0
call(fx, "snd_render_core", 0, buf, buf + 1, 2, n, 1, 1, 7, SR, n, 0.5, 1, 0)
L = np.array(vm.mem[buf:buf + 2 * n:2]); R = np.array(vm.mem[buf + 1:buf + 2 * n:2])
C.near(float(np.max(np.abs(2 * L - R))), 0, 1e-9, "Stereo: panned right, the left is the right turned down (width 0: the same noise)")
for i in range(2 * n):
    vm.mem[buf + i] = 0.0
set_snd(fx, 0, f0=300, terms=[], noise=0.5, nctr=3000, nwid=2, natt=0, ndec=30)
call(fx, "snd_render_core", 0, buf, buf + 1, 2, n, 1, 1, 7, SR, n, 1, 1, 1)
L = np.array(vm.mem[buf:buf + 2 * n:2]); R = np.array(vm.mem[buf + 1:buf + 2 * n:2])
C.near(float(np.corrcoef(L, R)[0, 1]), 0, 0.1, "Width 100%: the two sides' noise is unrelated")
C.near(float(np.sqrt(np.mean(R * R)) / np.sqrt(np.mean(L * L))), 1, 0.1, "...and as loud each side")
for i in range(2 * n):
    vm.mem[buf + i] = 0.0
call(fx, "snd_render_core", 0, buf, buf + 1, 2, n, 1, 1, 7, SR, n, 1, 1, 0.5)
L = np.array(vm.mem[buf:buf + 2 * n:2]); R = np.array(vm.mem[buf + 1:buf + 2 * n:2])
C.near(float(np.corrcoef(L, R)[0, 1]), 0.5, 0.1, "Width 50%: half the same")
C.near(float(np.sqrt(np.mean(R * R)) / np.sqrt(np.mean(L * L))), 1, 0.1, "...and still as loud")

C.done()
