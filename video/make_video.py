"""Renders an Instagram Reel (1080x1920, 30 fps) that explains Folder Generator.

Usage: python make_video.py OUTPUT.mp4 COVER.png
Needs: Pillow, imageio-ffmpeg. Uses the real generator from ../app for the folder names.
"""
import importlib.machinery
import importlib.util
import math
import os
import subprocess
import sys
import tempfile
import textwrap

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
HIER = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HIER, "..", "app", "ordnergenerator.pyw")
FONTS = r"C:\Windows\Fonts"

# ---------- Colours ----------
BG_TOP, BG_BOT = (17, 24, 39), (30, 27, 46)
GOLD, GOLD_DARK = (250, 195, 60), (230, 160, 30)
WHITE, MUTED = (245, 245, 250), (160, 168, 185)
GREEN = (110, 220, 140)
WIN_BG, WIN_TXT, WIN_BORDER = (240, 240, 240), (20, 20, 20), (122, 122, 122)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


F_HOOK = font("segoeuib.ttf", 92)
F_TITLE = font("segoeuib.ttf", 110)
F_BIG = font("seguisb.ttf", 64)
F_MID = font("seguisb.ttf", 50)
F_TXT = font("segoeui.ttf", 46)
F_SMALL = font("segoeui.ttf", 38)
F_SYM = font("seguisym.ttf", 56)
F_MONO = font("consola.ttf", 34)


# ---------- Helpers ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


def fade(t, start, dur=0.4):
    return ease((t - start) / dur)


def hintergrund():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * k) for i in range(3)))
    # soft golden glow
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([W * 0.15, H * 0.05, W * 1.25, H * 0.45], fill=GOLD + (38,))
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    return img


BG = hintergrund()


def text_c(d, y, txt, fnt, fill, alpha=1.0, x=None):
    """Draw text horizontally centred (or at x) with alpha 0..1."""
    if alpha <= 0:
        return
    bbox = d.textbbox((0, 0), txt, font=fnt)
    w = bbox[2] - bbox[0]
    px = (W - w) / 2 - bbox[0] if x is None else x
    d.text((px, y), txt, font=fnt, fill=fill + (int(255 * alpha),))


def ordner_icon(d, x, y, s, alpha=1.0):
    """Folder icon, s = width."""
    a = int(255 * alpha)
    h = s * 0.78
    d.rounded_rectangle([x, y, x + s * 0.45, y + h * 0.3], radius=s * 0.06, fill=GOLD_DARK + (a,))
    d.rounded_rectangle([x, y + h * 0.15, x + s, y + h], radius=s * 0.07, fill=GOLD_DARK + (a,))
    d.rounded_rectangle([x, y + h * 0.32, x + s, y + h], radius=s * 0.07, fill=GOLD + (a,))


def datei_icon(d, x, y, s, alpha=1.0):
    a = int(255 * alpha)
    d.rounded_rectangle([x + s * 0.15, y, x + s * 0.85, y + s * 0.9], radius=s * 0.08, fill=(200, 208, 225, a))
    for i in range(3):
        yy = y + s * (0.25 + i * 0.18)
        d.line([(x + s * 0.28, yy), (x + s * 0.72, yy)], fill=(120, 130, 150, a), width=max(2, int(s * 0.05)))


def cursor(d, x, y, pressed=False):
    pts = [(0, 0), (0, 44), (11, 34), (19, 52), (27, 48), (19, 31), (34, 31)]
    sc = 0.9 if pressed else 1.0
    pts = [(x + px * sc, y + py * sc) for px, py in pts]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))


# ---------- Real generator output ----------
def lade_generator():
    loader = importlib.machinery.SourceFileLoader("og", APP)
    spec = importlib.util.spec_from_loader("og", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def erzeuge_baum():
    og = lade_generator()
    ziel = tempfile.mkdtemp(prefix="og_video_")
    z = og.Generator("Project", seed=11, sprache="en").baue(ziel, 6, 3, log=lambda s: None)
    zeilen, beispiel = [], None

    def gehe(pfad, tiefe):
        nonlocal beispiel
        eintraege = sorted(os.listdir(pfad), key=lambda n: (not os.path.isdir(os.path.join(pfad, n)), n.lower()))
        for n in eintraege:
            p = os.path.join(pfad, n)
            ist_ordner = os.path.isdir(p)
            zeilen.append((tiefe, ist_ordner, n))
            if not ist_ordner and beispiel is None and n.endswith((".log", ".md", ".txt")):
                with open(p, encoding="utf-8") as f:
                    beispiel = (n, f.read().strip().splitlines())
            if ist_ordner:
                gehe(p, tiefe + 1)

    gehe(ziel, 0)
    return zeilen, beispiel, z


ZEILEN, BEISPIEL, ZAHLEN = erzeuge_baum()

# ---------- Scenes ----------
# (name, duration in seconds)
SZENEN = [("hook", 3.2), ("intro", 3.6), ("app", 8.0), ("tree", 6.4), ("features", 4.6), ("cta", 4.2)]
UEBERGANG = 0.35


def s_hook(t, d):
    a = fade(t, 0.1, 0.5)
    y = 640 - 40 * (1 - a)
    text_c(d, y, "Need a folder", F_HOOK, WHITE, a)
    text_c(d, y + 115, "full of clutter?", F_HOOK, WHITE, a)
    b = fade(t, 1.1, 0.5)
    text_c(d, y + 300, "Fake folders. Fake files.", F_MID, MUTED, b)
    c = fade(t, 1.7, 0.5)
    text_c(d, y + 380, "Real fast.", F_MID, GOLD, c)
    # little folders popping up
    for i in range(7):
        k = fade(t, 0.5 + i * 0.22, 0.35)
        if k <= 0:
            continue
        s = 70 + 25 * math.sin(i * 1.7)
        x = 110 + i * 130
        yy = 1350 + 90 * math.sin(i * 2.3) + 40 * (1 - k)
        ordner_icon(d, x, yy, s * k, k)


def s_intro(t, d):
    k = ease(t / 0.6)
    s = 260 * (0.6 + 0.4 * k)
    ordner_icon(d, (W - s) / 2, 430 - s * 0.4, s, k)
    plus_a = int(255 * k)
    cx, cy = W / 2, 430 - s * 0.4 + s * 0.78 * 0.66
    L = s * 0.17
    d.line([(cx - L, cy), (cx + L, cy)], fill=(255, 255, 255, plus_a), width=int(s * 0.07))
    d.line([(cx, cy - L), (cx, cy + L)], fill=(255, 255, 255, plus_a), width=int(s * 0.07))
    a = fade(t, 0.4)
    text_c(d, 720, "Folder Generator", F_TITLE, WHITE, a)
    b = fade(t, 1.0)
    text_c(d, 900, "Creates random folders & files", F_TXT, MUTED, b)
    text_c(d, 965, "with made-up names –", F_TXT, MUTED, b)
    text_c(d, 1030, "filled with nonsense text.", F_TXT, MUTED, b)
    c = fade(t, 1.9)
    text_c(d, 1200, "In one click.", F_BIG, GOLD, c)
    # example names drifting by
    beispiele = [n for _, o, n in ZEILEN if o][:4]
    for i, n in enumerate(beispiele):
        k2 = fade(t, 2.2 + i * 0.25, 0.4)
        text_c(d, 1380 + i * 70, n, F_MONO, (200, 205, 220), k2 * 0.85)


# App window mock (layout taken from the real Tk window, scaled)
S = 1.92
WX, WY = (W - 545 * S) / 2, 760
APP_STEPS = [(0.0, "1  Pick a target folder"), (2.2, "2  Choose a base word"), (3.6, "3  Click “Create folders”")]
ZIEL_TXT = r"C:\Users\You\Desktop\Test"


def r(x, y, w, h):
    return [WX + x * S, WY + y * S, WX + (x + w) * S, WY + (y + h) * S]


def s_app(t, d, img):
    # caption
    aktiv = [s for s in APP_STEPS if t >= s[0]][-1]
    ca = fade(t, aktiv[0], 0.35)
    text_c(d, 470, "How it works", F_SMALL, MUTED, fade(t, 0))
    text_c(d, 540 + 20 * (1 - ca), aktiv[1], F_BIG, GOLD, ca)

    k = ease(t / 0.5)
    if k <= 0:
        return
    # window with shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle(r(0, 0, 545, 245), fill=(0, 0, 0, int(140 * k)))
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    img.alpha_composite(sh, (0, 18))
    d.rectangle(r(0, 0, 545, 245), fill=WIN_BG + (int(255 * k),), outline=WIN_BORDER + (int(255 * k),))
    if k < 1:
        return
    fs = lambda size: font("segoeui.ttf", int(size * S))  # noqa: E731
    f9, f9b = fs(14), font("segoeui.ttf", int(14 * S))
    # title bar
    d.rectangle(r(0, 0, 545, 30), fill=(255, 255, 255, 255))
    ordner_icon(d, WX + 10 * S, WY + 8 * S, 16 * S)
    d.text((WX + 32 * S, WY + 7 * S), "Folder Generator", font=f9, fill=(30, 30, 30, 255))
    for i, sym in enumerate(["—", "☐", "✕"]):
        d.text((WX + (420 + i * 47) * S, WY + 6 * S), sym, font=font("seguisym.ttf", int(12 * S)),
               fill=(60, 60, 60, 255) if i != 1 else (170, 170, 170, 255))

    def feld(x, y, w, inhalt, fokus=False):
        d.rectangle(r(x, y, w, 23), fill=(255, 255, 255, 255),
                    outline=((0, 120, 215, 255) if fokus else (122, 122, 122, 255)), width=2)
        d.text((WX + (x + 4) * S, WY + (y + 1) * S), inhalt, font=f9, fill=WIN_TXT + (255,))

    def knopf(x, y, w, h, txt, gedrueckt=False, hover=False):
        fill = (204, 228, 247, 255) if gedrueckt else ((229, 241, 251, 255) if hover else (225, 225, 225, 255))
        d.rectangle(r(x, y, w, h), fill=fill, outline=(0, 120, 215, 255) if hover else (173, 173, 173, 255), width=2)
        bb = d.textbbox((0, 0), txt, font=f9)
        d.text((WX + (x + w / 2) * S - (bb[2] - bb[0]) / 2, WY + (y + h / 2) * S - (bb[3] - bb[1]) / 2 - bb[1]),
               txt, font=f9, fill=WIN_TXT + (255,))

    def label(x, y, txt):
        d.text((WX + x * S, WY + y * S), txt, font=f9b, fill=WIN_TXT + (255,))

    # typing progress
    n_ziel = int(clamp((t - 0.7) / 1.3) * len(ZIEL_TXT))
    wort_alt, wort_neu = "Sync", "Project"
    if t < 2.5:
        wort = wort_alt
    else:
        wort = wort_neu[:int(clamp((t - 2.6) / 0.7) * len(wort_neu))]
    klick = 4.9
    blink = int(t * 2.5) % 2 == 0

    label(10, 40, "Target folder")
    feld(140, 37, 280, ZIEL_TXT[:n_ziel] + ("|" if 0.7 <= t < 2.2 and blink else ""), 0.7 <= t < 2.2)
    knopf(433, 35, 100, 26, "Browse …")
    label(10, 72, "Base word")
    feld(140, 69, 140, wort + ("|" if 2.4 <= t < 3.6 and blink else ""), 2.4 <= t < 3.6)
    label(10, 102, "Top-level folders")
    feld(140, 99, 50, "6")
    label(10, 132, "Max. depth")
    feld(140, 129, 50, "3")
    label(360, 164, "Language:")
    knopf(450, 160, 85, 26, "English")
    hover = 4.3 <= t < 5.4
    knopf(140, 160, 170, 28, "Create folders", gedrueckt=klick <= t < klick + 0.25, hover=hover)
    if t >= klick + 0.3:
        sa = fade(t, klick + 0.3, 0.3)
        txt = f"Done: {ZAHLEN['ordner']} folders and {ZAHLEN['dateien']} files in {ZIEL_TXT}"
        d.text((WX + 10 * S, WY + 205 * S), txt, font=fs(12.5), fill=(85, 85, 85, int(255 * sa)))

    # mouse cursor
    start = (WX + 600 * S, WY + 330 * S)
    ziel = (WX + 225 * S, WY + 176 * S)
    m = ease_io((t - 3.8) / 0.9)
    if t >= 3.6:
        cursor(d, start[0] + (ziel[0] - start[0]) * m, start[1] + (ziel[1] - start[1]) * m,
               pressed=klick <= t < klick + 0.25)
    if t >= klick + 0.45:
        k3 = fade(t, klick + 0.45)
        text_c(d, WY + 300 * S, "✓", F_SYM, GREEN, k3)
        text_c(d, WY + 300 * S + 90, "Done in a split second", F_MID, WHITE, k3)


def s_tree(t, d):
    text_c(d, 200, "The result:", F_SMALL, MUTED, fade(t, 0))
    text_c(d, 255, "realistic-looking clutter", F_BIG, GOLD, fade(t, 0.1))
    y0, zh = 420, 56
    sichtbar = ZEILEN[:20]
    for i, (tiefe, ist_ordner, name) in enumerate(sichtbar):
        k = fade(t, 0.4 + i * 0.12, 0.3)
        if k <= 0:
            break
        x = 90 + tiefe * 56 - 20 * (1 - k)
        y = y0 + i * zh
        if tiefe:
            d.line([(x - 30, y + 22), (x - 8, y + 22)], fill=(90, 98, 120, int(255 * k)), width=3)
        (ordner_icon if ist_ordner else datei_icon)(d, x, y + 4, 40, k)
        d.text((x + 56, y - 2), name, font=F_SMALL, fill=(WHITE if ist_ordner else MUTED) + (int(255 * k),))
    # file preview card
    if BEISPIEL:
        k = fade(t, 3.6, 0.45)
        if k > 0:
            name, zeilen = BEISPIEL
            umbruch = []
            for z in zeilen:
                umbruch += textwrap.wrap(z, 44)
            umbruch = umbruch[:5]
            hoehe = 175 + len(umbruch) * 50
            top = H - 90 - hoehe + 120 * (1 - k)
            d.rounded_rectangle([60, top, W - 60, top + hoehe], radius=28, fill=(14, 18, 30, int(255 * k)),
                                outline=GOLD + (int(255 * k),), width=3)
            d.text((100, top + 30), name, font=F_MONO, fill=GOLD + (int(255 * k),))
            d.text((100, top + 78), "…even filled with nonsense text:", font=F_SMALL, fill=MUTED + (int(255 * k),))
            for j, z in enumerate(umbruch):
                d.text((100, top + 145 + j * 50), z, font=F_MONO, fill=(215, 220, 230, int(255 * k)))


FEATURES = [
    "Choose your own base word",
    "Set how many folders & how deep",
    "English & Deutsch built in",
    "Never overwrites or deletes",
    "Free installer – no Python needed",
]


def s_features(t, d):
    text_c(d, 380, "Why you’ll like it", F_BIG, WHITE, fade(t, 0))
    for i, f in enumerate(FEATURES):
        k = fade(t, 0.4 + i * 0.4, 0.4)
        y = 620 + i * 160
        x = 120 + 40 * (1 - k)
        d.rounded_rectangle([x - 30, y - 22, W - 90 + 40 * (1 - k), y + 100], radius=26,
                            fill=(255, 255, 255, int(18 * k)))
        d.text((x, y), "✓", font=F_SYM, fill=GREEN + (int(255 * k),))
        d.text((x + 90, y + 6), f, font=F_TXT, fill=WHITE + (int(255 * k),))


def s_cta(t, d):
    k = ease(t / 0.6)
    s = 230
    pulse = 1 + 0.04 * math.sin(t * 4)
    ss = s * pulse * (0.7 + 0.3 * k)
    ordner_icon(d, (W - ss) / 2, 520 - ss * 0.4, ss, k)
    text_c(d, 800, "Folder Generator", F_TITLE, WHITE, fade(t, 0.3))
    text_c(d, 980, "Free for Windows", F_MID, MUTED, fade(t, 0.7))
    b = fade(t, 1.2)
    if b > 0:
        bw, bh, by = 700, 130, 1180 + 30 * (1 - b)
        d.rounded_rectangle([(W - bw) / 2, by, (W + bw) / 2, by + bh], radius=65, fill=GOLD + (int(255 * b),))
        text_c(d, by + 30, "Link in bio", F_BIG, (20, 20, 30), b)
    text_c(d, 1420, "Download • Install • Create", F_SMALL, MUTED, fade(t, 1.8))


RENDER = {"hook": s_hook, "intro": s_intro, "app": s_app, "tree": s_tree, "features": s_features, "cta": s_cta}


def szene_bild(name, t):
    img = BG.copy()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if name == "app":
        s_app(t, d, layer)
    else:
        RENDER[name](t, d)
    img.alpha_composite(layer)
    # progress bar at the very bottom
    return img


def frame(gt):
    start = 0.0
    for i, (name, dauer) in enumerate(SZENEN):
        if gt < start + dauer or i == len(SZENEN) - 1:
            lt = gt - start
            img = szene_bild(name, lt)
            rest = dauer - lt
            if rest < UEBERGANG and i < len(SZENEN) - 1:
                nxt = szene_bild(SZENEN[i + 1][0], 0.0)
                img = Image.blend(img, nxt, ease_io(1 - rest / UEBERGANG))
            return img
        start += dauer


def fortschritt(img, gt, total):
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 10, W * gt / total, H], fill=GOLD + (255,))
    return img


def main():
    out, cover = sys.argv[1], sys.argv[2]
    total = sum(d for _, d in SZENEN)
    n = int(total * FPS)
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
           "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        gt = i / FPS
        img = fortschritt(frame(gt), gt, total)
        p.stdin.write(img.convert("RGB").tobytes())
        if i % 150 == 0:
            print(f"frame {i}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    # cover image: intro scene, fully built
    szene_bild("intro", 3.5).convert("RGB").save(cover)
    # preview stills for checking
    vorschau = os.path.join(os.path.dirname(os.path.abspath(out)), "_preview")
    os.makedirs(vorschau, exist_ok=True)
    for gt in (8.0, 9.5, 13.5, 18.5):
        if gt < total:
            frame(gt).convert("RGB").resize((540, 960)).save(os.path.join(vorschau, f"t{gt:04.1f}.png"))
    print("ok", total, "s", p.returncode)


if __name__ == "__main__":
    main()
