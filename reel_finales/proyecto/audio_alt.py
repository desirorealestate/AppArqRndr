# Audio build for Xpu-Ha reel v13 recreation.
# Produces stems (voice, music, sea, fx) and the master mix, all 48 kHz stereo, aligned to frame 0.
import numpy as np, soundfile as sf, subprocess, sys, os
from scipy import signal

W = sys.argv[1]             # work dir (alt: stems go to W/alt)
SR = 48000
DUR = 1087 / 30.0           # 39.6667 s
N = int(round(DUR * SR))
rng = np.random.default_rng(122)

OFFS = [0, 114, 280, 425, 577, 901, 1087]  # master frames

def sh(cmd):
    subprocess.run(cmd, shell=True, check=True)

# ---------------------------------------------------------------- voice
# per-clip cleanup, then loudness match, then place on the timeline
FILT = {
    0: "highpass=f=85,afftdn=nr=10:nf=-42,equalizer=f=3500:t=q:w=1:g=1.5",
    1: "highpass=f=85,afftdn=nr=10:nf=-42,equalizer=f=3500:t=q:w=1:g=1.5",
    2: "highpass=f=85,afftdn=nr=10:nf=-42,equalizer=f=3500:t=q:w=1:g=1.5",
    # A4 (seated, roomier): extra mud cut + gentle downward expansion to shorten the room tail
    3: "highpass=f=95,afftdn=nr=12:nf=-44,equalizer=f=320:t=q:w=1.2:g=-3.5,equalizer=f=4000:t=q:w=1:g=2,"
       "agate=threshold=0.02:ratio=1.8:range=0.35:attack=5:release=120",
    4: "highpass=f=80,afftdn=nr=8:nf=-45,equalizer=f=3500:t=q:w=1:g=1",
    5: "highpass=f=85,afftdn=nr=12:nf=-40,equalizer=f=3500:t=q:w=1:g=1.5",
}
voice = np.zeros(N)
for i in range(6):
    src = f"{W}/raw_{i}.wav" if i < 5 else f"{W}/raw_alt5.wav"; out = f"{W}/vclean_{i}.wav"
    sh(f'ffmpeg -v error -y -i {src} -af "{FILT[i]},loudnorm=I=-20:TP=-3:LRA=7:linear=true" -ar 48000 -c:a pcm_f32le {out}')
    x, _ = sf.read(out)
    a = int(round(OFFS[i] / 30 * SR)); b = int(round(OFFS[i + 1] / 30 * SR))
    x = x[: b - a]
    if len(x) < b - a: x = np.pad(x, (0, b - a - len(x)))
    f = int(0.006 * SR)  # 6 ms declick at each cut
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    voice[a:b] = x
sf.write(f"{W}/voice_pre.wav", voice, SR, subtype="FLOAT")
sh(f'ffmpeg -v error -y -i {W}/voice_pre.wav -af "acompressor=threshold=-24dB:ratio=2.5:attack=8:release=160:makeup=2,'
   f'alimiter=limit=0.7:attack=3:release=60:level=false" -c:a pcm_f32le {W}/voice_mono.wav')
voice, _ = sf.read(f"{W}/voice_mono.wav")
voice = voice[:N]

# voice activity envelope for ducking
def envelope(x, att=0.03, rel=0.30):
    r = np.abs(x)
    b, a = signal.butter(2, 30 / (SR / 2))
    r = np.maximum(signal.filtfilt(b, a, r), 0)
    e = np.zeros_like(r); g = 0.0
    ca = np.exp(-1 / (att * SR)); cr = np.exp(-1 / (rel * SR))
    for k in range(0, len(r), 48):  # 1 ms hop
        v = r[k]
        g = ca * g + (1 - ca) * v if v > g else cr * g + (1 - cr) * v
        e[k:k + 48] = g
    return e
venv = envelope(voice)
vact = np.clip((20 * np.log10(venv + 1e-9) + 50) / 12, 0, 1)   # 0 = silence, 1 = speech
t = np.arange(N) / SR
broll = ((t >= 577 / 30) & (t < 901 / 30)).astype(float)
broll = signal.filtfilt(*signal.butter(1, 2 / (SR / 2)), broll)  # ~0.3 s ramps

# ---------------------------------------------------------------- music (original synthesis)
BPM = 122.0; BEAT = 60 / BPM; S16 = BEAT / 4
L = np.zeros(N); R = np.zeros(N)

def add(buf, x, start, gain=1.0):
    a = int(start * SR)
    if a >= N: return
    n = min(len(x), N - a); buf[a:a + n] += gain * x[:n]

def addst(x, start, gain=1.0, pan=0.0):
    add(L, x, start, gain * np.cos((pan + 1) * np.pi / 4) * 1.414)
    add(R, x, start, gain * np.sin((pan + 1) * np.pi / 4) * 1.414)

def kick():
    d = 0.42; tt = np.arange(int(d * SR)) / SR
    f = 46 + 90 * np.exp(-tt * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-tt * 7.5)
    x += 0.25 * np.exp(-tt * 300) * rng.standard_normal(len(tt)) * 0.3
    return np.tanh(1.6 * x) * 0.9

def membrane(f0, d=0.22, bend=0.35, noise=0.15):
    tt = np.arange(int(d * SR)) / SR
    f = f0 * (1 + bend * np.exp(-tt * 40))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 18)
    x += 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.52) / SR) * np.exp(-tt * 30)
    n = rng.standard_normal(len(tt)) * np.exp(-tt * 120) * noise
    return (x + n) * 0.6

def shaker(d=0.07, bright=7000):
    n = rng.standard_normal(int(d * SR))
    b, a = signal.butter(2, bright / (SR / 2), "high")
    tt = np.arange(len(n)) / SR
    env = np.minimum(tt / 0.01, 1) * np.exp(-tt * 45)
    return signal.lfilter(b, a, n) * env

def ohat():
    n = rng.standard_normal(int(0.22 * SR))
    b, a = signal.butter(2, 8500 / (SR / 2), "high")
    tt = np.arange(len(n)) / SR
    return signal.lfilter(b, a, n) * np.exp(-tt * 14)

def clap():
    n = rng.standard_normal(int(0.25 * SR))
    b, a = signal.butter(2, [900 / (SR / 2), 2600 / (SR / 2)], "band")
    tt = np.arange(len(n)) / SR
    env = sum(np.exp(-np.maximum(tt - o, 0) * 60) * (tt >= o) for o in (0, 0.011, 0.022)) * np.exp(-tt * 9)
    return signal.lfilter(b, a, n) * env

def bassnote(f, d):
    tt = np.arange(int(d * SR)) / SR
    saw = 2 * ((f * tt) % 1) - 1
    x = 0.6 * np.sin(2 * np.pi * f * tt) + 0.4 * saw
    cutoff = 180 + 900 * np.exp(-tt * 18)
    # time-varying LP approximated by two fixed filters crossfaded
    b1, a1 = signal.butter(2, 220 / (SR / 2)); b2, a2 = signal.butter(2, 1000 / (SR / 2))
    x = signal.lfilter(b1, a1, x) * (1 - np.exp(-tt * 18)) + signal.lfilter(b2, a2, x) * np.exp(-tt * 18)
    env = np.minimum(tt / 0.004, 1) * np.exp(-tt * 5.0)
    env[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return np.tanh(1.3 * x * env)

def pluck(f, d=0.6):
    tt = np.arange(int(d * SR)) / SR
    x = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 9)
    return x * np.minimum(tt / 0.002, 1) * np.exp(-tt * 6)

K, CON_H, CON_L, BONGO = kick(), membrane(330), membrane(205, 0.3), membrane(470, 0.15, 0.25)
nbeats = int(DUR / BEAT) + 2
# bass: A minor riff, syncopated 16ths over 2 bars (A1 55, C2 65.4, D2 73.4, G1 49, E1 41.2)
riff = [(2, 55.0, 1.5), (5, 55.0, 1), (7, 65.41, 1), (10, 55.0, 1.5), (14, 73.42, 1),
        (18, 49.0, 1.5), (21, 49.0, 1), (23, 55.0, 1), (26, 41.2, 1.5), (30, 49.0, 1)]
conga = [(3, CON_H, 0.5, -0.4), (6, CON_L, 0.55, -0.3), (10, CON_H, 0.4, -0.4), (11, BONGO, 0.35, 0.45),
         (14, CON_L, 0.5, -0.3), (15, BONGO, 0.3, 0.5)]
chords = [[220, 261.6, 329.6, 392, 493.9], [196, 246.9, 293.7, 349.2, 440]]
for bar in range(nbeats // 4 + 1):
    t0 = bar * 4 * BEAT
    for b4 in range(4):
        tb = t0 + b4 * BEAT
        if tb > DUR - 0.6: continue
        addst(K, tb, 0.95)
        addst(ohat(), tb + 2 * S16, 0.10, 0.25)
        if b4 in (1, 3): addst(clap(), tb, 0.18, 0.05)
    for s in range(16):
        ts = t0 + s * S16
        if ts > DUR - 0.5: continue
        acc = 1.0 if s % 4 == 2 else (0.6 if s % 2 else 0.35)
        addst(shaker(), ts + (0.012 if s % 2 else 0), 0.07 * acc, 0.35 if s % 2 else -0.2)
    for s, smp, g, p in conga:
        ts = t0 + s * S16
        if ts < DUR - 0.5: addst(smp, ts, g * 0.55, p)
    for s, f, ln in riff:
        tb_ = t0 + ((s + (bar % 2) * 16) % 32 - (bar % 2) * 16) * S16
        if (s >= 16) != (bar % 2 == 1): continue
        ts = t0 + (s % 16) * S16
        if ts < DUR - 0.5: addst(bassnote(f, ln * S16 * 1.6), ts, 0.55, 0)
    # texture: soft pluck motif every 2 bars, stronger in the aerial insert
    if bar % 2 == 0:
        ch = chords[(bar // 2) % 2]
        for j, s in enumerate((0, 3, 6, 10, 13)):
            ts = t0 + s * S16
            if ts < DUR - 0.8:
                addst(pluck(ch[(j * 2) % 5] * 2), ts, 0.035, (-0.5 + 0.25 * j))

# pad: Am9 / G6, lowpassed detuned saws, mostly in the insert
pad = np.zeros(N)
for bar in range(nbeats // 4 + 1):
    ch = chords[(bar // 2) % 2]; a = int(bar * 4 * BEAT * SR); n = int(4 * BEAT * SR)
    if a >= N: break
    tt = np.arange(n) / SR
    seg = sum(np.sin(2 * np.pi * f * (1 + d) * tt) for f in ch for d in (-0.003, 0.003))
    pad[a:a + n] += seg[: min(n, N - a)]
pad = signal.lfilter(*signal.butter(2, 1400 / (SR / 2)), pad)
pad /= np.max(np.abs(pad)) + 1e-9
padgain = 0.025 + 0.06 * broll
L += pad * padgain; R += np.roll(pad, 240) * padgain

music = np.stack([L, R], 1)
# glue: gentle bus saturation; then ducking (-4 dB under voice, +1.5 dB open in insert), fade tail
# v3: replaced the afro-house bed by a calmer downtempo lounge bed (see lounge.py)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lounge
music = lounge.build(N, SR, DUR, broll)
duck_db = -3.5 * vact + 1.5 * broll
duck_db = signal.filtfilt(*signal.butter(1, 6 / (SR / 2)), duck_db)
fade = np.clip((DUR - t) / 1.1, 0, 1) ** 1.5
music *= (10 ** (duck_db / 20) * fade)[:, None]

# ---------------------------------------------------------------- sea (synthesised, non-looping)
def colored(n, alpha):
    X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); f[0] = 1
    return np.fft.irfft(X / f ** alpha, n)
seaL = colored(N, 0.9); seaR = 0.6 * seaL + 0.8 * colored(N, 0.9)
seaL = signal.lfilter(*signal.butter(2, [60 / (SR / 2), 2200 / (SR / 2)], "band"), seaL)
seaR = signal.lfilter(*signal.butter(2, [60 / (SR / 2), 2200 / (SR / 2)], "band"), seaR)
fizzL = signal.lfilter(*signal.butter(2, 3500 / (SR / 2), "high"), rng.standard_normal(N))
fizzR = signal.lfilter(*signal.butter(2, 3500 / (SR / 2), "high"), rng.standard_normal(N))
swell = np.zeros(N); tt = t
for per, ph, w in ((7.3, 0.4, 1.0), (10.9, 2.1, 0.7), (5.1, 4.0, 0.45), (13.7, 1.0, 0.5)):
    swell += w * (0.5 + 0.5 * np.sin(2 * np.pi * tt / per + ph)) ** 3
swell = 0.35 + swell / swell.max()
swell2 = np.roll(swell, int(0.9 * SR))
open_ = 1 + 0.35 * (1 - vact) + 0.3 * broll
open_ = signal.filtfilt(*signal.butter(1, 1 / (SR / 2)), open_)
sea = np.stack([seaL / np.std(seaL) * swell + 0.25 * fizzL / np.std(fizzL) * swell ** 2,
                seaR / np.std(seaR) * swell2 + 0.25 * fizzR / np.std(fizzR) * swell2 ** 2], 1)
sea *= open_[:, None]
sea *= np.clip(t / 0.15, 0, 1)[:, None] * np.clip((DUR - t) / 0.9, 0, 1)[:, None]

# ---------------------------------------------------------------- whooshes / lifts
def whoosh(peak_t, pre=0.45, post=0.25, f0=250, f1=3200, pan0=-0.7, pan1=0.7, gain=1.0):
    n = int((pre + post) * SR); x = rng.standard_normal(n)
    f, tt_, Z = signal.stft(x, SR, nperseg=1024)
    tc = tt_ / (pre + post)
    fc = f0 * (f1 / f0) ** np.clip(tc / (pre / (pre + post)), 0, 1)
    mask = np.exp(-0.5 * (np.log(f[:, None] + 1) - np.log(fc[None, :])) ** 2 / 0.35)
    _, y = signal.istft(Z * mask, SR, nperseg=1024); y = y[:n]
    tt2 = np.arange(n) / SR
    env = np.where(tt2 < pre, (tt2 / pre) ** 2.2, np.exp(-(tt2 - pre) / (post / 4)))
    y = y * env / (np.max(np.abs(y * env)) + 1e-9) * gain
    p = np.linspace(pan0, pan1, n)
    out = np.zeros((N, 2)); a = int((peak_t - pre) * SR)
    seg = np.stack([y * np.cos((p + 1) * np.pi / 4), y * np.sin((p + 1) * np.pi / 4)], 1)
    a0 = max(a, 0); out[a0:a0 + n - (a0 - a)] = seg[a0 - a:][: N - a0]
    return out
fx = (whoosh(114 / 30, 0.35, 0.22, 400, 4200, 0.7, -0.7, 0.8)        # whip pan A1 -> A2 (leftward move)
      + whoosh(577 / 30, 0.55, 0.35, 180, 2600, -0.4, 0.4, 0.9)      # lift into aerial insert
      + whoosh(901 / 30, 0.45, 0.30, 220, 3000, 0.4, -0.4, 0.8))     # back to Giovanni
# cuts between Giovanni clips
for tc, d in ((280 / 30, 1), (425 / 30, -1)):
    fx += whoosh(tc, 0.30, 0.20, 350, 3800, 0.6 * d, -0.6 * d, 0.6)
# aerial cuts: short, alternating direction, lighter
for i, fc in enumerate((639, 711, 749, 806, 842, 877)):
    d = 1 if i % 2 else -1
    fx += whoosh(fc / 30, 0.22, 0.16, 500, 5000, 0.5 * d, -0.5 * d, 0.42)
# airy swish under big headline entrances (peak slightly before the word)
for tt in (0.80, 4.70, 8.00, 11.37, 16.65, 32.17):
    fx += whoosh(tt + 0.05, 0.25, 0.25, 900, 6000, -0.2, 0.2, 0.25)

# ---------------------------------------------------------------- loudness staging
import pyloudnorm as pyln
meter = pyln.Meter(SR)
def norm(x, target):
    l = meter.integrated_loudness(x); return x * 10 ** ((target - l) / 20)
voice_st = np.stack([voice, voice], 1)
voice_st = norm(voice_st, -14.2)
music = norm(music, -27.0)
sea = norm(sea, -30.5)
fx = norm(fx, -26.0)
for name, x in (("01_voz_procesada", voice_st), ("02_musica_lounge_96bpm", music),
                ("03_ambiente_mar", sea), ("04_whooshes", fx)):
    sf.write(f"{W}/alt_{name}.wav", x.astype(np.float32), SR, subtype="FLOAT")
mix = voice_st + music + sea + fx
sf.write(f"{W}/alt_mix_pre.wav", mix.astype(np.float32), SR, subtype="FLOAT")
print("stems:", {n: round(meter.integrated_loudness(x), 2) for n, x in
                 (("voice", voice_st), ("music", music), ("sea", sea), ("fx", fx), ("mix", mix))})
