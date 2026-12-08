"""Screenshots of the window, drawn by the test mock (Liberation Sans for
Arial), for the README and for looking at a change.

    python3 tools/shot.py docs/images
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tests"))
import check as C  # noqa: E402
from check import call  # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(out, exist_ok=True)


def ctl_center(vm, cid):
    base = int(vm["CTL"])
    for i in range(int(vm["ctl_n"])):
        e = [vm.mem[base + 6 * i + k] for k in range(6)]
        if int(e[0]) == cid:
            return (e[1] + e[3] / 2, e[2] + e[4] / 2)
    raise AssertionError(cid)


def shot(name, setup, w=1100, h=720, scale=2, files=None, srate=48000.0):
    fx = C.load(srate=srate, host={"files": files or {}, "track": 0})
    g = fx.gfx
    g.w, g.h = w * scale, h * scale
    fx.vm["ui_text"] = scale
    g.frame(mouse=(0, 0), cap=0)
    setup(fx, fx.vm, g)
    g.save(os.path.join(out, name))
    print(os.path.join(out, name))


def generated(fx, vm, g):
    g.click("Dismiss")
    call(fx, "gen_loop", 2718)
    vm["cur"] = 12
    vm["sel_line"] = 3
    vm["swing"] = 0.25
    vm.mem[int(vm["LPAN"]) + 12] = -0.2
    vm["disp_dirty"] = 1
    g.frame(mouse=(0, 0), cap=0)
    g.frame(mouse=(0, 0), cap=0)


def welcome(fx, vm, g):
    call(fx, "gen_loop", 2718)
    vm["disp_dirty"] = 1
    g.frame()


def heard(fx, vm, g):
    g.frame(drops=["/music/loop.wav"])
    vm["cur"] = 0
    vm["sel_line"] = 0
    vm["disp_dirty"] = 1
    g.frame(mouse=(0, 0), cap=0)


def loop_file(sr=32000.0, bpm=118):
    """A drum loop made from equations elsewhere, to be listened to."""
    fx = C.load(srate=sr)
    vm = fx.vm
    for s in range(16):
        call(fx, "snd_clear", s)
        vm.mem[int(vm["SND"]) + s * 64] = 0
        C.set_pattern(fx, s, {})
    C.set_snd(fx, 0, f0=52, glide=4.5, gtime=0.035, terms=[(1, 1, 0.0015, 0.32)], noise=0.1, nctr=3500, nwid=2, natt=0.0005, ndec=0.006)
    C.set_snd(fx, 1, f0=190, glide=0.4, gtime=0.02, terms=[(1, 0.6, 0.001, 0.1), (1.5933, 0.3, 0.001, 0.08)], noise=0.7, nctr=4200, nwid=2.4, natt=0.0005, ndec=0.13)
    C.set_snd(fx, 2, f0=4100, terms=[(1, 0.1, 0.0005, 0.03)], noise=0.5, nctr=8200, nwid=1.5, natt=0.0005, ndec=0.035)
    C.set_pattern(fx, 0, {0: 1, 7: 0.8, 8: 1, 10: 0.7})
    C.set_pattern(fx, 1, {4: 1, 12: 1, 15: 0.4})
    C.set_pattern(fx, 2, {i: (0.9 if i % 4 == 0 else 0.55) for i in range(0, 16, 2)})
    vm["steps"] = 16
    n = int(240 / bpm * sr)
    call(fx, "render_loop", int(vm["REN"]), n, sr, 0, bpm, 2, -1)
    x = list(vm.mem[int(vm["REN"]):int(vm["REN"]) + n])
    return dict(nch=1, srate=sr, data=x)


shot("audio-gen.png", generated)
shot("audio-gen-welcome.png", welcome, scale=1)
shot("audio-gen-heard.png", heard, files={"/music/loop.wav": loop_file()}, srate=32000.0)
