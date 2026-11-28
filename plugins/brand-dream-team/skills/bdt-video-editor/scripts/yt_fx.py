"""Reels effects rebuilt for wide YouTube video (1920x1080). Batch 1: glass_type, labels, digital_zoom, cover_story, keyword_cloud.
Each class: __init__(P) then draw(bg float32 HxWx3, f_original, t, dur)."""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "fxlib")); sys.path.insert(0, HERE)
from fx import font, ease, back, over, rgba_text, scale_rgba, rotate_rgba
from seg import person_mask
W, H = 1920, 1080
import fx as _fx, fx2, fx3
for _m in (_fx, fx2, fx3): _m.W, _m.H = W, H  # helpers clip to their module size
from fx import card, INK
ACC = [(245, 186, 203)]; ON = (12, 10, 11)
def acc(): return ACC[0]
def person_over(dst, frame, m): return dst * (1 - m[..., None]) + frame * m[..., None]
def fitw(text, fname, size, maxw):
    f = font(fname, size)
    while f.getlength(text) > maxw and size > 40: size -= 10; f = font(fname, size)
    return f
def tape(text, deg, size=62):
    f = font("PlayfairDisplay-BoldItalic.ttf", size); w = int(f.getlength(text)) + 70
    im = Image.new("RGBA", (w + 20, int(size * 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([10, 10, w + 10, size * 2 - 10], fill=acc() + (238,))
    d.text((w / 2 + 10, size), text, font=f, fill=ON, anchor="mm")
    return rotate_rgba(np.array(im), deg)

class Base:
    def __init__(s, P): s.P = P; s.m = None; s.k = 0
    def mask(s, f):
        if s.m is None or s.k % 2 == 0:
            m = person_mask(f.astype(np.uint8)); s.m = m if s.m is None else 0.65 * m + 0.35 * s.m
        s.k += 1; return s.m

class GlassType(Base):
    """one huge word rises behind her head"""
    def __init__(s, P):
        super().__init__(P); txt = P["word"].upper()
        s.big = rgba_text(txt, fitw(txt, "InterDisplay-Black.otf", 380, W - 160), (255, 255, 255, 240), shadow=0.3, track=-16)
    def draw(s, bg, f, t, dur):
        m = s.mask(f); e = ease(t / 0.5) * (1 - ease((t - dur + 0.3) / 0.3))
        over(bg, s.big, (W - s.big.shape[1]) / 2, 40 + 140 * (1 - ease(t / 0.5)), e)
        bg[:] = person_over(bg, f, m)

class CoverStory(Base):
    """magazine masthead behind her head, cover lines in front"""
    def __init__(s, P):
        super().__init__(P); txt = P["title"].upper()
        s.mast = rgba_text(txt, fitw(txt, "PlayfairDisplay-BoldItalic.ttf", 330, W - 200), (255, 255, 255, 245), shadow=0.25)
        s.sub = rgba_text(P.get("sub", "").upper(), font("InterDisplay-SemiBold.otf", 34), (255, 255, 255, 255), shadow=0.5, track=8) if P.get("sub") else None
        s.side = [rgba_text(x, font("PlayfairDisplay-BoldItalic.ttf", 64), acc() + (255,), shadow=0.5) for x in P.get("lines", [])]
    def draw(s, bg, f, t, dur):
        m = s.mask(f); out = 1 - ease((t - dur + 0.3) / 0.3); e = ease(t / 0.5) * out
        over(bg, s.mast, (W - s.mast.shape[1]) / 2, 10 - 120 * (1 - ease(t / 0.5)), e)
        if s.sub is not None: over(bg, s.sub, (W - s.sub.shape[1]) / 2, 375, ease((t - 0.4) / 0.4) * out)
        bg[:] = person_over(bg, f, m)
        for j, im in enumerate(s.side):
            x = 90 if j % 2 == 0 else W - 90 - im.shape[1]
            over(bg, im, x + (-40 if j % 2 == 0 else 40) * (1 - ease((t - 0.7 - j * .3) / 0.4)), 720 + (j // 2) * 110, ease((t - 0.7 - j * 0.3) / 0.4) * out)

class Labels(Base):
    """2-3 taped labels slap on around her, one at a time"""
    spots = [(170, 250, -6), (1330, 330, 5), (230, 640, -3)]
    def __init__(s, P):
        super().__init__(P)
        s.tags = [(tape(txt, d), x, y, st) for txt, (x, y, d), st in zip(P["items"][:3], s.spots, P.get("at", [0.2, 0.7, 1.2]))]
    def draw(s, bg, f, t, dur):
        out = 1 - ease((t - dur + 0.3) / 0.3)
        for img, x, y, st in s.tags:
            p = (t - st) / 0.25
            if p <= 0: continue
            im = scale_rgba(img, 1.6 - 0.6 * ease(p))
            over(bg, im, min(x, W - img.shape[1] - 40) - (im.shape[1] - img.shape[1]) / 2, y - (im.shape[0] - img.shape[0]) / 2, min(1, p * 2) * out)

class DigitalZoom(Base):
    """black-and-white punch-in on one word"""
    def __init__(s, P):
        super().__init__(P); w = P["word"]
        s.r = rgba_text(w, fitw(w, "InterDisplay-Bold.otf", 150, W - 200), (255, 255, 255, 255), track=-5)
    def draw(s, bg, f, t, dur):
        g = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_RGB2GRAY)
        g = cv2.cvtColor(cv2.convertScaleAbs(g, alpha=1.15, beta=-10), cv2.COLOR_GRAY2RGB)
        z = 1 + 0.28 * ease((t - 0.1) / 0.15); M = cv2.getRotationMatrix2D((W / 2, H * 0.36), 0, z)
        bg[:] = cv2.warpAffine(g, M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        over(bg, s.r, (W - s.r.shape[1]) / 2, 820, ease((t - 0.1) / 0.2))

class KeywordCloud(Base):
    """the things she lists float around her, on both sides"""
    spots = [(150, 170), (1450, 150), (90, 420), (1530, 430), (260, 690), (1390, 700), (600, 90), (1100, 80)]
    def __init__(s, P):
        super().__init__(P); ws = P["words"][:8]; gap = P.get("span", 1.6) / max(1, len(ws))
        s.imgs = []
        for j, (wd, (x, y)) in enumerate(zip(ws, s.spots)):
            r = rgba_text(wd, font("PlayfairDisplay-BoldItalic.ttf" if j % 3 == 1 else "InterDisplay-SemiBold.otf", 64 if j % 3 == 1 else 54),
                          (acc() if j % 3 == 1 else (255, 255, 255)) + (240,), shadow=0.6)
            s.imgs.append((r, min(x, W - r.shape[1] - 40), y, 0.1 + j * gap))
    def draw(s, bg, f, t, dur):
        out = 1 - ease((t - dur + 0.3) / 0.3)
        for j, (im, x, y, st) in enumerate(s.imgs):
            a = ease((t - st) / 0.3) * out
            over(bg, im, x + 8 * math.sin(t * 2 + j), y - 24 * a + 6 * math.cos(t * 1.7 + j), a)


def load(path):
    im = cv2.imread(path, cv2.IMREAD_COLOR); return None if im is None else cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
def cover(img, w, h):
    ih, iw = img.shape[:2]; sc = max(w / iw, h / ih); r = cv2.resize(img, (int(iw * sc + 1), int(ih * sc + 1)), interpolation=cv2.INTER_AREA)
    y = (r.shape[0] - h) // 2; x = (r.shape[1] - w) // 2; return r[y:y + h, x:x + w]
def tall(img): return cover(img, 1080, 1920)  # card/polaroid helpers crop tall pictures
def pics(P, n):
    out = [load(x) for x in P.get("photos", [])]; out = [i for i in out if i is not None]
    return [out[j % len(out)] for j in range(n)] if out else []
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# ------------------------------------------------------------------ batch 2: cards
class Terminal(Base):
    """a code window on the right types a command, then ticks items off"""
    def __init__(s, P): super().__init__(P); s.cache = {}
    def card(s, done, typed):
        if (done, typed) in s.cache: return s.cache[(done, typed)]
        w, h = 760, 380; im, p = card(w, h, (32, 28, 33, 240), 30, outline=(255, 255, 255, 40)); d = ImageDraw.Draw(im)
        for j, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): d.ellipse([p + 30 + j * 30, p + 26, p + 48 + j * 30, p + 44], fill=c)
        d.text((p + 140, p + 35), s.P.get("title", "~/notes"), font=font("InterDisplay-SemiBold.otf", 24), fill=(170, 165, 172), anchor="lm")
        mono = ImageFont.truetype(MONO, 30); d.text((p + 36, p + 86), "> " + typed, font=mono, fill="white")
        for j, it in enumerate(s.P.get("items", [])[:done]):
            y = p + 150 + j * 52; d.text((p + 60, y), "✓", font=font("InterDisplay-Bold.otf", 32), fill=acc()); d.text((p + 100, y), it, font=mono, fill=(225, 225, 225))
        s.cache[(done, typed)] = np.array(im); return s.cache[(done, typed)]
    def draw(s, bg, f, t, dur):
        cmd = s.P.get("command", ""); items = s.P.get("items", [])[:4]; out = 1 - ease((t - dur + 0.3) / 0.3)
        n = int(len(cmd) * min(1, t / 0.9)); done = max(0, min(len(items), int((t - 1.0) / 0.35)))
        tm = scale_rgba(s.card(done, cmd[:n] + ("|" if n < len(cmd) else "")), 0.8); e = ease(t / 0.35)
        over(bg, tm, W - tm.shape[1] - 10 + 120 * (1 - e), 330, e * out)

class StyleCards(Base):
    """picture cards fan out on the left: options side by side"""
    def __init__(s, P):
        super().__init__(P); names = P.get("names", [])[:4]; ph = pics(P, len(names))
        s.cards = [scale_rgba(fx2.style_card(tall(p), n), 0.82) for p, n in zip(ph, names)]
        s.tag = fx2.pill_tag(P["tag"], acc() + (255,), ON, 30) if P.get("tag") else None
    def draw(s, bg, f, t, dur):
        e = back(t / 0.7); out = 1 - ease((t - dur + 0.3) / 0.3); n = len(s.cards); mid = (n - 1) / 2
        for j, c in enumerate(s.cards):
            rc = rotate_rgba(c, -((j - mid) * 10) * e); cx = 320 + (j - mid) * 118 * e; cy = 600 + abs(j - mid) * 34 * e
            over(bg, rc, cx - rc.shape[1] / 2, cy - rc.shape[0] / 2, ease(t / 0.2) * out)
        if s.tag is not None and out > 0.05: fx2.pop_in(bg, s.tag, 320 - s.tag.shape[1] / 2, 330, t, 0.9)

class FeatureTags(Base):
    """frosted pills with icons appear one by one, on both sides of her"""
    def __init__(s, P):
        super().__init__(P); s.its = []
        for j, it in enumerate(P.get("items", [])[:4]):
            txt, ic = (it.get("text", ""), it.get("icon")) if isinstance(it, dict) else (it, None)
            s.its.append((txt, ic, 90 if j % 2 == 0 else None, 300 + (j // 2) * 150, 0.2 + j * 0.45))
    def draw(s, bg, f, t, dur):
        out = 1 - ease((t - dur + 0.3) / 0.3)
        for txt, ic, x, y, st in s.its:
            if x is None: x = W - 90 - int(font("InterDisplay-SemiBold.otf", 44).getlength(txt) + (72 if ic else 0) + 56)
            bg[:] = fx3.frost_pill(bg, txt, ic, x, y + 14 * (1 - fx3.slide(t, st, 0.3)), fx3.slide(t, st, 0.25) * out, size=44)

class PromptBox(Base):
    """a white box in the lower third types out words to copy"""
    def __init__(s, P): super().__init__(P); s.cache = {}
    def box(s, n):
        if n in s.cache: return s.cache[n]
        text = s.P.get("text", ""); w, h = 1100, 210; im, p = card(w, h, (255, 255, 255, 250), 24); d = ImageDraw.Draw(im)
        d.text((p + 34, p + 40), s.P.get("header", "COPY THIS"), font=font("Montserrat-800.ttf", 22), fill=(150, 150, 150), anchor="lm")
        f = font("InterDisplay-Bold.otf", 36); line, lines = "", []
        for wd in text[:n].split(" "):
            if f.getlength(line + " " + wd) > w - 70: lines.append(line); line = wd
            else: line = (line + " " + wd).strip()
        lines.append(line)
        for j, ln in enumerate(lines[:3]): d.text((p + 34, p + 92 + j * 46), ln, font=f, fill=INK, anchor="lm")
        s.cache[n] = np.array(im); return s.cache[n]
    def draw(s, bg, f, t, dur):
        L = len(s.P.get("text", "")); out = 1 - ease((t - dur + 0.3) / 0.3)
        pb = s.box(int(L * min(1, max(0, (t - 0.3) / max(0.8, dur - 1.2)))))
        e = ease((t - 0.1) / 0.3); over(bg, pb, (W - pb.shape[1]) / 2, H - pb.shape[0] - 40 + 60 * (1 - e), e * out)

class ScreenshotDrop(Base):
    """their screenshot drops in on the right as a rounded card"""
    def __init__(s, P):
        super().__init__(P); img = load(P["image"])
        h, w = img.shape[:2]; sc = min(620 / w, 820 / h); img = cv2.resize(img, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
        c, p = card(img.shape[1] + 24, img.shape[0] + 24, (255, 255, 255, 255), 34)
        m = Image.new("L", (img.shape[1], img.shape[0]), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, img.shape[1] - 1, img.shape[0] - 1], 26, fill=255)
        c.paste(Image.fromarray(img), (p + 12, p + 12), m); s.c = rotate_rgba(np.array(c), P.get("tilt", -3))
    def draw(s, bg, f, t, dur):
        e = back(t / 0.5); out = ease((t - dur + 0.3) / 0.3)
        over(bg, s.c, W - s.c.shape[1] - 70, (H - s.c.shape[0]) / 2 - (s.c.shape[0] + 200) * (1 - e) - 500 * out, 1 - out)

# ------------------------------------------------------------------ batch 3: pop-ups and camera
def app_icon(letter):
    def ic(lay, x, y, sz):
        d = ImageDraw.Draw(lay); d.rounded_rectangle([x, y, x + sz, y + sz], int(sz * 0.23), fill=acc())
        d.text((x + sz / 2, y + sz / 2), letter, font=font("InterDisplay-Black.otf", int(sz * 0.55)), fill=ON, anchor="mm")
    return ic

class Sales(Base):
    """sale notifications stack in the top right"""
    def draw(s, bg, f, t, dur):
        P = s.P; cnt = int(P.get("count", 3)); n = sum(1 for j in range(cnt) if t > 0.15 + j * 0.4)
        out = ease((t - dur + 0.3) / 0.3); x0 = W - 960 - 50
        for depth in range(min(n, 3) - 1, -1, -1):
            j = n - 1 - depth; y = 50 + depth * 26; xo = x0 + depth * 24
            if depth == 0: y = y - 220 * (1 - back((t - (0.15 + j * 0.4)) / 0.35))
            bg[:] = fx3.ios_notification(bg, xo, y - 260 * out, P.get("app", "Stan"), P.get("title", "New sale: $97.00"), P.get("body", ""),
                                         fx3.icon_sale, [1, 0.8, 0.6][depth] * (1 - out), blank=depth > 0)

class Notify(Base):
    """one iPhone notification slides down in the top right"""
    def __init__(s, P): super().__init__(P); s.ic = app_icon((P.get("app") or "•")[:1].upper())
    def draw(s, bg, f, t, dur):
        p = back((t - 0.1) / 0.45); out = ease((t - dur + 0.35) / 0.35)
        y = 50 - 260 * (1 - p) - 300 * out if t > 0.1 else -300
        bg[:] = fx3.ios_notification(bg, W - 960 - 50, y, s.P.get("app", ""), s.P.get("title", ""), s.P.get("body", ""), s.ic, min(1, max(0, (t - 0.1) * 5)) * (1 - out))

class GreenScreen(Base):
    """her background swaps for a picture, or a dark title card in her colors"""
    def __init__(s, P):
        super().__init__(P); img = load(P["image"]) if P.get("image") else None
        if img is None:
            cv = Image.new("RGB", (W, H), (24, 22, 25)); d = ImageDraw.Draw(cv)
            ft = fitw(P.get("title", ""), "InterDisplay-Bold.otf", 80, 400); fa = fitw(P.get("accent", ""), "PlayfairDisplay-BoldItalic.ttf", 96, 400)
            for x0 in (50, W - 530):
                d.rounded_rectangle([x0, 110, x0 + 480, 470], 40, fill=(38, 34, 39))
            d.text((290, 270), P.get("title", ""), font=ft, fill="white", anchor="mm"); d.rounded_rectangle([150, 350, 430, 372], 11, fill=acc())
            d.text((W - 290, 290), P.get("accent", ""), font=fa, fill=acc(), anchor="mm")
            s.bgimg = np.array(cv).astype(np.float32)
        else: s.bgimg = cover(img, W, H).astype(np.float32)
    def draw(s, bg, f, t, dur):
        m = s.mask(f); e = ease(t / 0.35) * (1 - ease((t - dur + 0.3) / 0.3))
        bg[:] = person_over(f * (1 - e) + s.bgimg * e, f, m)

class PushBack(Base):
    """the video shrinks into a card and her pictures fill in around it"""
    def __init__(s, P):
        super().__init__(P); s.tiles = [cv2.resize(tall(p)[300:1620], (230, 320)) for p in pics(P, 8)]
        s.pos = [(40, 90), (300, 90), (40, 670), (300, 670), (W - 270, 90), (W - 530, 90), (W - 270, 670), (W - 530, 670)]
    def draw(s, bg, f, t, dur):
        e = ease((t - 0.2) / 0.8) * (1 - ease((t - dur + 0.4) / 0.4)); sc = 1 - 0.45 * e
        canvas = np.ones((H, W, 3), np.float32) * np.array([20, 18, 20], np.float32)
        for j, (tl, (x, y)) in enumerate(zip(s.tiles, s.pos)):
            a = ease((t - 0.6 - j * 0.07) / 0.4) * (1 - ease((t - dur + 0.4) / 0.3))
            if a > 0: reg = canvas[y:y + 320, x:x + 230]; reg[:] = reg * (1 - a) + tl * a
        fs = cv2.resize(f, None, fx=sc, fy=sc); ox, oy = (W - fs.shape[1]) // 2, (H - fs.shape[0]) // 2
        rm = Image.new("L", (fs.shape[1], fs.shape[0]), 0)
        ImageDraw.Draw(rm).rounded_rectangle([0, 0, fs.shape[1] - 1, fs.shape[0] - 1], int(44 * e), fill=255)
        rm = np.array(rm).astype(np.float32)[..., None] / 255
        reg = canvas[oy:oy + fs.shape[0], ox:ox + fs.shape[1]]; reg[:] = reg * (1 - rm) + fs * rm
        bg[:] = canvas

class PhotoWall(Base):
    """polaroids pin up on the wall behind her"""
    spots = [(60, 70, -7), (340, 40, 5), (1330, 50, -4), (1600, 90, 8), (110, 470, 4), (1520, 480, -6)]
    def __init__(s, P):
        super().__init__(P); s.pols = [(_fx.polaroid(tall(p), 210, d), x, y) for p, (x, y, d) in zip(pics(P, 6), s.spots)]
    def draw(s, bg, f, t, dur):
        m = s.mask(f); out = 1 - ease((t - dur + 0.3) / 0.3)
        for j, (p, x, y) in enumerate(s.pols):
            pr = (t - j * 0.15) / 0.35
            if pr > 0: over(bg, p, x, y - 80 * (1 - back(pr)), min(1, pr * 2) * out)
        bg[:] = person_over(bg, f, m)

FX = {"glass_type": GlassType, "cover_story": CoverStory, "labels": Labels, "digital_zoom": DigitalZoom, "keyword_cloud": KeywordCloud,
      "terminal": Terminal, "style_cards": StyleCards, "feature_tags": FeatureTags, "prompt_box": PromptBox, "screenshot_drop": ScreenshotDrop,
      "sale_notifications": Sales, "iphone_notification": Notify, "green_screen": GreenScreen, "push_back": PushBack, "photo_wall": PhotoWall}
