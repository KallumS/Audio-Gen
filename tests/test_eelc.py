"""The tests' two ways of running the scripts agree: as closures (eel.py) and
as C (eelc.py), to the last bit - else a check that passes here would only be
passing in C. Without a C compiler there is only one way, and nothing to say.

    python3 tests/test_eelc.py
"""

import os
import random

import check as C
from check import call, put_orig

SR = 8000.0


def load(py):
    if py:
        os.environ["AUDIO_GEN_PY"] = "1"
    try:
        return C.load(srate=SR)
    finally:
        os.environ.pop("AUDIO_GEN_PY", None)


os.environ.pop("AUDIO_GEN_PY", None)
a, b = load(True), load(False)
C.eq(len(a.vm.native), 0, "AUDIO_GEN_PY=1 runs the closures")
if b.vm.native:
    for f in ("fit_sound", "step_hits", "listen", "match_parts", "gen_loop", "voice_tick"):
        C.ok(f in b.vm.native, f"{f} runs as C")

    def same(what):
        va, vb = a.vm, b.vm
        bad = [n for n, i in va.vars.items() if va.V[i].hex() != vb[n].hex() and va.V[i] == va.V[i]]
        C.eq(bad[:5], [], f"{what}: every variable the same")
        C.ok(va.mem.tobytes() == vb.mem.tobytes(), f"{what}: all of the memory the same")

    def both(*args):
        x, y = call(a, *args), call(b, *args)
        C.eq(y, x, f"{args[0]}{args[1:]}: the same answer")

    same("At the start")

    # every operator and what maths does at its edges
    src = """function t_(x, y) local(m) (
      m = 900000; memset(m, x, 5); m[1] = x % y; m[2] = x / y; m[3] = x ^ y; m[4] = x | y; m[5] = x & y; m[6] = x ~ y;
      m[7] = x << 3; m[8] = x >> 2; m[9] = (x == y) + 2 * (x != y) + 4 * (x === y) + 8 * (x < y) + 16 * (x >= y);
      m[10] = sqrt(x) + abs(y); m[11] = floor(x) + ceil(y); m[12] = min(x, y) - max(x, y); m[13] = log(x); m[14] = exp(y);
      m[15] += x; m[15] *= y; m[16] = x && y || !x; m[17] = -x ^ 2; m[18] = sin(x) + cos(y) * tan(x) - atan2(x, y);
      m[19] = 0; loop(min(x, 40), m[19] += y); m[20] = x > 0 ? y : -y; m[21] = (m[3] += 1; m[3] * 2;); m[-1] = 7; m[22] = sign(x);
      m[23]; );"""
    from eelc import speed_up
    for fx in (a, b):
        fx.vm.run_src(src, "ops")()
    speed_up(b.vm)
    C.ok("t_" in b.vm.native, "(the operators' test runs as C)")
    rnd = random.Random(4)
    for x, y in [(0, 0), (1, 0), (0, 3), (7.6, -2.3), (-7.6, 3), (0.000004, 0.000009), (1e15, 9), (12, 800), (-3, 0.5)] + \
                [(rnd.uniform(-50, 50), rnd.uniform(-9, 9)) for _ in range(20)]:
        call(a, "t_", x, y)
        call(b, "t_", x, y)
        # (no number is no number, whatever its sign: Linux's log(-1) has one, a Mac's hasn't)
        va, vb = (["nan" if v != v else v.hex() for v in fx.vm.mem[900000 - 1:900024]] for fx in (a, b))
        C.ok(va == vb, f"Operators and maths at {x:g} and {y:g}")

    for seed in (3, 77):
        both("gen_loop", seed)
    same("Generate")
    # a loop heard, start to end: a kick, a hat and a note
    for fx in (a, b):
        for s in range(16):
            call(fx, "snd_clear", s)
            C.set_pattern(fx, s, {})
        C.set_snd(fx, 0, f0=52, glide=4, gtime=0.03, terms=[(1, 1, 0.001, 0.15)])
        C.set_snd(fx, 1, f0=440, noise=0.5, nctr=2500, nwid=1, ndec=0.03)
        C.set_snd(fx, 2, f0=330, terms=[(1, 0.5, 0.001, 0.2), (2, 0.2, 0.001, 0.1)])
        C.set_pattern(fx, 0, {0: 1, 8: 1})
        C.set_pattern(fx, 1, {4: 1, 12: 0.8})
        C.set_pattern(fx, 2, {4: 1, 10: 0.7})
        n = int(SR)
        call(fx, "render_loop", fx.vm["REN"], n, SR, 0, 240, 1, -1)
        r = int(fx.vm["REN"])
        put_orig(fx, list(fx.vm.mem[r:r + n]))
    both("listen", SR, 120)
    same("Listening")
    both("match_score", SR)
    both("match_parts", SR)
    same("The match")
    fft = [fx.vm.calls.get("fft", 0) for fx in (a, b)]
    C.ok(fft[0] == fft[1] > 100, "...and the FFT was called as often")
    L = [fx.block(200, midi=[(5, 0x90, 36, 100)]) for fx in (a, b)]
    C.ok(L[0] == L[1], "A pad played: every sample the same")

C.done()
