# Starting a fresh session

Paste the prompt below into a new Claude Code session on this repository.
Update it at the end of each session.

---

I'm continuing work on **Audio Gen**, my JSFX for REAPER: a generative
drum machine whose sixteen sounds are equations (sines that rise, ring and
fall in pitch, and a band of noise) on a pattern of steps. Generate makes
a loop from a number; every number of every equation can be edited; audio
dropped on the window is turned into the equations that come closest. I'm
a musician, not a programmer, so please explain everything in musical
terms, with numbers you've measured.

Where we are: **version 1.6** (1.1: each step's note, swing, a mixer per
lane and stereo, FM and a filter in the equation, longer listening; 1.1.1:
it loads in REAPER's EEL2 - 1.1 had a function calling itself; 1.2: Kalibre's themes, and fades; 1.4:
twenty themes; 1.4.1: fixes from a review; 1.5: a loop from a typed number, the match
in parts; 1.6: full loops heard closer). It follows the house style of my
Good Idea and Audio Drawer repos and Apple's HIG. It has passed every test
outside REAPER (911 checks), and loads, plays and listens in REAPER's own
EEL2 as my DAW Kalibre runs it, but has **not been opened in REAPER itself
yet** - if I report what happens when I load it, start there. Kalibre has
1.4.1 since its 1.1.6; 1.6 is copied into its folder, tested there, but not
committed. GitHub runs the tests on every pull request and every
push to `main`. The latest chat is in `docs/Audio Gen backup 010127.odt`; the
ones before are `311226`, `081226` and `041226`.

What I've said I want next, or what was left open (see CLAUDE.md's last
section): two sounds always struck together, as a kick and a bass on the
same steps, mostly come back as one; swung hats on every sixteenth match about 75%; some loops come back
more than 6 dB too quiet (21 of 160 made to test); a bell with a louder snare
just after it is sometimes not heard. The review's ideas are done; listening is
still weakest at pitch (51%) and rhythm (65%) in full loops (0022).

Before you change anything, please:

1. Read `CLAUDE.md` all the way through - especially "EEL2, as REAPER
   reads it" and "What has been learned".
2. Skim `docs/decisions/README.md` and the latest session log in
   `docs/sessions/`.
3. Run `tools/test.sh` (Python 3 with numpy and Pillow) and confirm
   everything passes.

At the end of a session, back up the chat with `tools/backup.py` (a new
dated `.odt` in `docs/`) and update this prompt.

How I like the work done: every change is a release - tests for what the
change promises, each proved to bite with `tools/bite.sh`, then the version
in `Audio Gen.jsfx`, a decision record, CLAUDE.md, the README and the
session log, a commit, a new `<version>` in `index.xml` pinned to that
commit with a changelog in my words, and a push. Don't open a pull request
unless I ask. Settle what a sensible default can settle and tell me; ask
me only what is mine to decide.
