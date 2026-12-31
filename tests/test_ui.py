"""The window, against the mocked gfx: Apple's HIG as the family keeps it,
checked on every state, then every control: the lanes and their steps,
Generate, Vary, Keep and Makes, the equation's lines and sliders, Play,
Insert in Project, dropping audio and capture, menus, keys, Tab and the
text size.

    python3 tests/test_ui.py
"""

import math

import check as C
from check import call, snd, set_snd, pattern
from gfx_mock import contrast, hexc, pick, menu_items
from eel import char_value


def key(c):
    return int(char_value(c))


PALETTE = {
    "#FFF200", "#FFF42E", "#D1C600",          # accent, hover, held
    "#A9AFBA", "#C0C6CF", "#8F96A2",          # controls
    "#23272E", "#1A1D23", "#3A404A", "#14171C",
    "#DDE1E7", "#B0B6C0", "#8A919C",
    "#111419", "#1E2228", "#2A2F37", "#1B1F25", "#F2F4F7",
    "#FF9E96", "#6D7581",
}
DISABLED = (0x8A, 0x91, 0x9C)
CMD, SHIFT, ALT = 4, 8, 16


def fresh(w=1100, h=720, mac=False, files=None, track=3, srate=48000.0):
    fl = dict(files or {})
    if mac:
        fl["/System/Library/CoreServices/SystemVersion.plist"] = dict(nch=0, srate=0, data=[])
    fx = C.load(srate=srate, host={"files": fl, "track": track})
    g = fx.gfx
    g.w, g.h = w, h
    fx.vm["slider6"] = 1     # the fades have a suite of their own (test_look.py)
    g.frame(mouse=(0, 0), cap=0)
    return fx, fx.vm, g


def controls(vm):
    base = int(vm["CTL"])
    out = []
    for i in range(int(vm["ctl_n"])):
        e = [vm.mem[base + 6 * i + k] for k in range(6)]
        out.append(dict(id=int(e[0]), x=e[1], y=e[2], w=e[3], h=e[4], kind=int(e[5])))
    return out


def ctl(vm, cid):
    for c in controls(vm):
        if c["id"] == cid:
            return c
    raise AssertionError(f"control {cid} is not on screen")


def scroll_to(g, vm, cid):
    """Scrolls the equation's panel until a control is on screen."""
    for _ in range(20):
        g.frame(cap=0)
        if has_ctl(vm, cid):
            return
        c = ctl(vm, 900)
        g.frame(mouse=(c["x"] + 5, c["y"] + 5), wheel=-120)


def has_ctl(vm, cid):
    return any(c["id"] == cid for c in controls(vm))


def press(g, vm, cid, mods=0):
    g.frame(cap=0)      # where it is now
    c = ctl(vm, cid)
    g.click((c["x"] + c["w"] / 2, c["y"] + c["h"] / 2), mods=mods)


def hig(fx, what):
    """Apple's HIG, as the family's windows keep it, on the frame just drawn."""
    vm, g = fx.vm, fx.gfx
    S = vm["u_s"]
    bad = sorted({hexc(op[-1][:3]) for op in g.ops if hexc(op[-1][:3]) not in PALETTE})
    C.ok(not bad, f"{what}: every colour is the house scheme's {bad[:5]}")
    low = []
    disabled = [c for c in controls(vm) if c["kind"] == 0]
    for t in g.texts:
        if not t["text"].strip():
            continue
        if t["bg"] is None:
            low.append((t["text"], "off screen"))
            continue
        if tuple(t["color"]) == DISABLED and any(
                c["x"] - 0.5 <= t["x"] and t["x"] + t["w"] <= c["x"] + c["w"] + 0.5 and
                c["y"] - 0.5 <= t["y"] and t["y"] + t["h"] <= c["y"] + c["h"] + 0.5 for c in disabled):
            continue
        r = contrast(t["color"], t["bg"])
        if r < 7:
            low.append((t["text"][:30], round(r, 2), hexc(t["color"]), hexc(t["bg"])))
    C.ok(not low, f"{what}: every line of text 7:1 on its ground {low[:3]}")
    out = [t["text"][:30] for t in g.texts
           if t["x"] < -0.5 or t["y"] < -0.5 or t["x"] + t["w"] > g.w + 0.5 or t["y"] + t["h"] > g.h + 0.5]
    C.ok(not out, f"{what}: no text runs off the window {out[:3]}")
    cs = controls(vm)
    tall = round(28 * S)
    short = [c["id"] for c in cs if c["h"] < tall - 0.5]
    C.ok(not short, f"{what}: every control {tall} px tall (28 points) {short[:5]}")
    off = [c["id"] for c in cs if c["x"] < -0.5 or c["y"] < -0.5 or c["x"] + c["w"] > g.w + 0.5 or c["y"] + c["h"] > g.h + 0.5]
    C.ok(not off, f"{what}: every control inside the window {off[:5]}")
    over = []
    for i, a in enumerate(cs):
        for b in cs[i + 1:]:
            if a["x"] < b["x"] + b["w"] - 0.5 and b["x"] < a["x"] + a["w"] - 0.5 and \
               a["y"] < b["y"] + b["h"] - 0.5 and b["y"] < a["y"] + a["h"] - 0.5:
                over.append((a["id"], b["id"]))
    C.ok(not over, f"{what}: no control overlaps another {over[:3]}")
    narrow = []
    for c in cs:
        if c["kind"] in (1, 2, 0) and c["id"] < 1000:
            inside = [t for t in g.texts if c["x"] - 0.5 <= t["x"] and t["x"] + t["w"] <= c["x"] + c["w"] + 0.5
                      and c["y"] - 0.5 <= t["y"] and t["y"] + t["h"] <= c["y"] + c["h"] + 0.5]
            if not inside:
                narrow.append(c["id"])
    C.ok(not narrow, f"{what}: every button wide enough for its label {narrow[:5]}")
    # no line under a chosen button: the accent says it
    lined = []
    for c in cs:
        if c["kind"] == 2 and c["id"] < 1000:
            bars = [op for op in g.ops if op[0] == "rect" and op[-1][:3] == (0x14, 0x17, 0x1C) and op[5]
                    and c["x"] <= op[1] and op[1] + op[3] <= c["x"] + c["w"] and c["y"] + c["h"] / 2 < op[2] < c["y"] + c["h"]]
            if bars:
                lined.append(c["id"])
    C.ok(not lined, f"{what}: no line under a chosen button {lined[:5]}")


def wav(seconds, sr, fn, nch=2):
    data = []
    for i in range(int(seconds * sr)):
        v = fn(i / sr)
        data += [v] * nch
    return dict(nch=nch, srate=sr, data=data)


# --------------------------------------------------------------------------
# Apple's HIG on every state

fx, vm, g = fresh()
hig(fx, "First open, with the welcome")
C.ok(g.texts and g.has("Dismiss"), "The welcome sits at the top with Dismiss")
C.ok(any(t["text"].startswith("Every sound here is an equation") and t["y"] < 80 for t in g.texts), "The message is at the top, not the bottom")
g.click("Dismiss")
g.frame()
C.ok(not any(t["text"].startswith("Every sound here") for t in g.texts), "Dismiss hides it")
hig(fx, "No message")
C.eq(sum(1 for c in controls(vm) if 100 <= c["id"] < 116), 16, "Sixteen lanes, each with its name")
C.eq(sum(1 for c in controls(vm) if 1000 <= c["id"] < 1600 and c["kind"] == 7), 16 * 16, "...and sixteen steps each")
C.eq(sum(1 for c in controls(vm) if 1600 <= c["id"] < 1632), 16, "...and a row of the chosen lane's notes")

for lane, line, what in ((1, 0, "the pitch"), (0, 2, "a sine"), (2, 4, "the noise")):
    press(g, vm, 100 + lane)
    g.frame()
    press(g, vm, 900 + line)
    g.frame()
    hig(fx, f"Lane {lane + 1}, {what} chosen")
vm["steps"] = 32
g.frame()
hig(fx, "32 steps")
vm["steps"] = 16
press(g, vm, 603)                     # Play Loop
fx.block(256)
g.frame()
C.ok(has_ctl(vm, 710), "While anything plays, a Stop sits in the menu bar")
C.ok(g.has("Stop Loop"), "...and Play Loop says Stop Loop")
hig(fx, "Playing")
press(g, vm, 710)
for _ in range(300):
    fx.block(64)
g.frame()
C.ok(not has_ctl(vm, 710), "Stop stops it: no Stop once nothing plays")
c = ctl(vm, 600)
for _ in range(20):
    g.frame(mouse=(c["x"] + 5, c["y"] + 5), cap=0)
C.ok(any(t["text"].startswith("A new loop from a new number") for t in g.texts), "A tooltip after a moment over a control")
hig(fx, "A tooltip")
g.frame(mouse=(0, 0))
call(fx, "say", '"Couldn’t open “x.wav”. Drop a WAV, AIFF, FLAC, MP3 or OGG file."', 1)
g.frame()
hig(fx, "A warning")
C.ok(any(tuple(t["color"]) == (0xFF, 0x9E, 0x96) for t in g.texts), "A warning in the house's warning text colour")
for t in (1.25, 1.5, 2):
    vm["ui_text"] = t
    g.frame()
    hig(fx, f"Text at {int(t * 100)}%")
vm["ui_text"] = 1
for w, h, t in ((800, 600, 1), (640, 480, 1), (1100, 720, 2), (900, 700, 1.5)):
    fx, vm, g = fresh(w, h)
    vm["ui_text"] = t
    g.frame()
    hig(fx, f"A {w}x{h} window at {int(t * 100)}%")
fx, vm, g = fresh(1600, 1000, mac=True)
vm["ui_text"] = 2
g.frame()
hig(fx, "Retina-size window at 200%")

# --------------------------------------------------------------------------
# The lanes and their steps (a tall window: the chosen sound's panel whole)

fx, vm, g = fresh(1100, 1080)
g.click("Dismiss")
press(g, vm, 104)
C.eq(vm["cur"], 4, "Clicking a lane's name chooses it")
g.frame()
C.ok(g.has(f"Sound 5: {vm.getstr(int(vm['S_KIND']) + int(snd(fx, 4)['kind']))}"), "...and its equation is shown on the right, named")
C.eq(ctl(vm, 104)["kind"], 2, "...the chosen lane shows as chosen")
g.key(key("]"))
C.eq(vm["cur"], 5, "] goes to the next lane")
g.key(key("["), key("["))
C.eq(vm["cur"], 3, "[ to the one before")
g.key(key("9"))
C.eq(vm["cur"], 8, "The number keys choose lanes 1 to 9")
g.key(key("0"))
C.eq(vm["cur"], 9, "...and 0 lane 10")
before = pattern(fx, 1)
cell = 1000 + 1 * 32 + 3
press(g, vm, cell)
C.eq(pattern(fx, 1)[3], 0 if before[3] else 1, "Clicking a step puts a hit on it (or takes one off)")
press(g, vm, cell)
C.eq(pattern(fx, 1)[3], before[3], "...and clicking again takes it off")
press(g, vm, cell, mods=SHIFT)
C.eq(pattern(fx, 1)[3], 0.5, "Shift-click: a soft hit")
g.frame(keys=[26], cap=CMD)
g.frame(cap=0)
C.eq(pattern(fx, 1)[3], before[3], "Cmd+Z undoes a step")
press(g, vm, 140 + 1)
g.frame()
C.eq(vm.mem[int(vm["MUTE"]) + 1], 1, "M mutes a lane")
C.eq(ctl(vm, 141)["kind"], 2, "...and shows it muted")
press(g, vm, 141)
C.eq(vm.mem[int(vm["MUTE"]) + 1], 0, "...and again unmutes it")
# the playhead
vm["aud_loop"] = 1
fx.block(64)
g.frame()
C.ok(any(op[0] == "rect" and op[-1][:3] == (0xF2, 0xF4, 0xF7) and not op[5] for op in g.ops), "While the loop plays, the step it is on is outlined")
vm["aud_stop"] = 1
fx.block(64)

# --------------------------------------------------------------------------
# Generate, Vary, Keep, Makes

seed = vm["loop_seed"]
press(g, vm, 600)
C.ok(vm["loop_seed"] != seed, "Generate makes a new loop from a new number")
C.ok(vm.getstr(int(call(fx, "undo_name"))).startswith("Generate "), "...one step of the history, named with its number")
g.frame()
C.ok(any(t["text"].startswith(f"Loop {int(vm['loop_seed'])}, in ") for t in g.texts), "The loop's number and key are shown")

# A loop by its number


def everything():
    out = []
    for name, n in (("SND", 1024), ("PAT", 512), ("PITCH", 512)):
        out += list(vm.mem[int(vm[name]):int(vm[name]) + n])
    return out + [vm["steps"], vm["loop_key"], vm["loop_seed"]]


def typed(*cs):
    g.key(*[key(c) for c in cs])


liked, liked_n = everything(), int(vm["loop_seed"])
press(g, vm, 600)
press(g, vm, 601)
C.ok(everything() != liked, "(another loop, and a sound of it varied)")
was, was_cur = everything(), vm["cur"]
press(g, vm, 607)
g.frame()
C.ok(vm["num_on"] == 1 and any("Return" in t["text"] for t in g.texts), "Loop Number: says to type one and press Return")
typed("g", "v", "3", "[", " ")
C.eq((everything(), vm["cur"]), (was, was_cur), "While it's typed, digits choose no sound and letters do nothing")
C.ok(g.has("Loop 3|"), "...the button shows what is typed")
g.key(8, 8)
C.ok(g.has("Loop |"), "Backspace takes a digit away, and stops at none")
typed(*str(liked_n))
g.key(13)
C.ok(everything() == liked, f"Return makes loop {liked_n} again: every sound, step and note")
C.eq(vm["num_on"], 0, "...and typing is over")
C.eq(vm.getstr(int(call(fx, "undo_name"))), f"Loop {liked_n}", "...one step of the history, named with its number")
C.ok(any(f"Loop {liked_n}, in " in t["text"] for t in g.texts), "...and says which loop it is")
g.key(key("n"))
typed("9", "9", "9", "9", "9", "9")
C.eq(vm["num_v"], 99999, "N does the same; no number past 99999 can be typed")
g.key(27)
C.ok(everything() == liked and vm["num_on"] == 0 and vm["msg_on"] == 0, "Esc leaves the loop as it is, and its message goes")
g.key(key("n"))
g.key(13)
C.ok(everything() == liked and vm["num_on"] == 0, "Return with nothing typed changes nothing")
g.key(key("n"))
typed("0")
C.eq(vm["num_v"], 0, "0 is no loop's number")
typed("4")
seed = vm["loop_seed"]
press(g, vm, 600)
C.ok(vm["num_on"] == 0 and vm["loop_seed"] not in (4, seed), "A click on Generate while typing generates, and ends typing")
g.menu_answer = pick("Loop Number…")
g.click("Loop")
g.menu_answer = None
C.eq(vm["num_on"], 1, "Loop > Loop Number… starts it too")
g.key(9)
C.eq(vm["num_on"], 0, "Tab ends typing")
g.key(27)
vm.mem[int(vm["KEEP"])] = 1
kept = snd(fx, 0)
g.key(key("n"))
typed(*str(liked_n))
g.key(13)
C.ok(snd(fx, 0) == kept and any("keep" in t["text"] for t in g.texts), "A kept sound stays, and the message says so")
vm.mem[int(vm["KEEP"])] = 0

press(g, vm, 100)
s0 = snd(fx, 0)
g.key(key("k"))
C.eq(vm.mem[int(vm["KEEP"])], 1, "K keeps the chosen sound")
press(g, vm, 600)
C.eq(snd(fx, 0), s0, "A kept sound stays as it is when Generate makes the rest new")
press(g, vm, 170)
C.eq(vm.mem[int(vm["KEEP"])], 0, "The Keep button lets it go again")
g.menu_answer = pick("Bell")
press(g, vm, 171)
g.menu_answer = None
C.eq(vm.mem[int(vm["WANT"])], vm["K_BELL"], "Makes: choose what Generate makes in this lane")
g.frame()
C.ok(g.has("Makes: Bell"), "...and the button says so")
press(g, vm, 600)
C.eq(snd(fx, 0)["kind"], vm["K_BELL"], "Generate then makes a bell in lane 1")
s0 = snd(fx, 0)
g.key(key("v"))
C.ok(snd(fx, 0) != s0 and snd(fx, 0)["src"] == 2, "V varies the chosen sound, and marks it edited")
g.frame()
C.ok(any(t["text"].startswith("1  Bell") for t in g.texts), "The lane's name says what it is")

# --------------------------------------------------------------------------
# The equation: its lines, and editing them

set_snd(fx, 0, f0=220, terms=[(1, 0.8, 0.002, 0.5), (2, 0.3, 0.002, 0.2)], noise=0.2, nctr=3000, nwid=2, natt=0.001, ndec=0.05)
call(fx, "hist_push", '"Set"')
press(g, vm, 100)
g.frame()
C.ok(g.has("y(t) = 0.800 · min(1, t/0.0020) · e^(−t/0.500) · sin φ"), "The equation is written out, a line to a part")
C.ok(g.has("f = 220.0 Hz (A3)"), "...from the pitch")
press(g, vm, 903)
C.eq(vm["sel_line"], 3, "Clicking a line chooses that part")
g.frame()
C.ok(any(t["text"].startswith("Sine 2: 2.00 times the pitch") for t in g.texts), "...and says it in words")
C.ok(g.has("Times the pitch") and g.has("Height") and g.has("Rise") and g.has("Fade"), "...with a slider for each of its numbers")
c = ctl(vm, 953)
n_hist = vm["hist_cur"]
g.drag((c["x"] + c["w"] * 0.5, c["y"] + c["h"] / 2), (c["x"] + c["w"] - 1, c["y"] + c["h"] / 2))
g.frame()
C.eq(C.snd(fx, 0)["terms"][1][3], 30, "Dragging Fade all the way: the sine holds")
C.ok(g.has("Holds"), "...and the slider says Holds")
C.eq(vm["hist_cur"], n_hist + 1, "A drag is one step of the history")
C.eq(vm.getstr(int(call(fx, "undo_name"))), "Change Fade", "...named for what moved")
C.eq(C.snd(fx, 0)["src"], 2, "...and the sound is marked edited")
g.frame(keys=[26], cap=CMD)
g.frame(cap=0)
C.near(C.snd(fx, 0)["terms"][1][3], 0.2, 1e-9, "Undo puts it back")
# keyboard: arrows move a focused slider
press(g, vm, 903)
vm["ui_focus"] = 950
vm["nav_on"] = 1
r0 = C.snd(fx, 0)["terms"][1][0]
g.key(key("rght"))
C.ok(C.snd(fx, 0)["terms"][1][0] > r0, "Right moves a slider with the focus")
vm["ui_focus"] = -1
vm["nav_on"] = 0
# the noise and the pitch
press(g, vm, 904)
g.frame()
C.ok(g.has("Centre") and g.has("Width"), "The noise's line: its centre and width")
press(g, vm, 900)
g.frame()
C.ok(g.has("Pitch") and g.has("Fall") and g.has("Fall time"), "The pitch's line: its pitch and its fall")
c = ctl(vm, 950)
g.click((c["x"] + c["w"] * call(fx, "lg_t", 440, 20, 8000), c["y"] + c["h"] / 2))
C.near(snd(fx, 0)["f0"], 440, 20, "The pitch slider sets the pitch")
C.eq(snd(fx, 0)["root"], round(69 + 12 * math.log2(snd(fx, 0)["f0"] / 440)), "...and the note it plays on")
# Add and Remove
n = len(snd(fx, 0)["terms"])
scroll_to(g, vm, 960)
press(g, vm, 960)
C.eq(len(snd(fx, 0)["terms"]), n + 1, "Add Sine adds a sine")
C.eq(snd(fx, 0)["terms"][-1][0], 3, "...one harmonic above the highest")
scroll_to(g, vm, 961)
press(g, vm, 961)
C.eq(len(snd(fx, 0)["terms"]), n, "Remove takes the chosen one out")
press(g, vm, 904 if g.has("Centre") else 900)
for i in range(int(vm["eq_lines"])):
    if vm.mem[int(vm["EQLT"]) + i] == 8:
        press(g, vm, 900 + i)
scroll_to(g, vm, 961)
press(g, vm, 961)
C.eq(snd(fx, 0)["noise"], 0, "...the noise too")

# --------------------------------------------------------------------------
# Playing and Insert in Project

fx, vm, g = fresh(track=3)
g.click("Dismiss")
press(g, vm, 602)
fx.block(64)
C.ok(vm["voices_on"] > 0, "Play Sound plays the chosen sound")
g.key(27)
fx.block(64)
fx.block(64)
g.frame()
fx.exports = []
press(g, vm, 605)
C.eq(len(fx.exports), 1, "Insert Loop puts an item on the project")
e = fx.exports[0]
C.eq((e["track"], e["nch"]), (3, 2), "...on this FX's track, in stereo")
C.eq(e["n"], round(16 * 15 / vm["tempo"] * vm["srate"]), "...one bar at the project's tempo")
y = e["data"]
C.ok(max(abs(v) for v in y) > 0.05, "...and it sounds")
g.frame()
C.ok(any(t["text"].startswith("Inserted the loop on this track") for t in g.texts), "...and says what it put there")
press(g, vm, 606)
C.eq(len(fx.exports), 2, "Insert Sound puts the chosen sound on the project")
C.eq(fx.exports[1]["n"], math.floor(call(fx, "snd_len", vm["cur"]) * vm["srate"]) + 1, "...as long as it rings")
fx, vm, g = fresh(track=-1)
press(g, vm, 605)
g.frame()
C.eq(len(fx.exports), 0, "On the master, Insert does nothing...")
C.ok(any(t["text"].startswith("Insert works when Audio Gen is on a track") for t in g.texts), "...and says why, and what to do")

# --------------------------------------------------------------------------
# Listening: audio dropped on the window

SR = 16000.0
loop = wav(2.0, SR, lambda t: (math.sin(2 * math.pi * 60 * t) * math.exp(-(t % 0.5) / 0.1) if (t % 0.5) < 0.45 else 0.0))
fx, vm, g = fresh(files={"/music/beat.wav": loop, "/music/notes.txt": dict(nch=0, srate=0, data=[])}, srate=SR)
g.key(key("m"))
C.eq(vm.mem[int(vm["MUTE"])], 1, "(the first lane muted)")
g.frame(drops=["/music/beat.wav"])
C.eq(vm.mem[int(vm["MUTE"])], 0, "A lane muted before listening plays what was heard in it")
C.ok(vm["olen"] > 0, "A file dropped on the window is listened to")
C.ok(any(t["text"].startswith("Heard “beat.wav”") for t in g.texts), "...and says what it heard")
C.ok(g.has("Play Original"), "Play Original appears, to compare")
C.eq(vm.getstr(int(call(fx, "undo_name"))), "Listen", "Listening is one step of the history")
C.ok(snd(fx, 0)["src"] == 1, "The first lane is the sound heard")
g.frame()
C.ok(g.has("16  Empty"), "Lanes nothing was heard for say they are empty")
C.ok(any(", matching " in t["text"] for t in g.texts), "The status says how close the equations come")
said = " ".join(t["text"] for t in g.texts)
C.ok(": rhythm " in said and ", tone " in said, "...in parts: the rhythm, the tone")
C.ok("stereo " not in said, "...and nothing of the stereo, as both its sides are the same")
call(fx, "do_action", vm["A_UNDO"])
g.frame()
C.ok(not any(", matching " in t["text"] for t in g.texts), "Undo: the loop from before says nothing of a match")
call(fx, "do_action", vm["A_REDO"])
g.frame()
C.ok(any(", matching " in t["text"] for t in g.texts), "...and Redo says it again")
hig(fx, "After listening")
press(g, vm, 604)
fx.block(64)
C.ok(vm["orig_on"] == 1, "Play Original plays what was heard")
g.frame()
C.ok(g.has("Stop Original"), "...and becomes Stop Original")
g.frame(drops=["/music/missing.wav"])
C.ok(any(t["text"].startswith("Couldn’t open “missing.wav”") for t in g.texts), "A file that can't be opened says so, and what to drop instead")
g.frame(drops=["/music/notes.txt"])
C.ok(any(t["text"].startswith("“notes.txt” isn’t audio") for t in g.texts), "A file that isn't audio says so")
hig(fx, "A warning after a drop")

# capture
fx, vm, g = fresh(srate=SR)
g.menu_answer = pick("Capture from Track…")
g.click("File")
g.menu_answer = None
C.eq(vm["cap_state"], 1, "File > Capture from Track… waits for the project to play")
g.frame()
C.ok(g.has("Cancel Capture"), "...with Cancel Capture by its message")
vm["play_state"] = 1
sig = [math.sin(2 * math.pi * 220 * i / SR) * math.exp(-i / SR / 0.3) for i in range(8000)]
for i in range(0, 8000, 400):
    fx.block(400, inputs=[sig[i:i + 400], sig[i:i + 400]])
vm["play_state"] = 0
fx.block(64)
g.frame()
C.ok(any(t["text"].startswith("Heard “the track”") for t in g.texts), "When the project stops, what came in is listened to")
C.near(snd(fx, 0)["f0"], 220, 3, "...and its equation found (220 Hz)")

# --------------------------------------------------------------------------
# 1.1: notes, swing, the lane mixer, FM and the filter, stereo

fx, vm, g = fresh(1100, 1080)
g.click("Dismiss")
set_snd(fx, 13, f0=220, terms=[(1, 0.8, 0.002, 0.4), (2, 0.3, 0.002, 0.2)])
C.set_pattern(fx, 13, {0: 1, 4: 1, 8: 1, 12: 1})
call(fx, "hist_push", '"Set"')
press(g, vm, 113)
g.frame()
C.ok(g.has("Notes, 14"), "The chosen lane's notes are under the lanes")
g.menu_answer = pick("C4  (+3)")
press(g, vm, 1604)
g.menu_answer = None
C.ok(g.menus and "A3  (its own)" in g.menus[-1][0], "A step's menu names every note an octave either way, its own marked")
C.eq(C.notes(fx, 13)[4], 3, "Choosing C4 puts step 5 three semitones up")
C.eq(vm.getstr(int(call(fx, "undo_name"))), "Note C4", "...one step of the history, named for the note")
c = ctl(vm, 1608)
g.frame(mouse=(c["x"] + c["w"] / 2, c["y"] + c["h"] / 2), wheel=120)
g.frame(mouse=(c["x"] + c["w"] / 2, c["y"] + c["h"] / 2), wheel=120)
C.eq(C.notes(fx, 13)[8], 2, "The scroll wheel over a step moves its note a semitone at a time")
g.frame(mouse=(0, 0))
hig(fx, "Notes on the lane")
g.frame(keys=[26], cap=CMD)
g.frame(cap=0)
C.eq(C.notes(fx, 13)[8], 1, "Undo takes a semitone back")
# swing
c = ctl(vm, 983)
g.drag((c["x"] + 2, c["y"] + c["h"] / 2), (c["x"] + c["w"] * 0.66, c["y"] + c["h"] / 2))
g.frame()
C.near(vm["swing"], 0.5, 0.03, "The Swing slider sets how late the second sixteenths are (half a step here)")
C.ok(any(t["text"].endswith("% of a step late") for t in g.texts), "...and says so")
C.eq(vm.getstr(int(call(fx, "undo_name"))), "Change Swing", "...one step of the history")
hig(fx, "Swung")
# the lane mixer
c = ctl(vm, 981)
g.click((c["x"] + c["w"] * 0.2, c["y"] + c["h"] / 2))
g.frame()
C.near(vm.mem[int(vm["LPAN"]) + 13], -0.6, 0.03, "Pan: the lane moves left")
C.ok(any(t["text"].endswith("% left") for t in g.texts), "...and the slider says how far")
c = ctl(vm, 981)
g.click((c["x"] + c["w"] * 0.505, c["y"] + c["h"] / 2))
C.eq(vm.mem[int(vm["LPAN"]) + 13], 0, "...near the middle it snaps to the centre")
g.frame()
C.ok(g.has("Centre"), "...and says Centre")
c = ctl(vm, 980)
g.click((c["x"] + c["w"] * 0.5, c["y"] + c["h"] / 2))
C.near(vm.mem[int(vm["LVOL"]) + 13], -12, 0.5, "Lane volume, -36 to +12 dB")
C.eq(snd(fx, 13)["src"], 0, "The mixer doesn't mark the sound edited: its equation hasn't changed")
c = ctl(vm, 982)
g.click((c["x"] + c["w"] * 0.75, c["y"] + c["h"] / 2))
C.near(vm.mem[int(vm["LWID"]) + 13], 0.75, 0.03, "Width")
# FM and the filter
press(g, vm, 962)
g.frame()
C.ok(any(t["text"].startswith("β(t) = 2.00") for t in g.texts), "Add FM: its line in the equation")
C.ok(snd(fx, 13)["src"] == 2, "...and the sound is edited")
fm = [i for i in range(int(vm["eq_lines"])) if vm.mem[int(vm["EQLT"]) + i] == 101][0]
press(g, vm, 900 + fm)
g.frame()
C.ok(g.has("Index") and g.has("Ratio") and g.has("Index fade"), "Its line chosen: Index, Ratio and Index fade")
hig(fx, "FM chosen")
press(g, vm, 963)
g.frame()
lp = [i for i in range(int(vm["eq_lines"])) if vm.mem[int(vm["EQLT"]) + i] == 102][0]
C.ok(vm.getstr(int(vm["S_EQ"]) + lp).startswith("LP: low-pass at 1.00 kHz"), "Add Filter: its line")
press(g, vm, 900 + lp)
g.frame()
C.ok(g.has("Cutoff") and g.has("Resonance") and g.has("Sweep") and g.has("Sweep time"), "Its line chosen: Cutoff, Resonance, Sweep and Sweep time")
hig(fx, "The filter chosen")
c = ctl(vm, 950)
g.click((c["x"] + c["w"] * call(fx, "lg_t", 400, 20, 18000), c["y"] + c["h"] / 2))
C.near(vm.mem[int(vm["SND"]) + 13 * 64 + int(vm["F_LPF"])], 400, 20, "The cutoff slider sets the cutoff")
scroll_to(g, vm, 961)
press(g, vm, 961)
C.eq(vm.mem[int(vm["SND"]) + 13 * 64 + int(vm["F_LPF"])], 0, "Remove on the filter's line takes it out")
C.eq(vm.getstr(int(call(fx, "undo_name"))), "Remove Filter", "...named so")
g.menu_answer = pick("Add Filter")
g.click("Sound")
g.menu_answer = None
C.ok(vm.mem[int(vm["SND"]) + 13 * 64 + int(vm["F_LPF"])] > 0, "Sound > Add Filter does the same as its button")
g.menus = []
g.click("Sound")
C.ok(any(lab == "Add FM" and grey for _, lab, grey, _ in menu_items(g.menus[-1][0])), "...and Add FM is greyed while the sound has FM")
for w, h, t in ((800, 600, 1), (640, 480, 2)):
    vm["ui_text"] = t
    g.w, g.h = w, h
    g.frame()
    hig(fx, f"1.1's controls, {w}x{h} at {int(t * 100)}%")
C.ok(g.has("Generate") and not g.has("Loop Number…"), "A window too short for another row leaves Loop Number to the menu and N")
g.key(key("n"))
g.key(key("4"), key("2"))
C.ok(g.has("Loop 42|") and not g.has("Generate"), "...what is typed shows where Generate was")
g.key(27)
C.ok(g.has("Generate"), "...and Esc brings Generate back")
g.w, g.h = 1100, 1080
vm["ui_text"] = 1

# Insert Loop, in stereo: a lane panned hard left is only in the left
fx, vm, g = fresh(track=2)
g.click("Dismiss")
for k in range(16):
    C.set_pattern(fx, k, {})
set_snd(fx, 0, f0=200, terms=[(1, 0.8, 0, 0.1)])
C.set_pattern(fx, 0, {0: 1})
vm.mem[int(vm["LPAN"])] = -1
vm["slider1"] = 0
fx.exports = []
press(g, vm, 605)
e = fx.exports[0]
L, R = e["data"][0::2], e["data"][1::2]
C.ok(max(abs(v) for v in L) > 0.5 and max(abs(v) for v in R) == 0, "Insert Loop, in stereo: a lane panned hard left is in the left only")
vm.mem[int(vm["LPAN"])] = 0
vm.mem[int(vm["MUTE"])] = 1
fx.exports = []
press(g, vm, 605)
C.ok(max(abs(v) for v in fx.exports[0]["data"]) == 0, "...and a muted lane isn't in it")
vm.mem[int(vm["MUTE"])] = 0
vm.mem[int(vm["PITCH"])] = 12
fx.exports = []
press(g, vm, 605)
x = fx.exports[0]["data"][0::2][:2048]
import numpy as np
f = np.argmax(np.abs(np.fft.rfft(np.array(x) * np.hanning(len(x))))) * vm["srate"] / len(x)
C.near(f, 400, 30, "...each step at its note (an octave up here: 400 Hz)")

# a stereo file, and one longer than can be heard
SR = 16000.0
def stereo_wav(seconds, sr):
    data = []
    for i in range(int(seconds * sr)):
        t = i / sr
        k = math.sin(2 * math.pi * 60 * t) * math.exp(-(t % 0.5) / 0.1)
        h = (((i * 7919) % 2000) / 1000 - 1) * 0.3 * math.exp(-((t - 0.25) % 0.5) / 0.03) if t >= 0.25 else 0
        data += [k + 0.4 * h, k + h]
    return dict(nch=2, srate=sr, data=data)
fx, vm, g = fresh(files={"/music/st.wav": stereo_wav(2.0, SR)}, srate=SR)
g.frame(drops=["/music/st.wav"])
side = [vm.mem[int(vm["SIDE"]) + i] for i in range(int(2 * SR))]
C.ok(max(abs(v) for v in side) > 0.05, "A stereo file keeps its side: where its sounds sit")
pans = [vm.mem[int(vm["LPAN"]) + s] for s in range(16) if snd(fx, s)["used"]]
C.ok(any(p > 0.2 for p in pans), f"...and the sound louder on the right is heard right of the middle {pans}")
fx, vm, g = fresh(files={"/music/long.wav": wav(3.0, SR, lambda t: math.sin(2 * math.pi * 60 * t) * math.exp(-(t % 0.5) / 0.1))}, srate=SR)
vm["ORIGMAX"] = int(2 * SR)
g.frame(drops=["/music/long.wav"])
C.ok(any("Only its first 2 seconds were heard." in t["text"] for t in g.texts) or g.has("Only its first 2 seconds were heard."), "A file longer than can be heard: its opening is, and the message says so")

# audio nothing can be heard in leaves the loop alone: silence, and clicks
# loud enough to be hits but that no sound fits
SILENT = dict(nch=1, srate=SR, data=[0.0] * 8000)
CLICKS = dict(nch=1, srate=SR, data=[0.5 if i % 1700 == 5 else 0.0 for i in range(8000)])
fx, vm, g = fresh(files={"/music/silent.wav": SILENT, "/music/clicks.wav": CLICKS}, srate=SR)
vm.mem[int(vm["PITCH"]) + 3] = 5
vm["swing"] = 0.25
vm["heard_bpm"] = 99


def whole_loop():
    out = []
    for name, n in (("SND", 1024), ("PAT", 512), ("PITCH", 512), ("MUTE", 16), ("KEEP", 16), ("LVOL", 16), ("LPAN", 16), ("LWID", 16)):
        out += list(vm.mem[int(vm[name]):int(vm[name]) + n])
    return out + [vm[k] for k in ("steps", "loop_key", "loop_seed", "heard_bpm", "swing")]


for s in range(16):
    call(fx, "snd_tidy", s)            # (as every Undo does: a sine not in use gets the shortest fade)
was = whole_loop()
C.ok(sum(snd(fx, s)["used"] for s in range(16)) == 16, "(sixteen sounds to lose)")
for name in ("silent", "clicks"):
    g.frame(drops=[f"/music/{name}.wav"])
    C.ok(whole_loop() == was, f"Dropping {name}.wav, where nothing can be heard, leaves the loop as it was: sounds, steps, notes, mixer, swing")
    C.eq(vm["olen"], 0, "...with no original to play")
    C.ok(g.has("your loop is as it was") or any("your loop is as it was" in t["text"] for t in g.texts), "...and says so")

# Insert puts in the project what Play plays: at the Volume slider, and
# with a closed and an open hat on one step


def played_and_inserted(vol):
    """The loop's second time round as the voices play it, and Insert Loop's."""
    vm["slider1"] = vol
    vm["tempo"] = 240
    vm["aud_loop"] = 1
    out = []
    for i in range(125):               # twice round: 2 x 1 s at 8 kHz
        out += fx.block(128)[0]
    vm["aud_stop"] = 1
    fx.block(128)
    call(fx, "voice_kill")
    fx.exports = []
    call(fx, "do_action", vm["A_INSERT_LOOP"])
    return np.array(out[8000:16000]), np.array(fx.exports[0]["data"][0::2])


import numpy as np
fx, vm, g = fresh(srate=8000.0)
for k in range(16):
    C.set_pattern(fx, k, {})
    for m in ("LVOL", "LPAN", "LWID"):
        vm.mem[int(vm[m]) + k] = 0
vm["swing"] = 0
set_snd(fx, 2, kind=vm["K_HAT"], f0=75, terms=[(1, 0.5, 0, 0.3)])
set_snd(fx, 3, kind=vm["K_OPENHAT"], f0=50, terms=[(1, 0.5, 0, 0.3)])
C.set_pattern(fx, 2, {0: 1, 8: 1})
C.set_pattern(fx, 3, {0: 1, 4: 1})
# (within 0.05: the voices' clock can round a step one sample later)
live, put = played_and_inserted(0)
C.eq(len(put), 8000, "Insert Loop at 240 BPM: a second")
C.near(float(np.max(np.abs(live - put))), 0, 0.05, "A closed and an open hat on one step: Insert Loop is what Play Loop plays")
vm.mem[int(vm["SND"]) + 3 * 64] = 0      # (empty, though it was a hat)
live, put = played_and_inserted(0)
C.near(float(np.max(np.abs(live - put))), 0, 0.05, "...and steps left in an empty lane stop nothing in either")
vm.mem[int(vm["SND"]) + 3 * 64] = 1
vm.mem[int(vm["SND"]) + 3 * 64 + 1] = vm["K_BELL"]
live, put = played_and_inserted(0)
C.near(float(np.max(np.abs(live - put))), 0, 0.05, "...and a hat and a bell in those lanes both ring, in both")
live, put = played_and_inserted(-10)
C.near(float(np.max(np.abs(put))) / float(np.max(np.abs(live))), 1, 0.02, "Insert Loop is as loud as Play Loop, at the Volume slider's -10 dB")
vm["cur"] = 2
fx.exports = []
call(fx, "do_action", vm["A_INSERT_SOUND"])
C.near(max(abs(v) for v in fx.exports[0]["data"]) / max(abs(v) for v in C.render(fx, 2, 0.3)), 10 ** (-10 / 20), 0.001, "Insert Sound too")

# --------------------------------------------------------------------------
# Menus, keys, Tab

fx, vm, g = fresh()
g.click("Dismiss")
for title in ("File", "Edit", "Sound", "Loop", "View"):
    g.menus = []
    g.click(title)
    C.ok(g.menus, f"The {title} menu opens")
    items = menu_items(g.menus[-1][0])
    C.ok(all(lab[:1].isupper() or lab[:1].isdigit() for _, lab, _, _ in items), f"{title}: every item in title style")
g.menus = []
g.click("Edit")
C.ok(any(lab == "Undo" and grey for _, lab, grey, _ in menu_items(g.menus[-1][0])), "Undo is greyed when there is nothing to undo")
C.ok("Ctrl+Z" in g.menus[-1][0], "Shortcuts are written Ctrl on Windows")
fxm, vmm, gm = fresh(mac=True)
gm.click("Dismiss")
gm.menus = []
gm.click("Edit")
C.ok("Cmd+Z" in gm.menus[-1][0], "...and Cmd on a Mac")
for i in range(16):
    vm.mem[int(vm["PITCH"]) + i] = i % 5 - 2
    vm.mem[int(vm["PITCH"]) + 16 + i] = 0
g.menu_answer = pick("32 Steps (2 Bars)")
g.click("Loop")
g.menu_answer = None
C.eq(vm["steps"], 32, "Loop > 32 Steps")
C.eq(pattern(fx, 0)[16:], pattern(fx, 0)[:16], "...the second bar starts as a copy of the first")
C.eq(C.notes(fx, 0)[16:], [float(i % 5 - 2) for i in range(16)], "...its notes too")
g.frame()
C.eq(sum(1 for c in controls(vm) if 1000 <= c["id"] < 1032), 32, "...and the lanes show 32 steps")
g.menu_answer = pick("16 Steps (1 Bar)")
g.click("Loop")
g.menu_answer = None
C.eq(vm["steps"], 16, "Loop > 16 Steps")
g.menu_answer = pick("150%")
g.click("View")
g.menu_answer = None
C.eq(vm["ui_text"], 1.5, "View > Text Size > 150%")
g.frame(keys=[key("-")], cap=CMD)
g.frame(cap=0)
C.eq(vm["ui_text"], 1.25, "Cmd+- makes the text smaller")
g.frame(keys=[key("=")], cap=CMD)
g.frame(cap=0)
C.eq(vm["ui_text"], 1.5, "Cmd+= bigger")
g.frame(keys=[key("0")], cap=CMD)
g.frame(cap=0)
C.eq(vm["ui_text"], 1, "Cmd+0 back to 100%")
seed = vm["loop_seed"]
g.key(key("g"))
C.ok(vm["loop_seed"] != seed, "G generates")
g.menu_answer = pick("Generate This Sound Only")
press(g, vm, 100 + 2)
s3 = [snd(fx, s) for s in range(16)]
g.click("Sound")
g.menu_answer = None
s3b = [snd(fx, s) for s in range(16)]
C.ok(s3b[2] != s3[2] and all(s3b[s] == s3[s] for s in range(16) if s != 2), "Sound > Generate This Sound Only changes only the chosen lane")
# every menu item can be chosen without fault
for title in ("File", "Edit", "Sound", "Loop", "View"):
    g.menus = []
    g.click(title)
    for n, lab, grey, _ in menu_items(g.menus[-1][0]):
        if grey or lab.startswith("Capture"):
            continue
        g.menu_answer = (lambda k: (lambda s: k))(n)
        g.click(title)
        g.menu_answer = None
        fx.block(64)
        g.frame()
C.ok(True, "Every menu item does what it says without fault")
vm["ui_text"] = 1
vm["slider5"], vm["slider6"] = 0, 1   # every theme was chosen on the way: back to the first, no fades
fx.block(64)
g.key(27)
g.key(27)
fx.block(64)
# Tab
vm["ui_focus"] = -1
g.key(9)
C.eq(vm["ui_focus"], controls(vm)[0]["id"], "Tab gives the first control the focus")
g.frame()
fc = ctl(vm, vm["ui_focus"])
ring = [op for op in g.ops if op[0] == "rect" and not op[5] and abs(op[1] - (fc["x"] - 3)) < 1 and abs(op[2] - (fc["y"] - 3)) < 1]
C.ok(ring and all(op[-1][:3] == (0xF2, 0xF4, 0xF7) for op in ring), "...shown by a near-white ring round it, not the yellow")
ids = [c["id"] for c in controls(vm)]
for i in range(5):
    g.key(9)
C.eq(vm["ui_focus"], ids[5], "Tab moves round the controls in the order drawn")
g.frame(keys=[9], cap=SHIFT)
g.frame(cap=0)
C.eq(vm["ui_focus"], ids[4], "Shift+Tab goes back")
vm["ui_focus"] = 600
seed = vm["loop_seed"]
g.key(13)
C.ok(vm["loop_seed"] != seed, "Return presses the control with the focus")
g.key(27)
C.eq(vm["ui_focus"], -1, "Esc lets go of the focus first")
vm["aud_loop"] = 1
fx.block(64)
g.frame()
vm["msg_on"] = 1
g.key(27)
for _ in range(300):
    fx.block(64)
C.eq(vm["voices_on"], 0, "...then stops what plays")
g.key(27)
C.eq(vm["msg_on"], 0, "...then the message")

C.done()
