"""Brand Dream Team preset: Typewriter.
Monospace caps captions typed on in white label boxes (always below the face), full white title pages
(small accent eyebrow + big bold word + small typewriter line), and split screens: their B-roll video or photo on
top (a soft accent card with a typed line only when they have no B-roll at all). Creator on the bottom half.
usage: python3 typewriter.py <words.json (remapped)> <base.mp4> <plan.json> <out.mp4>"""
import json, subprocess, sys, os
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from sdr import sdr_vf, TAGS
from PIL import ImageFont

WJ, BASE, PLAN, OUT = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "..", "fonts")
W, H = 1080, 1920
P = json.load(open(PLAN))
words = [dict(w) for w in json.load(open(WJ)) if w["w"].strip()]
for w in words: w["w"] = w["w"].upper()

CAP = 74                                                  # caption size
ADV = ImageFont.truetype(os.path.join(FD, "PlexMono-SemiBold.ttf"), CAP).getlength("M")
import face as _face
F_TOP, F_BOT = _face.zone(P.get("src", BASE))
CAM_Y = min(1700, max(1235, F_BOT + CAP))                 # captions sit under the chin, never on the face
ACC = P.get("accent", "#F5BACB").lstrip("#")
ACC_ASS = "&H00%s%s%s" % (ACC[4:6], ACC[2:4], ACC[0:2])
def _deep(h):                                             # a darker accent that reads on white
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4)); k = 0.62
    return "&H00%02X%02X%02X" % (int(b*k), int(g*k), int(r*k))
TOTAL = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", BASE], capture_output=True, text=True).stdout)

def mode_at(t):
    for p in P["pages"]:
        if p["a"] <= t < p["b"]: return "page"
    for s in P["splits"]:
        if s["a"] <= t < s["b"]: return "split"
    return "cam"

# ---- group words: up to 3 words / 17 chars, break on pauses and mode changes
groups, cur = [], []
for i, w in enumerate(words):
    if cur:
        txt = " ".join(x["w"] for x in cur + [w])
        gap = w["t"] - cur[-1]["te"]
        if len(cur) >= 3 or len(txt) > 17 or gap > 0.28 or mode_at(w["t"]) != mode_at(cur[0]["t"]):
            groups.append(cur); cur = []
    cur.append(w)
groups.append(cur)

def ts(x):
    x = max(0, x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"

ev = []
for gi, g in enumerate(groups):
    a = g[0]["t"]; nxt = groups[gi+1][0]["t"] if gi + 1 < len(groups) else TOTAL
    b = min(nxt, g[-1]["te"] + 0.6); b = max(b, a + 0.35)
    text = " ".join(x["w"] for x in g); m = mode_at(a)
    edges = [p["b"] for p in P["pages"] + P["splits"] if p["a"] <= a < p["b"]] + \
            [p["a"] for p in P["pages"] + P["splits"] if p["a"] > a]
    if edges: b = min(b, min(edges))                      # stop at the switch between full screen and split
    if b - a < 0.12: continue
    style = {"cam": "Box", "page": "Page", "split": "Split"}[m]
    y = {"cam": CAM_Y, "page": 1180, "split": 960}[m]
    x0 = round(W/2 - len(text)*ADV/2)
    step = min(0.035, (b - a) * 0.45 / max(1, len(text)))
    for k in range(1, len(text) + 1):
        if k < len(text) and text[k-1] == " ": continue
        s = a + (k-1)*step; e = a + k*step if k < len(text) else b
        if e - s < 0.005: continue
        ev.append(f"Dialogue: 2,{ts(s)},{ts(e)},{style},,0,0,0,,{{\\an4\\pos({x0},{y})}}{text[:k]}")

for s_ in P["splits"]:
    if s_.get("broll"): continue
    line = s_.get("card", "").upper(); n = len(line)
    for k in range(1, n + 1):
        if k < n and line[k-1] == " ": continue
        a_ = s_["a"] + 0.2 + (k-1)*0.035; e_ = s_["a"] + 0.2 + k*0.035 if k < n else s_["b"]
        ev.append(f"Dialogue: 3,{ts(a_)},{ts(e_)},Box,,0,0,0,,{{\\an4\\pos({round(W/2 - n*ADV/2)},480)}}{line[:k]}")

# ---- white title pages: big word pops in, small typewriter line under it
for j, p in enumerate(P["pages"]):
    a, b = p["a"], p["b"]
    eb = p.get("eyebrow", f"PART {j+1}").upper()
    ev.append(f"Dialogue: 3,{ts(a)},{ts(b)},Eye,,0,0,0,,{{\\an5\\pos(540,690)\\fad(120,0)}}{eb}")
    ev.append(f"Dialogue: 3,{ts(a)},{ts(b)},Big,,0,0,0,,{{\\an5\\pos(540,820)\\fscx88\\fscy88\\t(0,180,\\fscx100\\fscy100)\\fad(60,0)}}{p['big']}")
    sub = p["small"]; n = len(sub)
    for k in range(1, n + 1):
        s = a + 0.25 + (k-1)*0.03; e = a + 0.25 + k*0.03 if k < n else b
        ev.append(f"Dialogue: 3,{ts(s)},{ts(e)},Small,,0,0,0,,{{\\an7\\pos({round(540 - n*19.2/2)},{935})}}{sub[:k]}")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Box,IBM Plex Mono SemiBold,{CAP},&H00141414,&H00141414,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,3,16,0,4,0,0,0,1
Style: Split,IBM Plex Mono SemiBold,{CAP},&H00FFFFFF,&H00FFFFFF,&H00141414,&H00141414,0,0,0,0,100,100,0,0,3,16,0,4,0,0,0,1
Style: Page,IBM Plex Mono SemiBold,{CAP},&H00141414,&H00141414,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,1,0,0,4,0,0,0,1
Style: Big,Inter Display Black,210,&H00141414,&H00141414,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,-4,0,1,0,0,5,0,0,0,1
Style: Eye,Inter Display Black,30,{_deep(ACC)},{_deep(ACC)},&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,12,0,1,0,0,5,0,0,0,1
Style: Small,IBM Plex Mono Medium,32,&H00141414,&H00141414,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
assp = os.path.join(os.path.dirname(os.path.abspath(OUT)), "typewriter.ass"); open(assp, "w").write(ass)

# ---- compose: splits (B-roll top, creator bottom), white pages, captions
inputs = ["-i", BASE]; fc = "[0:v]setsar=1,format=yuv420p[v0];"; last = "v0"
cam = f"[0:v]crop=1080:960:0:{P.get('face_y', max(0, min(960, F_TOP - 120)))},setsar=1[camc];"
fc += cam; fc += "[camc]split=" + str(max(1, len(P["splits"]))) + "".join(f"[cc{i}]" for i in range(max(1, len(P["splits"])))) + ";"
from PIL import Image as _I
_card = os.path.join(os.path.dirname(os.path.abspath(OUT)), "tw_card.png")
_r, _g, _b = (int(ACC[i:i+2], 16) for i in (0, 2, 4)); _im = _I.new("RGB", (1080, 960))
_px = [(int(255 + (_r - 255) * (0.25 + 0.75 * (x + y) / 2040)), int(255 + (_g - 255) * (0.25 + 0.75 * (x + y) / 2040)), int(255 + (_b - 255) * (0.25 + 0.75 * (x + y) / 2040))) for y in range(0, 960, 8) for x in range(0, 1080, 8)]
_sm = _I.new("RGB", (135, 120)); _sm.putdata(_px); _sm.resize((1080, 960), _I.BILINEAR).save(_card)
for i, s in enumerate(P["splits"]):
    k = i + 1; d = s["b"] - s["a"]
    if not s.get("broll"):
        inputs += ["-loop", "1", "-t", f"{s['b'] + 0.1:.3f}", "-i", _card]
        fc += f"[{k}:v]setsar=1,format=yuv420p[t{i}];"
        fc += f"[{last}][t{i}]overlay=0:0:enable='between(t,{s['a']},{s['b']})'[o{i}a];"
        fc += f"[o{i}a][cc{i}]overlay=0:960:enable='between(t,{s['a']},{s['b']})',drawbox=0:957:1080:6:white:t=fill:enable='between(t,{s['a']},{s['b']})'[o{i}];"
        last = f"o{i}"; continue
    src = s["broll"]
    if src.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".heic")):   # a photo: slow push-in so it feels alive
        inputs += ["-loop", "1", "-framerate", "30", "-t", f"{d + 0.2:.3f}", "-i", src]
        fc += (f"[{k}:v]scale=1188:1056:force_original_aspect_ratio=increase,crop=1188:1056,"
               f"zoompan=z='1+0.08*on/{max(1, int(d * 30))}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x960:fps=30,"
               f"setpts=PTS-STARTPTS+{s['a']}/TB,setsar=1,format=yuv420p[t{i}];")
    else:                                                                  # a video: any shape, filled to the top half
        inputs += ["-i", src]
        fc += (f"[{k}:v]{sdr_vf(src)}trim=start={s.get('ss',0)}:duration={d},setpts=PTS-STARTPTS+{s['a']}/TB,"
               f"scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,setsar=1,format=yuv420p[t{i}];")
    fc += f"[{last}][t{i}]overlay=0:0:eof_action=pass:enable='between(t,{s['a']},{s['b']})'[o{i}a];"
    fc += f"[o{i}a][cc{i}]overlay=0:960:enable='between(t,{s['a']},{s['b']})',drawbox=0:957:1080:6:white:t=fill:enable='between(t,{s['a']},{s['b']})'[o{i}];"
    last = f"o{i}"
for j, p in enumerate(P["pages"]):
    fc += f"[{last}]drawbox=0:0:1080:1920:0xFAFAF7:t=fill:enable='between(t,{p['a']},{p['b']})'[pg{j}];"; last = f"pg{j}"
fc += f"[{last}]subtitles='{assp}':fontsdir='{FD}'[o]"
cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", "[o]", "-map", "0:a?", "-c:v", "libx264", *TAGS, "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("ok", OUT, len(groups), "caption groups")
