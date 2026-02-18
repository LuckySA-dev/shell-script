"""
Generate short WAV sound effects for the Shell Sort Manim animation.
Each file is a tiny synthesized tone / noise burst.
"""

import struct, wave, math, os, random

OUT_DIR = os.path.join(os.path.dirname(__file__), "sfx")
os.makedirs(OUT_DIR, exist_ok=True)

SAMPLE_RATE = 44100


def _write_wav(filename: str, samples: list[float], sample_rate=SAMPLE_RATE):
    """Write mono 16-bit WAV from float samples in [-1, 1]."""
    path = os.path.join(OUT_DIR, filename)
    n = len(samples)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        raw = b""
        for s in samples:
            s = max(-1.0, min(1.0, s))
            raw += struct.pack("<h", int(s * 32767))
        wf.writeframes(raw)
    print(f"  ✔ {path}  ({n} samples, {n/sample_rate:.3f}s)")


def _envelope(n: int, attack=0.05, release=0.15) -> list[float]:
    """Simple linear attack/release envelope."""
    env = []
    att_samples = int(SAMPLE_RATE * attack)
    rel_samples = int(SAMPLE_RATE * release)
    for i in range(n):
        if i < att_samples:
            env.append(i / att_samples)
        elif i > n - rel_samples:
            env.append((n - i) / rel_samples)
        else:
            env.append(1.0)
    return env


# ─────────────────────────────────────────────────────
#  1. compare — short bright blip (high pitch)
# ─────────────────────────────────────────────────────
def gen_compare():
    dur = 0.08
    freq = 880
    n = int(SAMPLE_RATE * dur)
    env = _envelope(n, attack=0.005, release=0.03)
    samples = [0.35 * env[i] * math.sin(2 * math.pi * freq * i / SAMPLE_RATE) for i in range(n)]
    _write_wav("compare.wav", samples)


# ─────────────────────────────────────────────────────
#  2. swap — descending two-tone (boop-bop)
# ─────────────────────────────────────────────────────
def gen_swap():
    dur = 0.15
    n = int(SAMPLE_RATE * dur)
    env = _envelope(n, attack=0.005, release=0.04)
    samples = []
    for i in range(n):
        t = i / SAMPLE_RATE
        # slide from 660 → 440 Hz
        freq = 660 - (220 * t / dur)
        samples.append(0.40 * env[i] * math.sin(2 * math.pi * freq * t))
    _write_wav("swap.wav", samples)


# ─────────────────────────────────────────────────────
#  3. ok — gentle ding (already sorted pair)
# ─────────────────────────────────────────────────────
def gen_ok():
    dur = 0.10
    freq = 1200
    n = int(SAMPLE_RATE * dur)
    env = _envelope(n, attack=0.005, release=0.05)
    samples = [0.25 * env[i] * math.sin(2 * math.pi * freq * i / SAMPLE_RATE) for i in range(n)]
    _write_wav("ok.wav", samples)


# ─────────────────────────────────────────────────────
#  4. whoosh — noise sweep for transitions
# ─────────────────────────────────────────────────────
def gen_whoosh():
    dur = 0.35
    n = int(SAMPLE_RATE * dur)
    env = _envelope(n, attack=0.02, release=0.15)
    random.seed(42)
    samples = []
    for i in range(n):
        noise = random.uniform(-1, 1)
        # band-pass-ish via simple moving freq modulation
        t = i / SAMPLE_RATE
        freq = 200 + 600 * (t / dur)
        mod = math.sin(2 * math.pi * freq * t)
        samples.append(0.20 * env[i] * noise * abs(mod))
    _write_wav("whoosh.wav", samples)


# ─────────────────────────────────────────────────────
#  5. pop — array element appear
# ─────────────────────────────────────────────────────
def gen_pop():
    dur = 0.06
    freq = 1000
    n = int(SAMPLE_RATE * dur)
    env = _envelope(n, attack=0.003, release=0.03)
    samples = [0.30 * env[i] * math.sin(2 * math.pi * freq * i / SAMPLE_RATE) for i in range(n)]
    _write_wav("pop.wav", samples)


# ─────────────────────────────────────────────────────
#  6. success — rising three-note arpeggio
# ─────────────────────────────────────────────────────
def gen_success():
    freqs = [523.25, 659.25, 783.99]  # C5, E5, G5
    note_dur = 0.12
    gap_dur = 0.04
    samples = []
    for fi, freq in enumerate(freqs):
        n_note = int(SAMPLE_RATE * note_dur)
        env = _envelope(n_note, attack=0.008, release=0.04)
        for i in range(n_note):
            samples.append(0.35 * env[i] * math.sin(2 * math.pi * freq * i / SAMPLE_RATE))
        if fi < len(freqs) - 1:
            samples.extend([0.0] * int(SAMPLE_RATE * gap_dur))
    _write_wav("success.wav", samples)


# ─────────────────────────────────────────────────────
#  7. reveal — dramatic low hit for big reveals (Shell Sort title, O(n²))
# ─────────────────────────────────────────────────────
def gen_reveal():
    dur = 0.40
    freq = 180
    n = int(SAMPLE_RATE * dur)
    env = _envelope(n, attack=0.01, release=0.25)
    samples = []
    for i in range(n):
        t = i / SAMPLE_RATE
        # sub bass + harmonic
        s = 0.40 * math.sin(2 * math.pi * freq * t)
        s += 0.15 * math.sin(2 * math.pi * freq * 2 * t)
        samples.append(s * env[i])
    _write_wav("reveal.wav", samples)


# ─────────────────────────────────────────────────────
#  8. tick — tiny click for graph/text line appear
# ─────────────────────────────────────────────────────
def gen_tick():
    dur = 0.03
    freq = 2000
    n = int(SAMPLE_RATE * dur)
    env = _envelope(n, attack=0.002, release=0.015)
    samples = [0.25 * env[i] * math.sin(2 * math.pi * freq * i / SAMPLE_RATE) for i in range(n)]
    _write_wav("tick.wav", samples)


# ─────────────────────────────────────────────────────
#  9. pass_done — chime for completing a pass
# ─────────────────────────────────────────────────────
def gen_pass_done():
    freqs = [784, 988]  # G5, B5
    note_dur = 0.10
    samples = []
    for freq in freqs:
        n_note = int(SAMPLE_RATE * note_dur)
        env = _envelope(n_note, attack=0.005, release=0.04)
        for i in range(n_note):
            samples.append(0.30 * env[i] * math.sin(2 * math.pi * freq * i / SAMPLE_RATE))
    _write_wav("pass_done.wav", samples)


if __name__ == "__main__":
    print("Generating sound effects…")
    gen_compare()
    gen_swap()
    gen_ok()
    gen_whoosh()
    gen_pop()
    gen_success()
    gen_reveal()
    gen_tick()
    gen_pass_done()
    print("Done!")
