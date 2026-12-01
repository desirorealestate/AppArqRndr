# Xpu-Ha Beach Oasis reel v13 recreation — video compositor.
# Works in HLG / BT.2020 signal space (rgb48), composites: video -> back headline -> person matte -> front text.
import numpy as np, subprocess, sys, os, cv2, json, time
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from PIL import Image, ImageDraw, ImageFont

S = sys.argv[1]; OUT = sys.argv[2]
ONLY = None if len(sys.argv) < 4 else [int(v) for v in sys.argv[3].split(",")]   # frames for stills preview
W, H, FPS = 1080, 1920, 30
NF = 1087
SRC = S + "/src"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ------------------------------------------------------------------ edit decision list (master frames, end excluded)
# kind: hlg = iPhone HLG BT.2020 kept untouched; sdr = Rec.709 drone footage converted to HLG; hlgb = HLG b-roll
EDL = [
    dict(f0=0,   f1=114,  src="A1.mov", ss=1.033333, kind="hlg", person=True, zoom=(1.10, 1.17)),
    dict(f0=114, f1=280,  src="A2.mov", ss=1.733333, kind="hlg", person=True, zoom=(1.10, 1.17)),
    dict(f0=280, f1=425,  src="A3.mov", ss=1.433333, kind="hlg", person=True, zoom=(1.10, 1.17)),
    dict(f0=425, f1=577,  src="A4.mov", ss=1.500000, kind="hlg", person=True, zoom=(1.04, 1.07)),
    dict(f0=577, f1=639,  src="B3.mp4", ss=345.0, kind="sdr", vf="crop=ih*9/16:ih", expo=0.50, lift=True),
    dict(f0=639, f1=711,  src="B1.mp4", ss=4.10,  kind="sdr", vf="null", expo=0.46),
    dict(f0=711, f1=749,  src="B5.mp4", ss=5.0,   kind="sdr", vf="null", expo=0.46),
    dict(f0=749, f1=806,  src="B2.mp4", ss=0.50,  kind="sdr", vf="crop=ih*9/16:ih:0:0", expo=0.46),
    dict(f0=806, f1=842,  src="B6.mp4", ss=20.5,  kind="sdr", vf="crop=ih*9/16:ih", expo=0.48, lift=True),
    dict(f0=842, f1=877,  src="B2.mp4", ss=26.50, kind="sdr", vf="transpose=1", expo=0.46),
    dict(f0=877, f1=901,  src="B8.mov", ss=3.0,   kind="hlgb"),
    dict(f0=901, f1=1087, src="A5alt.mov", ss=0.800000, kind="hlg", person=True, zoom=(1.06, 1.12)),
]

def t2f(t): return int(round(t * FPS))

# ------------------------------------------------------------------ graphic events
# layer: back (behind person), front (over everything), title (b-roll headline), sub (b-roll subtitle)
# lines: (text, px, font, delay_frames)
FS = 58   # front text size
EV = [
    # A1
    dict(t0=0.40, t1=0.78, layer="front", lines=[("Antes de", FS, REG, 0)]),
    dict(t0=0.80, t1=2.40, layer="back", lines=[("INVERTIR EN UN", 104, BOLD, 0), ("TERRENO", 168, BOLD, 4)]),
    dict(t0=2.42, t1=3.70, layer="front", lines=[("Revisa estas", FS, REG, 0), ("TRES COSAS", 96, BOLD, t2f(3.02 - 2.42))]),
    # A2
    dict(t0=3.96, t1=4.66, layer="front", lines=[("Primero", 60, BOLD, 0)]),
    dict(t0=4.70, t1=5.80, layer="back", lines=[("YA EXISTE", 160, BOLD, 0)]),
    dict(t0=5.42, t1=5.94, layer="front", lines=[("el desarrollo", FS, REG, 0)]),
    dict(t0=5.96, t1=6.42, layer="front", lines=[("y cuenta con", FS, REG, 0)]),
    dict(t0=6.44, t1=7.50, layer="front", lines=[("avance de obras", FS, REG, 0)]),
    dict(t0=7.54, t1=8.03, layer="front", lines=[("¿hoy está", FS, REG, 0)]),
    dict(t0=8.00, t1=9.333, layer="back", lines=[("LISTO PARA", 112, BOLD, 0), ("CONSTRUIR", 160, BOLD, 4)]),
    # A3
    dict(t0=9.67, t1=10.25, layer="front", lines=[("Segundo", 60, BOLD, 0)]),
    dict(t0=10.27, t1=12.28, layer="front", lines=[("la dimensión de los terrenos", FS, REG, 0)]),
    dict(t0=11.37, t1=13.00, layer="back", lines=[("TERRENOS", 160, BOLD, 0), ("GRANDES", 150, BOLD, 5)]),
    dict(t0=12.30, t1=14.10, layer="front", lines=[("¿Qué puedes", 58, BOLD, 0), ("desarrollar en él?", FS, REG, t2f(12.85 - 12.30))]),
    # A4
    dict(t0=14.49, t1=15.03, layer="front", lines=[("Tercero", 60, BOLD, 0)]),
    dict(t0=15.05, t1=15.83, layer="front", lines=[("¿qué podrás disfrutar", FS, REG, 0)]),
    dict(t0=15.85, t1=16.62, layer="front", lines=[("o qué", FS, REG, 0)]),
    dict(t0=16.65, t1=19.233, layer="back", lines=[("BENEFICIOS", 150, BOLD, 0), ("PROPIETARIOS", 140, BOLD, 6)]),
    dict(t0=17.21, t1=17.76, layer="front", lines=[("tendrás", FS, REG, 0)]),
    dict(t0=17.79, t1=18.33, layer="front", lines=[("cuando", FS, REG, 0)]),
    dict(t0=18.35, t1=19.20, layer="front", lines=[("seas propietario?", 58, BOLD, 0)]),
    # VO insert (b-roll)
    dict(t0=19.30, t1=21.25, layer="title", lines=[("XPU-HA", 150, BOLD, 0), ("BEACH OASIS", 112, BOLD, 4)]),
    dict(t0=19.68, t1=21.36, layer="sub", lines=[("En Xpu-Ha Beach Oasis", 50, REG, 0)]),
    dict(t0=21.38, t1=22.56, layer="sub", lines=[("contamos con terrenos", 50, REG, 0)]),
    dict(t0=21.40, t1=23.66, layer="title", lines=[("DESDE", 112, BOLD, 0), ("600 m²", 170, BOLD, t2f(22.70 - 21.40))]),
    dict(t0=22.58, t1=23.68, layer="sub", lines=[("desde 600 metros cuadrados", 50, REG, 0)]),
    dict(t0=23.72, t1=24.95, layer="title", lines=[("ENTREGA", 140, BOLD, 0), ("INMEDIATA", 140, BOLD, 4)]),
    dict(t0=23.72, t1=24.95, layer="sub", lines=[("de entrega inmediata", 50, REG, 0)]),
    dict(t0=25.00, t1=26.84, layer="title", lines=[("COMUNIDAD", 140, BOLD, 0), ("HABITADA", 140, BOLD, 4)]),
    dict(t0=25.00, t1=26.30, layer="sub", lines=[("una comunidad habitada", 50, REG, 0)]),
    dict(t0=26.32, t1=26.86, layer="sub", lines=[("y acceso a un", 50, REG, 0)]),
    dict(t0=26.90, t1=28.05, layer="title", lines=[("CLUB DE", 140, BOLD, 0), ("PLAYA", 160, BOLD, 4)]),
    dict(t0=26.88, t1=28.06, layer="sub", lines=[("club de playa", 50, REG, 0)]),
    dict(t0=28.10, t1=30.00, layer="title", lines=[("CLUB", 150, BOLD, 0), ("DEPORTIVO", 140, BOLD, 4)]),
    dict(t0=28.08, t1=29.22, layer="sub", lines=[("y un club deportivo", 50, REG, 0)]),
    dict(t0=29.24, t1=30.02, layer="sub", lines=[("exclusivos", 50, REG, 0)]),
    # Cierre alternativo (seated on the beach), source 0.80 s -> master 30.033 s (offset 29.233)
    dict(t0=30.36, t1=31.40, layer="front", box=True, lines=[("Completa el formulario", 58, BOLD, 0)]),
    dict(t0=31.42, t1=32.10, layer="front", box=True, lines=[("para que recibas", FS, REG, 0)]),
    dict(t0=32.13, t1=33.66, layer="back", lines=[("PLANOS", 132, BOLD, 0), ("PRECIO", 132, BOLD, t2f(32.57 - 32.13)), ("DISPONIBILIDAD", 132, BOLD, t2f(33.03 - 32.13))]),
    dict(t0=33.69, t1=34.50, layer="front", box=True, lines=[("para que evaluemos", FS, REG, 0)]),
    dict(t0=34.50, t1=35.30, layer="back", lines=[("TU", 120, BOLD, 0), ("INVERSIÓN", 160, BOLD, 4)]),
    dict(t0=35.32, t1=99.0, layer="front", box=True, lines=[("Completa el formulario", 64, BOLD, 0)]),
]
for e in EV: e["f0"], e["f1"] = t2f(e["t0"]), min(t2f(e["t1"]), NF)

# ------------------------------------------------------------------ text rendering
MAXW = int(W * 0.84)
_cache = {}
def line_img(text, px, font):
    key = (text, px, font)
    if key in _cache: return _cache[key]
    f = ImageFont.truetype(font, px)
    bb = f.getbbox(text)
    tw = bb[2] - bb[0]
    if tw > MAXW:
        px = int(px * MAXW / tw); f = ImageFont.truetype(font, px); bb = f.getbbox(text)
    asc, desc = f.getmetrics()
    pad = 24
    im = Image.new("L", (bb[2] - bb[0] + 2 * pad, asc + desc + 2 * pad), 0)
    ImageDraw.Draw(im).text((pad - bb[0], pad), text, font=f, fill=255)   # whole string: accents share baseline
    a = np.asarray(im, np.float32) / 255
    sh = cv2.GaussianBlur(a, (0, 0), max(2.0, px * 0.035))
    r = (a, sh, px, asc + desc)
    _cache[key] = r
    return r

def ease(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3

HLG_WHITE = 0.80   # ~ HLG reference white (75 %) for graphics

def draw_event(canvas, e, f, anchor_y):
    """draw event e at master frame f onto canvas (float32 HxWx3)."""
    lines = e["lines"]
    imgs = [line_img(t, px, fn) for t, px, fn, _ in lines]
    gap = 0.02
    heights = [im[3] * (0.97 if px >= 90 else 1.05) for im, (_, px, _, _) in zip(imgs, lines)]
    total = sum(heights)
    y = anchor_y - total / 2
    for (a, sh, px, lh), (txt, px0, fn, dly), hgt in zip(imgs, lines, heights):
        fi = f - e["f0"] - dly
        if fi < 0: y += hgt; continue
        p = ease(fi / 7.0)
        alpha = p
        out_n = e["f1"] - f
        if e["f1"] < NF and out_n < 4: alpha *= max(out_n, 0) / 4.0
        if alpha <= 0.002: y += hgt; continue
        sc = 0.92 + 0.08 * p
        if e["layer"] == "back":
            sc *= 1.0 + 0.015 * min((f - e["f0"]) / max(e["f1"] - e["f0"], 1), 1)  # slow push = depth
        dy = (1 - p) * (26 if e["layer"] in ("title", "back") else 16)
        hh, ww = a.shape
        nw, nh = max(int(ww * sc), 1), max(int(hh * sc), 1)
        aa = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_AREA)
        ss = cv2.resize(sh, (nw, nh), interpolation=cv2.INTER_AREA)
        cx = W / 2; cy = y + hgt / 2 + dy
        x0 = int(round(cx - nw / 2)); y0 = int(round(cy - nh / 2))
        # shadow (short, soft) then fill
        if e.get("box"):
            ys_, xs_ = np.where(aa > 0.1)
            if len(ys_):
                pdx, pdy = int(0.45 * px), int(0.22 * px)
                bw, bh = xs_.max() - xs_.min() + 2 * pdx, ys_.max() - ys_.min() + 2 * pdy
                bm = np.zeros((bh, bw), np.float32)
                cv2.rectangle(bm, (bh // 2, 0), (bw - bh // 2, bh - 1), 1.0, -1)
                cv2.circle(bm, (bh // 2, bh // 2), bh // 2, 1.0, -1); cv2.circle(bm, (bw - bh // 2, bh // 2), bh // 2, 1.0, -1)
                bm = cv2.GaussianBlur(bm, (0, 0), 1.2)
                blend(canvas, bm * 0.50 * alpha, x0 + xs_.min() - pdx, y0 + ys_.min() - pdy, None)
        so = max(2, int(px * 0.025))
        blend(canvas, ss * 0.58 * alpha, x0 + so // 2, y0 + so, None)
        blend(canvas, aa * alpha, x0, y0, HLG_WHITE)
        y += hgt

def blend(canvas, m, x0, y0, white):
    h, w = m.shape
    X0, Y0 = max(x0, 0), max(y0, 0); X1, Y1 = min(x0 + w, W), min(y0 + h, H)
    if X1 <= X0 or Y1 <= Y0: return
    mm = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None]
    reg = canvas[Y0:Y1, X0:X1]
    if white is None: reg *= (1 - mm)
    else: reg[:] = reg * (1 - mm) + white * mm

# ------------------------------------------------------------------ colour helpers
A_, B_, C_ = 0.17883277, 0.28466892, 0.55991073
def hlg_oetf(E):
    E = np.maximum(E, 0)
    return np.where(E <= 1 / 12, np.sqrt(3 * E), A_ * np.log(np.maximum(12 * E - B_, 1e-6)) + C_)
M709_2020 = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]], np.float32)

def sdr_to_hlg(x):
    """x: Rec.709 gamma RGB [0,1]. BT.2408 display-light mapping, SDR white -> 203 cd/m2 (HLG 75 %)."""
    lin = np.power(np.clip(x, 0, 1), 2.4)
    lin = lin @ M709_2020.T
    lin_d = lin * 0.203
    Y = np.maximum(lin_d @ np.array([0.2627, 0.6780, 0.0593], np.float32), 1e-6)[..., None]
    scene = lin_d * np.power(Y, 1 / 1.2 - 1)
    return hlg_oetf(scene).astype(np.float32)

def grade_params(x, expo):
    luma = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    med = float(np.median(luma))
    g = np.clip(np.log(expo) / np.log(max(med, 1e-3)), 0.72, 1.08)
    means = x.reshape(-1, 3).mean(0)
    wb = np.clip((means.mean() / means) ** 0.35, 0.94, 1.06)
    return dict(g=float(g), wb=wb.astype(np.float32))

def grade(x, p, sat=1.13):
    x = np.clip(x * p["wb"], 0, 1)
    x = np.power(x, p["g"])
    x = x + 0.22 * x * (1 - x) * (x - 0.5)           # gentle S, ends pinned (protects sky / foam)
    l = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    return np.clip(l + (x - l) * sat, 0, 1)

# ------------------------------------------------------------------ segmentation (person matte)
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=S + "/models/multiclass.tflite"), output_confidence_masks=True, output_category_mask=True))

def run_seg(img8):
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(img8)))
    return 1 - np.squeeze(r.confidence_masks[0].numpy_view())

def matte(img8):
    pad = np.zeros((H, H, 3), np.uint8); o = (H - W) // 2; pad[:, o:o + W] = img8
    m = run_seg(pad)[:, o:o + W].astype(np.float32)
    ys, xs = np.where(m > 0.5)
    if len(ys) < 50: return m, None
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); h = y1 - y0
    # second, finer pass on the upper body (head, hair, hands, shoulders)
    sz = int(min(max(0.62 * h, 460), W)); cx = (x0 + x1) // 2
    top = int(np.clip(y0 - 0.05 * h, 0, H - sz)); l = int(np.clip(cx - sz // 2, 0, W - sz))
    fine = run_seg(img8[top:top + sz, l:l + sz]).astype(np.float32)
    fine = cv2.resize(fine, (sz, sz), interpolation=cv2.INTER_LINEAR) if fine.shape[0] != sz else fine
    # feather the seam between passes
    wgt = np.ones((sz, sz), np.float32); b = max(sz // 10, 8)
    ramp = np.linspace(0, 1, b, dtype=np.float32)
    wgt[-b:, :] *= ramp[::-1, None]; wgt[:, :b] *= ramp[None, :] if l > 0 else 1; wgt[:, -b:] *= ramp[None, ::-1] if l + sz < W else 1
    reg = m[top:top + sz, l:l + sz]; m[top:top + sz, l:l + sz] = fine * wgt + reg * (1 - wgt)
    g = cv2.cvtColor(img8, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    m = cv2.ximgproc.guidedFilter(g, m, 5, 6e-4)
    m = np.clip((m - 0.3) / 0.4, 0, 1); m = m * m * (3 - 2 * m)    # tighten without hard edge
    return m, y0

# ------------------------------------------------------------------ decoding
UP = 1.2
def reader(e):
    n = e["f1"] - e["f0"]
    src = f"{SRC}/{e['src']}"
    ow, oh = (int(W * UP), int(H * UP)) if e.get("person") else (W, H)
    if e["kind"] in ("hlg", "hlgb"):
        vf = f"scale={ow}:{oh}:flags=lanczos:in_color_matrix=bt2020:in_range=tv,fps=30,format=rgb48le"
    else:
        vf = f"{e['vf']},scale=1080:1920:flags=lanczos:in_color_matrix=bt709:in_range=tv,fps=30,format=rgb48le"
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{e['ss']:.6f}", "-i", src, "-an", "-vf", vf, "-frames:v", str(n),
           "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * 6 * 2)
    for k in range(n):
        buf = p.stdout.read(ow * oh * 6)
        if len(buf) < ow * oh * 6:
            raise RuntimeError(f"short read {e['src']} frame {k}/{n}")
        yield np.frombuffer(buf, np.uint16).reshape(oh, ow, 3).astype(np.float32) / 65535.0
    p.stdout.close(); p.wait()

# ------------------------------------------------------------------ head & shoulder tracking
def gsmooth(v, sig):
    r = int(3 * sig); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    vp = np.pad(v, r, mode="edge"); return np.convolve(vp, k, "valid")

def track(e):
    """Per-frame reference point = blend of head centroid (hair+face) and shoulder line (top of torso)."""
    n = e["f1"] - e["f0"]; w2, h2 = 540, 960
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{e['ss']:.6f}", "-i", f"{SRC}/{e['src']}", "-an", "-vf",
           f"scale={w2}:{h2},fps=30,format=rgb24", "-frames:v", str(n), "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    pts = []
    for k in range(n):
        im = np.frombuffer(raw[k * w2 * h2 * 3:(k + 1) * w2 * h2 * 3], np.uint8).reshape(h2, w2, 3)
        pad = np.zeros((h2, h2, 3), np.uint8); o = (h2 - w2) // 2; pad[:, o:o + w2] = im
        r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=pad))
        cat = np.squeeze(r.category_mask.numpy_view())[:, o:o + w2]
        hy, hx = np.where((cat == 1) | (cat == 3))
        py, px = np.where(cat > 0)
        if len(py) < 30: pts.append(pts[-1] if pts else (W / 2, 0.4 * H)); continue
        if len(hy) < 15: hx, hy = px[py < py.min() + 0.12 * (py.max() - py.min())], py[py < py.min() + 0.12 * (py.max() - py.min())]
        head = np.array([hx.mean(), hy.mean()])
        top = hy.max(); band = (py > top) & (py < top + 0.12 * (py.max() - py.min()))
        sh = np.array([px[band].mean(), py[band].mean()]) if band.sum() > 20 else head + [0, 40]
        ref = 0.6 * head + 0.4 * sh
        pts.append((ref[0] * W / w2, ref[1] * H / h2))
    pts = np.array(pts, np.float64)
    return gsmooth(pts[:, 0], 4.0), gsmooth(pts[:, 1], 4.0)

def follow_params(e, tx, ty):
    """scale ramp (slow push) + recentring toward head/shoulders, clamped so the frame stays covered."""
    n = len(tx); z0, z1 = e["zoom"]
    kx, ky = (0.55, 0.45) if z1 > 1.1 else (0.3, 0.2)
    out = []
    for k in range(n):
        u = k / max(n - 1, 1); s = z0 + (z1 - z0) * (u * u * (3 - 2 * u))
        dx = (1 - kx) * (s * (tx[k] - W / 2) + W / 2) + kx * (W / 2)
        dy = (1 - ky) * (s * (ty[k] - H / 2) + H / 2) + ky * (0.40 * H)
        out.append([s, dx - s * tx[k], dy - s * ty[k]])
    out = np.array(out)
    out[:, 1] = gsmooth(out[:, 1], 3.0); out[:, 2] = gsmooth(out[:, 2], 3.0)
    out[:, 1] = np.clip(out[:, 1], W - W * out[:, 0], 0); out[:, 2] = np.clip(out[:, 2], H - H * out[:, 0], 0)
    return out

def apply_follow(img, prm):
    s, t1, t2 = prm; a = s / UP
    M = np.float32([[a, 0, t1], [0, a, t2]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

# ------------------------------------------------------------------ whip pan (A1 -> A2 drag)
WHIP = {111: (-70, 18), 112: (-200, 50), 113: (-420, 110), 114: (420, 110), 115: (190, 50), 116: (60, 16)}
def whip(img, dx, blur):
    M = np.float32([[1, 0, dx], [0, 1, 0]])
    img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    k = np.zeros((1, blur), np.float32); k[0, :] = 1 / blur
    return cv2.filter2D(img, -1, k, borderType=cv2.BORDER_REFLECT)

# ------------------------------------------------------------------ main loop
enc = None
if ONLY is None:
    enc_cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", "30",
               "-i", "-", "-vf", "scale=out_color_matrix=bt2020:out_range=tv:flags=lanczos,format=yuv420p10le",
               "-c:v", "libx265", "-preset", "slow", "-profile:v", "main10", "-pix_fmt", "yuv420p10le",
               "-x265-params", "bitrate=12000:vbv-maxrate=16000:vbv-bufsize=24000:keyint=30:min-keyint=1:"
               "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:hdr10=0:repeat-headers=1:log-level=error",
               "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv",
               "-tag:v", "hvc1", OUT]
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)

anchors = {}       # back-event id -> fixed headline y
log = []
t_start = time.time()
for e in EDL:
    if ONLY is not None and not any(e["f0"] <= f < e["f1"] for f in ONLY):
        continue
    gp = None
    fol = None
    if e.get("person"):
        tx, ty = track(e); fol = follow_params(e, tx, ty)
        log.append((e["src"], "track", round(float(np.ptp(tx)), 1), round(float(np.ptp(ty)), 1)))
    for k, img in enumerate(reader(e)):
        f = e["f0"] + k
        if ONLY is not None and f not in ONLY:
            continue
        if fol is not None:
            img = np.clip(apply_follow(img, fol[k]), 0, 1)
        if e["kind"] == "sdr":
            if gp is None: gp = grade_params(img, e["expo"])
            img = sdr_to_hlg(grade(img, gp, sat=1.14 if e.get("lift") else 1.13))
        elif e["kind"] == "hlgb":
            l = (img @ np.array([0.2627, 0.678, 0.0593], np.float32))[..., None]
            img = np.clip(l + (img - l) * 1.12, 0, 1)
        active = [ev for ev in EV if ev["f0"] <= f < ev["f1"]]
        backs = [ev for ev in active if ev["layer"] == "back"]
        comp = img.copy()
        if backs and e.get("person"):
            img8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
            m, ytop = matte(img8)
            for ev in backs:
                key = id(ev)
                if key not in anchors:
                    yt = ytop if ytop is not None else 800
                    hs = [line_img(t, px, fn)[3] * (0.97 if px >= 90 else 1.05) for t, px, fn, _ in ev["lines"]]
                    total = sum(hs)
                    # block bottom sits ~45 % into the last line's height below the head top:
                    # head/hair occlude the lower part of the letters, the key word stays legible
                    c = yt + 0.45 * hs[-1] - total / 2
                    anchors[key] = float(np.clip(c, 0.13 * H + total / 2, 0.55 * H))
                    log.append((ev["lines"][0][0], f, int(yt), int(anchors[key])))
                draw_event(comp, ev, f, anchors[key])
            comp = comp * (1 - m[..., None]) + img * m[..., None]
        for ev in active:
            if ev["layer"] == "front": draw_event(comp, ev, f, 0.705 * H)
            elif ev["layer"] == "title": draw_event(comp, ev, f, 0.405 * H)
            elif ev["layer"] == "sub": draw_event(comp, ev, f, 0.715 * H)
        if f in WHIP: comp = whip(comp, *WHIP[f])
        out16 = (np.clip(comp, 0, 1) * 65535 + 0.5).astype(np.uint16)
        if enc: enc.stdin.write(out16.tobytes())
        else:
            # preview still: HLG signal shown as-is (flat), good enough to judge layout
            cv2.imwrite(f"{S}/work/still_{f:04d}.png", cv2.cvtColor((out16 >> 8).astype(np.uint8), cv2.COLOR_RGB2BGR))
        if f % 60 == 0: print(f"frame {f} {time.time() - t_start:.0f}s", flush=True)
if enc:
    enc.stdin.close(); enc.wait()
print("anchors", log)
