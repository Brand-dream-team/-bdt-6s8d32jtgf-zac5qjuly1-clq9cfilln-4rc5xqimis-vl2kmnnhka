"""Brand Dream Team preset: Signature Talk (approved Nov 27, 2026).
- The hook types itself in at the top with a cursor: tight heavy white sans, ONE word in a high-contrast serif italic
  (Playfair Display Italic, a touch taller) in their color. Two lines, set close together. Shown ~3 seconds.
- Then one word at a time just above the head: small words in bold white sans, meaningful words in the pink/brand italic.
- Soft drop shadow only. No pop-ups, no effects, no sound effects: clean and minimal.
usage: python3 signature.py <project> [edit.json]   (run make_base.py first)
  "hook": {"line1": "Clarity comes from", "line2": "moving your feet", "italic": "moving", "end": 3.2}
  "word_y": 430          center of the words; keep them above the head (check a frame)
  "emphasis": ["clarity"]  always italic     "plain": ["really"]  never italic
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); VE = os.path.dirname(HERE); sys.path.insert(0, HERE)
from sdr import TAGS
import brand as _bb
F = os.path.join(VE, "fonts")
BOLD_P = os.path.join(F, "InterDisplay-Bold.otf"); ITAL_P = os.path.join(F, "PlayfairDisplay-Italic-VF.ttf")
WORK = os.path.abspath(sys.argv[1]); CFG = json.load(open(os.path.join(WORK, sys.argv[2] if len(sys.argv) > 2 else "edit.json")))
base = os.path.join(WORK, "base.mp4")
W, H, FPS = 1080, 1920, 30
B = _bb.Brand(CFG); ACC = tuple(int(a + (b - a) * 0.15) for a, b in zip(B.light, B.deep)); WHITE = (255, 255, 255)
import face as _face
F_TOP, F_BOT = _face.zone(CFG.get("src", base))
CY = max(250, min(int(CFG.get("word_y", 430)), F_TOP - 150))   # words stay above the forehead
def norm(s): return s.lower().strip(",.!?\"'")
words = [w for w in json.load(open(os.path.join(WORK, "timeline_words.json"))) if w["w"].strip()]
for w in words:
    n = norm(w["w"])
    if n == "god": w["w"] = "God"
    if n == "i": w["w"] = "I"
STOP = set("i i'm im i've i'll the a an and or but to of in on for at by is are was be been it its it's this that these those you your you're you've my me we our they them their he she his her so if as with from not do does did have has had just very all can will would there here what when who how than then up out about into don't that's".split())
EMPH = {norm(x) for x in CFG.get("emphasis", [])}; PLAIN = {norm(x) for x in CFG.get("plain", [])}
_fc = {}
def font(p, s):
    if (p, s) not in _fc:
        f = ImageFont.truetype(p, s)
        if p == ITAL_P: f.set_variation_by_name(b'Medium Italic')
        _fc[(p, s)] = f
    return _fc[(p, s)]
TRK = -0.035
def seg_w(t, p, s): return font(p, s).getlength(t) + (TRK * s * max(len(t) - 1, 0) if p == BOLD_P else 0)
def draw_seg(d, x, by, t, p, s, c):
    f = font(p, s); asc = f.getmetrics()[0]
    if p == BOLD_P:
        for i, ch in enumerate(t): d.text((x + f.getlength(t[:i]) + TRK * s * i, by - asc), ch, font=f, fill=c)
    else: d.text((x, by - asc), t, font=f, fill=c)
def sp(s): return font(BOLD_P, s).getlength(" ") * 0.8
def render(lines, cursor=False):
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); end = None
    for segs, by in lines:
        if not segs: continue
        lw = sum(seg_w(t, p, s) for t, p, s, _ in segs) + sp(segs[0][2]) * (len(segs) - 1); x = (W - lw) / 2
        for j, (t, p, s, c) in enumerate(segs):
            if j: x += sp(segs[0][2])
            draw_seg(d, x, by, t, p, s, c); x += seg_w(t, p, s)
        end = (x, by, segs[-1][2])
    if cursor and end:
        x, by, s = end; d.rectangle([x + 6, by - s * 0.78, x + 10, by + s * 0.08], fill=(255, 255, 255, 230))
    a = np.array(txt)[:, :, 3]
    sh = Image.fromarray((a * 0.38).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shadow.putalpha(sh)
    shadow = shadow.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, -3))
    return Image.alpha_composite(shadow, txt)
# ---- hook
HK = CFG.get("hook") or {}
HOOK_END = float(HK.get("end", 3.2)) if HK else 0.0
def segs_for(line, ital, hs):
    out, buf = [], []
    for wd in line.split():
        if ital and norm(wd) == norm(ital):
            if buf: out.append((" ".join(buf), BOLD_P, hs, WHITE)); buf = []
            out.append((wd, ITAL_P, int(hs * 1.3), ACC))
        else: buf.append(wd)
    if buf: out.append((" ".join(buf), BOLD_P, hs, WHITE))
    return out
L, HS = [], 108
if HK:
    lines = [HK.get("line1", ""), HK.get("line2", "")]
    while HS > 60 and max(sum(seg_w(t, p, s) for t, p, s, _ in segs_for(l, HK.get("italic"), HS)) + sp(HS) * 2 for l in lines if l) > 960: HS -= 4
    L = [segs_for(l, HK.get("italic"), HS) for l in lines if l]
B1 = CY - 10 - (int(HS * 1.08) // 2 if len(L) > 1 else 0)
def hook_upto(n):
    out, k = [], n
    for i, segs in enumerate(L):
        ss = []
        for t, p, s, c in segs:
            if k <= 0: break
            ss.append((t[:k], p, s, c)); k -= len(t) + 1
        out.append((ss, B1 + i * int(HS * 1.08)))
    return out
total = sum(len(t) + 1 for segs in L for t, *_ in segs)
def word_frame(t):
    t2 = t.strip(",.!?\""); n = norm(t2)
    if n in EMPH or (n not in PLAIN and n not in STOP and len(n) >= 4):
        s = 175
        while seg_w(t2, ITAL_P, s) > 960: s -= 6
        return render([([(t2, ITAL_P, s, ACC)], CY + int(s * 0.28))])
    s = 128
    while seg_w(t2, BOLD_P, s) > 960: s -= 6
    return render([([(t2, BOLD_P, s, WHITE)], CY + int(s * 0.36))])
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base], capture_output=True, text=True).stdout)
out = os.path.join(WORK, "out"); os.makedirs(out, exist_ok=True)
final = os.path.join(out, CFG.get("output", "edit.mp4").replace(".mp4", "-signature-talk.mp4"))
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto[v]", "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", *TAGS,
    "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", final], stdin=subprocess.PIPE)
blank = Image.new("RGBA", (W, H), (0, 0, 0, 0)).tobytes(); cache = {}; wi = 0; TYPE = min(1.3, max(0.6, HOOK_END * 0.4))
for fr in range(int(dur * FPS)):
    t = fr / FPS
    if t < HOOK_END:
        n = min(total, int(t / TYPE * total) + 1); blink = n < total or int(t * 2.5) % 2 == 0; key = ("h", n, blink)
        if key not in cache: cache.clear(); cache[key] = render(hook_upto(n), cursor=blink).tobytes()
        enc.stdin.write(cache[key]); continue
    while wi + 1 < len(words) and words[wi + 1]["t"] <= t: wi += 1
    w = words[wi] if words else None
    if not w or w["t"] > t or w["t"] < HOOK_END or t > w["t"] + 1.2: enc.stdin.write(blank); continue
    if ("w", wi) not in cache: cache.clear(); cache[("w", wi)] = word_frame(w["w"]).tobytes()
    enc.stdin.write(cache[("w", wi)])
enc.stdin.close(); enc.wait(); print("ok", final)
