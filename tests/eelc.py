"""The scripts' pure functions in C, so the tests don't take hours.

eel.py reads the EEL2 and checks it as strictly as ever; this turns the
functions it read that only reckon (numbers, variables, memory, the FFT: no
strings, files or drawing) into C by the same rules, op for op and in the same
order, and puts them in place of the closures. Listening runs some hundred
times faster. With no C compiler, or AUDIO_GEN_PY=1, the closures run
instead: the answers are the same to the last bit (test_eelc.py).
"""

import ctypes
import hashlib
import os
import re
import shutil
import subprocess
import tempfile

MATHS = {"sin": 1, "cos": 1, "tan": 1, "asin": 1, "acos": 1, "atan": 1, "atan2": 2, "sqrt": 1, "exp": 1,
         "log": 1, "log10": 1, "abs": 1, "floor": 1, "ceil": 1, "sqr": 1, "min": 2, "max": 2, "pow": 2,
         "sign": 1, "invsqrt": 1}
MEMORY = {"memset": 3, "memcpy": 3, "fft": 2, "ifft": 2, "fft_permute": 2, "fft_ipermute": 2}

HEAD = r"""
#include <math.h>
#include <string.h>
#include <stdint.h>
typedef double D;
static D *V, *M; static double MAXM; static int ERR; static int64_t *N;
static D (*FFT)(D, D, int);
#define CLOSE 0.00001
#define T(x) ({ D t_ = (x); t_ >= CLOSE || t_ <= -CLOSE; })
/* Python's maths raises where C gives an infinity: eel.py makes that nan */
static inline D fin(D r) { return isinf(r) ? NAN : r; }
static inline D m_sin(D x) { return sin(x); }
static inline D m_cos(D x) { return cos(x); }
static inline D m_tan(D x) { return tan(x); }
static inline D m_asin(D x) { return asin(x); }
static inline D m_acos(D x) { return acos(x); }
static inline D m_atan(D x) { return atan(x); }
static inline D m_atan2(D y, D x) { return atan2(y, x); }
static inline D m_sqrt(D x) { return sqrt(fabs(x)); }
static inline D m_exp(D x) { D r = exp(x); return isinf(x) ? r : fin(r); }
static inline D m_log(D x) { D r = log(x); return isinf(x) ? r : fin(r); }
static inline D m_log10(D x) { D r = log10(x); return isinf(x) ? r : fin(r); }
static inline D m_abs(D x) { return fabs(x); }
static inline D m_floor(D x) { return fin(floor(x)) + 0.0; }
static inline D m_ceil(D x) { return fin(ceil(x)) + 0.0; }
static inline D m_sqr(D x) { return x * x; }
static inline D m_min(D a, D b) { return b < a ? b : a; }
static inline D m_max(D a, D b) { return b > a ? b : a; }
static inline D m_pow(D a, D b) { D r = pow(a, b); return isinf(a) || isinf(b) ? r : fin(r); }
static inline D m_sign(D x) { return (x > 0) - (x < 0); }
static inline D m_invsqrt(D x) { return x == 0 ? NAN : 1 / sqrt(x); }
static inline int64_t I(D x) { return x != x || x >= 9.2e18 || x <= -9.2e18 ? 0 : (int64_t)x; }
static inline int64_t A(D x) { D a = x + CLOSE; return a >= 0 && a < MAXM ? (int64_t)a : -1; }
static inline D rd(D x) { int64_t a = A(x); return a >= 0 ? M[a] : 0.0; }
static inline void wr(D x, D v) { int64_t a = A(x); if (a >= 0) M[a] = v; }
static inline D dv(D x, D y) { return y == 0 ? (x == 0 ? 0.0 : copysign(INFINITY, x)) : x / y; }
static inline D md(D x, D y) { x = fabs(x); y = fabs(y); if (x != x || isinf(x)) x = 0; if (y != y || isinf(y)) y = 0; y = trunc(y); return y ? fmod(trunc(x), y) : 0.0; }
static D m_memset(D d, D v, D n) { int64_t a = A(d), k = I(n), i; if (a >= 0) { if (k > MAXM - a) k = (int64_t)MAXM - a; for (i = 0; i < k; i++) M[a + i] = v; } return d; }
static D m_memcpy(D d, D s, D n) { int64_t a = A(d), b = A(s), k = I(n); if (a >= 0 && b >= 0 && k > 0) { if (k > MAXM - a) k = (int64_t)MAXM - a; if (k > MAXM - b) k = (int64_t)MAXM - b; memmove(M + a, M + b, k * sizeof(D)); } return d; }
static D m_fft(D a, D n) { return FFT(a, n, 0); }
static D m_ifft(D a, D n) { return FFT(a, n, 1); }
static D m_fft_permute(D a, D n) { return a; }
static D m_fft_ipermute(D a, D n) { return a; }
"""

BIN = {"+": "x + y", "-": "x - y", "*": "x * y", "/": "dv(x, y)", "%": "md(x, y)", "^": "m_pow(x, y)",
       "&": "(D)(I(x) & I(y))", "|": "(D)(I(x) | I(y))", "~": "(D)(I(x) ^ I(y))",
       "<<": "(D)(((uint64_t)I(x) << (I(y) & 63)) & 0xFFFFFFFFu)", ">>": "(D)(I(x) >> (I(y) & 63))",
       "<": "(D)(x < y)", ">": "(D)(x > y)", "<=": "(D)(x <= y)", ">=": "(D)(x >= y)",
       "==": "(D)(fabs(x - y) < CLOSE)", "!=": "(D)!(fabs(x - y) < CLOSE)", "===": "(D)(x == y)", "!==": "(D)(x != y)"}


class NotPure(Exception):
    pass


class Maker:
    def __init__(self, vm):
        self.vm = vm
        self.done = {}       # name -> C name
        self.count = {}      # every function called -> its counter
        self.out = []

    def tick(self, name):
        return f"N[{self.count.setdefault(name, len(self.count))}]++"

    def slot(self, name, scope):
        name = name.lower()
        return scope[name] if name in scope else self.vm.slot(name)

    def e(self, n, s):
        """n as a C expression, its parts worked out in EEL2's order."""
        k = n[0]
        e = lambda x: self.e(x, s)
        if k == "num":
            return f"({n[1]!r})"
        if k == "var":
            return f"V[{self.slot(n[1], s)}]"
        if k == "seq":
            if any(x[0] == "function" for x in n[1]):
                raise NotPure
            return "({ " + " ".join(e(x) + ";" for x in n[1]) + " })" if n[1] else "0.0"
        if k == "if":
            return f"(T({e(n[1])}) ? {e(n[2]) if n[2] is not None else '0.0'} : {e(n[3]) if n[3] is not None else '0.0'})"
        if k in ("and", "or"):
            return f"((D)(T({e(n[1])}) {'&&' if k == 'and' else '||'} T({e(n[2])})))"
        if k == "neg":
            return f"(-{e(n[1])})"
        if k == "not":
            return f"((D)!T({e(n[1])}))"
        if k == "bin":
            return f"({{ D x_ = {e(n[2])}; D y_ = {e(n[3])}; {self.op(n[1])}; }})"
        if k == "mem":
            return f"({{ D x_ = {e(n[1])}; D y_ = {e(n[2])}; rd(x_ + y_); }})"
        if k == "assign":
            _, op, t, r = n
            if t[0] == "var":
                v = f"V[{self.slot(t[1], s)}]"
                if op == "=":
                    return f"({{ D v_ = {e(r)}; {v} = v_; v_; }})"
                return f"({{ D y_ = {e(r)}; D x_ = {v}; D v_ = {self.op(op[:-1])}; {v} = v_; v_; }})"
            if t[0] == "mem":
                a = f"D b_ = {e(t[1])}; D i_ = {e(t[2])}; D a_ = b_ + i_;"
                if op == "=":
                    return f"({{ {a} D v_ = {e(r)}; wr(a_, v_); v_; }})"
                return f"({{ {a} D y_ = {e(r)}; D x_ = rd(a_); D v_ = {self.op(op[:-1])}; wr(a_, v_); v_; }})"
            raise NotPure
        if k == "loop" and len(n[1]) == 2:
            return (f"({{ int64_t n_ = I({e(n[1][0])}); D r_ = 0; if (n_ > 1000000) ERR = 1; else "
                    f"for (int64_t q_ = 0; q_ < n_ && !ERR; q_++) r_ = {e(n[1][1])}; r_; }})")
        if k == "while2":
            return (f"({{ int64_t q_ = 0; while (!ERR && T({e(n[1])})) {{ {e(n[2])}; if (++q_ > 1000000) ERR = 2; }} 0.0; }})")
        if k == "call":
            name = n[1].lower()
            args = [e(a) for a in n[2]]
            sets = " ".join(f"D p{i}_ = {a};" for i, a in enumerate(args))
            if name in self.vm.funcs:
                f = self.function(name)
                slots = self.vm.funcs[name][1]
                puts = " ".join(f"V[{sl}] = p{i}_;" for i, sl in enumerate(slots))
                return f"({{ {sets} {puts} {self.tick(name)}; {f}(); }})"
            want = MATHS.get(name) or MEMORY.get(name)
            if want is None or want != len(args):
                raise NotPure
            return f"({{ {sets} {self.tick(name)}; m_{name}({', '.join(f'p{i}_' for i in range(want))}); }})"
        raise NotPure

    def op(self, op):
        return re.sub(r"\b([xy])\b", r"\1_", BIN[op])

    def function(self, name):
        if name in self.done:
            if self.done[name] is None:
                raise NotPure
            return self.done[name]
        self.done[name] = None
        params, scope, body = self.vm.source[name]
        c = "f_" + re.sub(r"\W", "_", name)
        text = f"static D {c}(void) {{ return {self.e(body, scope)}; }}\n"
        self.out.append(text)
        self.done[name] = c
        return c


def build(src):
    cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
    if not cc:
        return None
    where = os.path.join(tempfile.gettempdir(), f"audio-gen-eelc-{os.getuid() if hasattr(os, 'getuid') else 0}")
    os.makedirs(where, mode=0o700, exist_ok=True)
    if hasattr(os, "getuid") and (os.stat(where).st_uid != os.getuid() or os.stat(where).st_mode & 0o022):
        where = tempfile.mkdtemp()   # (someone else could have put the library there)
    lib = os.path.join(where, hashlib.sha256(src.encode()).hexdigest()[:24] + ".so")
    if not os.path.exists(lib):
        fd, c = tempfile.mkstemp(suffix=".c", dir=where)
        with os.fdopen(fd, "w") as f:
            f.write(src)
        # (no fused multiply-adds: they round once where Python rounds twice)
        r = subprocess.run([cc, "-std=gnu11", "-O1", "-ffp-contract=off", "-fno-builtin", "-w", "-fbracket-depth=2048",
                            "-shared", "-fPIC", "-o", c + ".so", c, "-lm"], capture_output=True, text=True)
        if r.returncode and "bracket-depth" in r.stderr:
            r = subprocess.run([cc, "-std=gnu11", "-O1", "-ffp-contract=off", "-fno-builtin", "-w",
                                "-shared", "-fPIC", "-o", c + ".so", c, "-lm"], capture_output=True, text=True)
        os.unlink(c)
        if r.returncode:
            raise RuntimeError("the C made from the scripts didn't compile:\n" + r.stderr[:2000])
        os.replace(c + ".so", lib)
    return ctypes.CDLL(lib)


def speed_up(vm):
    """Puts C in place of every pure function of vm. Returns how many."""
    if os.environ.get("AUDIO_GEN_PY"):
        return 0
    # which are pure; then only those, in the order the scripts have them
    good = []
    m = Maker(vm)
    for name in vm.source:
        try:
            m.function(name)
            good.append(name)
        except NotPure:
            pass
    m = Maker(vm)
    for name in good:
        m.function(name)
    entry = "".join(
        f"D go_{m.done[n]}(D *v, D *m, double mm, int64_t *n, void *f, int *err) "
        f"{{ V = v; M = m; MAXM = mm; N = n; FFT = f; ERR = 0; D r = {m.done[n]}(); *err = ERR; return r; }}\n" for n in good)
    lib = build(HEAD + "".join(m.out) + entry)
    if lib is None:
        return 0
    proto = ctypes.CFUNCTYPE(ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_int)
    fft, ifft = vm.builtins["fft"][0], vm.builtins["ifft"][0]
    failed = []

    def fft_(a, n, inverse):
        try:
            return (ifft if inverse else fft)(a, n)
        except Exception as x:      # (raised again once C is done)
            failed.append(x)
            return a
    cb = proto(fft_)
    names = sorted(m.count, key=m.count.get)
    N = (ctypes.c_int64 * max(1, len(names)))()
    err = ctypes.c_int()
    D = ctypes.POINTER(ctypes.c_double)
    vp = ctypes.cast(vm.V.buffer_info()[0], D)
    mp = ctypes.cast(vm.mem.buffer_info()[0], D)
    from eel import EelError

    def wrap(name):
        f = getattr(lib, "go_" + m.done[name])
        f.restype = ctypes.c_double
        f.argtypes = [D, D, ctypes.c_double, ctypes.POINTER(ctypes.c_int64), proto, ctypes.POINTER(ctypes.c_int)]

        def run():
            r = f(vp, mp, float(vm.maxmem), N, cb, ctypes.byref(err))
            for i, c in enumerate(N):
                if c:
                    vm.calls[names[i]] = vm.calls.get(names[i], 0) + c
            ctypes.memset(N, 0, ctypes.sizeof(N))
            if failed:
                raise failed.pop()
            if err.value:
                raise EelError(f"{name}: " + ("loop over a million" if err.value == 1 else "while ran over a million times"))
            return r
        return run
    for name in good:
        vm.funcs[name][2] = wrap(name)
    vm.native = good
    return len(good)
