"""Where the face is, so text never covers it.
zone(video) -> (top, bottom) in 1080x1920 pixels: the band from forehead to chin
across the whole video (cached next to the video). Text must stay above `top`
or below `bottom`."""
import json, os

def zone(video, pad_top=40, pad_bottom=90):
    cache = os.path.join(os.path.dirname(os.path.abspath(video)), "face_zone.json")
    if os.path.exists(cache):
        z = json.load(open(cache)); return z["top"], z["bottom"]
    top, bot = 560, 1200                                      # safe default for a centered talking head
    try:
        import cv2
        det = cv2.CascadeClassifier(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "haarcascade_frontalface_default.xml"))
        cap = cv2.VideoCapture(video); n = int(cap.get(7)) or 1; h = cap.get(4) or 1920; sc = 1920 / h
        tops, bots = [], []
        for i in range(0, n, max(1, n // 40)):
            cap.set(1, i); ok, f = cap.read()
            if not ok: continue
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            fs = det.detectMultiScale(g, 1.1, 6, minSize=(int(160 / sc), int(160 / sc)))
            if len(fs):
                x, y, w, hh = max(fs, key=lambda r: r[2] * r[3])
                tops.append(y * sc); bots.append((y + hh * 1.12) * sc)   # haar box stops at the mouth: add the chin
        if tops:
            tops.sort(); bots.sort()
            top = int(tops[max(0, len(tops) // 10)] - pad_top)          # near the highest the face goes
            bot = int(bots[min(len(bots) - 1, len(bots) * 9 // 10)] + pad_bottom)  # near the lowest
    except Exception:
        pass
    top, bot = max(200, top), min(1700, bot)
    json.dump({"top": top, "bottom": bot}, open(cache, "w"))
    return top, bot
