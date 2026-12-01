# Original downtempo lounge bed (Buddha-Bar-like mood, all synthesised here, no samples).
# 96 BPM, D minor / modal: soft half-time kick, hand percussion (tabla/darbuka-like), deep sub,
# warm pads with long reverb, sparse plucked-string (oud-like, Karplus-Strong) motif.
import numpy as np
from scipy import signal

def build(N, SR, DUR, broll, seed=96):
    rng = np.random.default_rng(seed)
    BPM = 96.0; BEAT = 60 / BPM; S16 = BEAT / 4; BAR = 4 * BEAT
    dry = np.zeros((N, 2)); wet_in = np.zeros((N, 2))
    t = np.arange(N) / SR

    def put(buf, x, start, gain, pan):
        a = int(start * SR)
        if a >= N or a < 0: return
        n = min(len(x), N - a)
        buf[a:a + n, 0] += x[:n] * gain * np.cos((pan + 1) * np.pi / 4) * 1.414
        buf[a:a + n, 1] += x[:n] * gain * np.sin((pan + 1) * np.pi / 4) * 1.414

    def env(n, a, d):
        tt = np.arange(n) / SR
        return np.minimum(tt / a, 1) * np.exp(-tt / d)

    # --- drums (soft)
    def kick():
        n = int(0.55 * SR); tt = np.arange(n) / SR
        f = 44 + 40 * np.exp(-tt * 22)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5.5)
        return np.tanh(1.2 * x) * 0.8
    def hand(f0, d, bend, noise, damp):
        n = int(d * SR); tt = np.arange(n) / SR
        f = f0 * (1 + bend * np.exp(-tt * 35))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * damp)
        x += 0.35 * np.sin(2 * np.pi * np.cumsum(f * 2.04) / SR) * np.exp(-tt * damp * 1.8)
        nz = signal.lfilter(*signal.butter(2, 2500 / (SR / 2), "high"), rng.standard_normal(n)) * np.exp(-tt * 90) * noise
        return (x + nz) * 0.6
    def shaker():
        n = int(0.09 * SR); tt = np.arange(n) / SR
        x = signal.lfilter(*signal.butter(2, 6000 / (SR / 2), "high"), rng.standard_normal(n))
        return x * np.minimum(tt / 0.02, 1) * np.exp(-tt * 38)
    def snap():
        n = int(0.2 * SR); tt = np.arange(n) / SR
        x = signal.lfilter(*signal.butter(2, [1200 / (SR / 2), 4500 / (SR / 2)], "band"), rng.standard_normal(n))
        return x * np.exp(-tt * 28)

    K = kick()
    DOUM = hand(95, 0.5, 0.25, 0.1, 7)        # low frame drum
    TEK = hand(520, 0.12, 0.08, 0.6, 40)      # high slap
    NA = hand(640, 0.35, 0.03, 0.25, 9)       # ringing tabla-like
    perc = [(0, DOUM, 0.45, -0.15), (3, TEK, 0.22, 0.35), (6, NA, 0.18, -0.4), (7, TEK, 0.14, 0.35),
            (10, DOUM, 0.32, -0.15), (11, TEK, 0.18, 0.35), (14, NA, 0.16, -0.4)]

    # --- harmony: Dm9 | Bbmaj7 | Gm9 | A7sus4 (one chord per bar)
    chords = [(36.71, [146.8, 174.6, 220.0, 261.6, 329.6]),
              (29.14, [116.5, 146.8, 174.6, 220.0, 293.7]),
              (24.50, [146.8, 174.6, 196.0, 233.1, 293.7]),
              (27.50, [110.0, 146.8, 164.8, 196.0, 293.7])]
    swing = 0.10 * S16
    nbars = int(DUR / BAR) + 2
    for bar in range(nbars):
        t0 = bar * BAR
        root, ch = chords[bar % 4]
        # kick: half-time (1 and the 'and' of 3), skips on some bars for breath
        for pos, g in ((0, 0.8), (10, 0.45 if bar % 2 else 0.0)):
            ts = t0 + pos * S16
            if g and ts < DUR - 0.8: put(dry, K, ts, g, 0)
        # snap on 3 with reverb
        ts = t0 + 8 * S16
        if ts < DUR - 0.8: put(dry, snap(), ts, 0.10, 0.1); put(wet_in, snap(), ts, 0.12, 0.1)
        # shaker 8ths, swung, gentle accents
        for s in range(0, 16, 2):
            ts = t0 + s * S16 + (swing if s % 4 == 2 else 0)
            if ts < DUR - 0.6: put(dry, shaker(), ts, 0.045 if s % 4 else 0.03, 0.3)
        for s, smp, g, p in perc:
            ts = t0 + s * S16 + (swing if s % 2 else 0)
            if ts < DUR - 0.6: put(dry, smp, ts, g * 0.7, p); put(wet_in, smp, ts, g * 0.15, p)
        # sub bass: long root with a soft fifth pickup
        for pos, f, ln in ((0, root, 9), (12, root * 1.5, 3)):
            ts = t0 + pos * S16
            if ts >= DUR - 0.5: continue
            n = int(ln * S16 * SR); tt = np.arange(n) / SR
            x = np.sin(2 * np.pi * f * tt) + 0.15 * np.sin(2 * np.pi * 2 * f * tt)
            x *= np.minimum(tt / 0.02, 1) * np.exp(-tt * 0.9)
            x[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
            put(dry, np.tanh(x * 1.2), ts, 0.38, 0)

    # --- pad: detuned saws, slow attack, lowpass ~900 Hz, crossfaded per bar
    pad = np.zeros((N, 2))
    for bar in range(nbars):
        a = int((bar * BAR - 0.3) * SR); n = int((BAR + 0.9) * SR)
        if a >= N: break
        tt = np.arange(n) / SR
        _, ch = chords[bar % 4]
        for side, det in ((0, (-0.004, 0.002)), (1, (0.004, -0.002))):
            x = sum(2 * ((f * (1 + d) * tt) % 1) - 1 for f in ch for d in det)
            e = np.minimum(tt / 0.6, 1) * np.minimum((n / SR - tt) / 0.6, 1)
            aa = max(a, 0); x = (x * e)[aa - a:]
            pad[aa:aa + len(x), side] += x[: N - aa]
    b, a_ = signal.butter(2, 900 / (SR / 2)); pad = signal.lfilter(b, a_, pad, axis=0)
    pad /= np.max(np.abs(pad)) + 1e-9
    lfo = 0.85 + 0.15 * np.sin(2 * np.pi * t / 7.0)
    padg = (0.10 + 0.05 * broll) * lfo
    dry += pad * padg[:, None] * 0.6; wet_in += pad * padg[:, None] * 0.7

    # --- plucked string (oud-like), Karplus-Strong, D harmonic minor, sparse phrases
    def pluck(f, d=1.6, bright=0.5):
        L = int(SR / f); n = int(d * SR)
        y = np.zeros(n + L + 1)
        burst = rng.standard_normal(L + 1)
        burst = signal.lfilter([bright, 1 - bright], [1], burst)
        y[:L + 1] = burst
        k = L + 1
        while k < len(y):
            m = min(L, len(y) - k)
            y[k:k + m] = 0.996 * 0.5 * (y[k - L:k - L + m] + y[k - L - 1:k - L - 1 + m])
            k += m
        y = y[L + 1:L + 1 + n]
        return y / (np.max(np.abs(y)) + 1e-9) * np.exp(-np.arange(n) / SR * 1.6)
    scale = [293.7, 311.1, 370.0, 392.0, 440.0, 466.2, 523.3, 587.3]  # D phrygian-dominant colour
    phrases = [[(0, 4), (2, 3), (3, 2), (6, 1), (8, 0)],
               [(0, 4), (3, 5), (4, 4), (6, 3), (10, 2)],
               [(0, 7), (2, 6), (3, 5), (6, 4)],
               [(0, 2), (2, 3), (4, 4), (8, 4)]]
    for bar in range(nbars):
        t0 = bar * BAR
        # phrases every other bar; denser during the aerial insert, sparse under speech
        mid = int(min(max(t0 + BAR / 2, 0), DUR - 0.01) * SR)
        dense = broll[mid] > 0.5
        if not dense and bar % 2: continue
        ph = phrases[(bar // (1 if dense else 2)) % 4]
        for s, deg in ph:
            ts = t0 + s * S16 + (swing if s % 2 else 0)
            if ts >= DUR - 1.2: continue
            g = 0.10 if dense else 0.06
            x = pluck(scale[deg])
            p = -0.35 if deg % 2 else 0.35
            put(dry, x, ts, g, p); put(wet_in, x, ts, g * 0.9, p)

    # --- reverb: stereo convolution with a decaying-noise IR (~2.8 s), pre-delay 25 ms
    nir = int(2.8 * SR); ti = np.arange(nir) / SR
    ir = []
    for _ in range(2):
        r = rng.standard_normal(nir) * np.exp(-ti * 2.4)
        r = signal.lfilter(*signal.butter(1, 5000 / (SR / 2)), r)
        r = np.concatenate([np.zeros(int(0.025 * SR)), r]); ir.append(r / np.sqrt(np.sum(r ** 2)))
    wet = np.stack([signal.fftconvolve(wet_in[:, 0], ir[0])[:N], signal.fftconvolve(wet_in[:, 1], ir[1])[:N]], 1)
    music = dry + 0.55 * wet
    # warm the top end a bit (lounge, not bright)
    music = signal.lfilter(*signal.butter(1, 9000 / (SR / 2)), music, axis=0)
    return np.tanh(music * 0.9) / 0.9
