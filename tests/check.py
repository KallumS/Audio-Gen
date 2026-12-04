"""The few lines every suite shares: counting checks and failures, and
saying how it went. Imported by each test, so each still runs on its own:

    python3 tests/test_eq.py

AUDIO_GEN_SAY=1 prints passing checks too, with their values.
"""

import os
import sys
from array import array

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
JSFX_PATH = os.path.join(ROOT, "effects", "Audio Gen.jsfx")
sys.path.insert(0, HERE)

SAY = os.environ.get("AUDIO_GEN_SAY")
failures = 0
checks = 0


def ok(cond, what):
    global failures, checks
    checks += 1
    if not cond:
        failures += 1
        print("FAIL  " + what)
    elif SAY:
        print("ok    " + what)
    return bool(cond)


def eq(got, want, what):
    global failures, checks
    checks += 1
    if got != want:
        failures += 1
        print(f"FAIL  {what}\n        got  {got!r}\n        want {want!r}")
        return False
    if SAY:
        print(f"ok    {what}: {got!r}")
    return True


def near(got, want, tol, what):
    global failures, checks
    checks += 1
    if not abs(got - want) <= tol:
        failures += 1
        print(f"FAIL  {what}\n        got  {got!r}\n        want {want!r} (within {tol})")
        return False
    if SAY:
        print(f"ok    {what}: {got!r}")
    return True


def ratio(got, want, factor, what):
    """got within a factor of want (both positive)."""
    global failures, checks
    checks += 1
    good = got > 0 and want > 0 and max(got / want, want / got) <= factor
    if not good:
        failures += 1
        print(f"FAIL  {what}\n        got  {got!r}\n        want {want!r} (within x{factor})")
        return False
    if SAY:
        print(f"ok    {what}: {got!r} (want {want!r})")
    return True


def done():
    if failures:
        print(f"{failures} of {checks} checks failed")
        sys.exit(1)
    print(f"{checks} checks passed")


def load(srate=48000.0, **kw):
    from eel import JSFX
    fx = JSFX(JSFX_PATH, srate=srate, **kw)
    fx.init()
    return fx


def call(fx, name, *args):
    """Calls one of the scripts' functions by name. Numbers go in through
    variables: EEL2 reads no exponents (1e-06)."""
    parts = []
    for k, a in enumerate(args):
        if isinstance(a, str):
            parts.append(a)
        else:
            fx.vm[f"call_arg{k}"] = float(a)
            parts.append(f"call_arg{k}")
    src = f"{name}({', '.join(parts)})"
    f = fx.vm.run_src(src, "call")
    fx.section = "gfx"
    try:
        return f()
    finally:
        fx.section = None


# -- the sounds' numbers, as the tests read and write them

FIELDS = dict(used=0, kind=1, f0=2, glide=3, gtime=4, noise=5, nctr=6, nwid=7,
              natt=8, ndec=9, gain=10, root=11, seed=14, src=15)


def snd(fx, s):
    """Sound s as a dict, with 'terms': [(ratio, level, attack, decay)]."""
    vm = fx.vm
    b = int(vm["SND"]) + s * int(vm["SNDW"])
    d = {k: vm.mem[b + o] for k, o in FIELDS.items()}
    d["terms"] = [tuple(vm.mem[b + 16 + k * 5 + i] for i in range(4)) for k in range(8)
                  if vm.mem[b + 16 + k * 5 + 1] > 0]
    return d


def set_snd(fx, s, terms=(), **fields):
    """Sound s from scratch: cleared, then these fields and terms."""
    vm = fx.vm
    call(fx, "snd_clear", s)
    b = int(vm["SND"]) + s * int(vm["SNDW"])
    for k, v in fields.items():
        vm.mem[b + FIELDS[k]] = v
    for k, t in enumerate(terms):
        for i, v in enumerate(t):
            vm.mem[b + 16 + k * 5 + i] = v
    if "f0" in fields and "root" not in fields:
        call(fx, "snd_pitch", s, fields["f0"])


def pattern(fx, s):
    vm = fx.vm
    b = int(vm["PAT"]) + s * 32
    return [vm.mem[b + i] for i in range(int(vm["steps"]))]


def set_pattern(fx, s, steps, notes=None):
    """steps: {step: velocity}; notes: {step: semitones} (0 elsewhere)."""
    vm = fx.vm
    b = int(vm["PAT"]) + s * 32
    p = int(vm["PITCH"]) + s * 32
    for i in range(32):
        vm.mem[b + i] = steps.get(i, 0.0)
        vm.mem[p + i] = (notes or {}).get(i, 0.0)


def notes(fx, s):
    vm = fx.vm
    p = int(vm["PITCH"]) + s * 32
    return [vm.mem[p + i] for i in range(int(vm["steps"]))]


def put_orig(fx, samples, rate=None):
    vm = fx.vm
    a = int(vm["ORIG"])
    vm.mem[a:a + len(samples)] = array("d", samples)
    vm["olen"] = len(samples)
    vm["orate"] = rate or vm["srate"]


def render(fx, s, seconds, vel=1.0, fmul=1.0, nseed=7):
    """Sound s rendered by the closed form (ag_eq), as a list."""
    vm = fx.vm
    sr = vm["srate"]
    n = int(seconds * sr)
    a = int(vm["REN"])
    vm.mem[a:a + n] = array("d", bytes(8 * n))
    call(fx, "snd_render_add", s, a, n, vel, fmul, nseed, sr, n)
    return list(vm.mem[a:a + n])
