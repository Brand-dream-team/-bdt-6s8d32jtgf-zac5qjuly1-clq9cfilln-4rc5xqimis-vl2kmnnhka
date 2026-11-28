"""Vlog styles (9:16): the 11 vlog looks in the Studio's Vlog tab. Title text only; the clips keep their own look.
Usage:  python3 scripts/vlog_styles.py <project>     (reads <project>/vlog.json, writes <project>/out/<name>.mp4)
vlog.json:
{ "style": "adayin",                 # glimpse dayinmylife adayin weekenddiaries dailyvlog minivlog weekendglow travel scriptdiaries recap morning
  "text": ["A DAY IN", "My Life", "Daily dose of happiness"],   # the Studio's fields, in order (missing = style default)
  "color": "#F5BACB",                # title color from the Studio
  "extras": ["Montage intro", "Light flicker", "Film grain", "Flash cut", "Time stamps"],   # any of these, optional
  "clips": [{"file": "raw/IMG_1.MOV", "start": 3.2, "dur": 1.2, "label": "7:40 AM"}, ...],  # YOU pick the best moments, in filmed order
  "name": "my-vlog" }
Rules: no color grade, no music. HDR clips are converted to SDR (bt709) only. Length = the clips you chose (about 1-1.3 s each; mini vlog ~0.85 s)."""
import subprocess, sys, json, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from sdr import sdr_vf, TAGS
W,H,FPS=1080,1920,30
F=os.path.join(HERE,"..","fonts")+"/"
PINK=(0xE7,0x96,0xB4); WHITE=(255,255,255); CREAM=(250,240,228)
_fc={}
def font(p,s,var=None,axes=None):
    k=(p,s,var,str(axes))
    if k not in _fc:
        f=ImageFont.truetype(p,s)
        if var: f.set_variation_by_name(var)
        if axes: f.set_variation_by_axes(axes)
        _fc[k]=f
    return _fc[k]
def canvas(): return Image.new("RGBA",(W,H),(0,0,0,0))
def text(img,xy,t,f,fill,anchor="ls",sx=1.0,track=0):
    if sx==1.0 and not track:
        ImageDraw.Draw(img).text(xy,t,font=f,fill=fill,anchor=anchor); return
    # draw on temp, squeeze horizontally
    bb=f.getbbox(t,anchor="ls"); w=int(bb[2]-bb[0]+abs(track)*len(t)+20); h=int(bb[3]-bb[1]+20)
    tmp=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(tmp); x=10-bb[0]
    for i,ch in enumerate(t):
        d.text((x,10-bb[1]),ch,font=f,fill=fill,anchor="ls"); x+=f.getlength(ch)+track
    nw=int(w*sx); tmp=tmp.resize((nw,h),Image.LANCZOS)
    X,Y=xy
    if anchor[0]=="m": X-=nw/2
    elif anchor[0]=="r": X-=nw
    img.alpha_composite(tmp,(int(X),int(Y-(10-bb[1]))))
def shadow(img,op=0.35,blur=8,dy=3):
    a=np.array(img)[:,:,3]
    sh=Image.fromarray((a*op).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
    s=Image.new("RGBA",(W,H),(0,0,0,0)); s.putalpha(sh); s=s.transform((W,H),Image.AFFINE,(1,0,0,0,1,-dy))
    return Image.alpha_composite(s,img)
def render(base,out,frame_fn):
    dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",base],capture_output=True,text=True).stdout)
    enc=subprocess.Popen(["ffmpeg","-v","error","-y","-i",base,"-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r","30","-i","-",
        "-filter_complex","[0:v][1:v]overlay=0:0:format=auto[v]","-map","[v]","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",
        "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-movflags","+faststart",out],stdin=subprocess.PIPE)
    cache={}; blank=canvas().tobytes()
    for fr in range(int(dur*FPS)):
        t=fr/FPS; k,fn=frame_fn(t)
        if k is None: enc.stdin.write(blank); continue
        if k not in cache:
            if len(cache)>40: cache.clear()
            cache[k]=fn().tobytes()
        enc.stdin.write(cache[k])
    enc.stdin.close(); enc.wait()

# ---------- Style 1: A Small Glimpse
def glimpse(top="a small",big="glimpse",bottom="of today"):
    def draw():
        im=canvas(); cy=880
        fb=font(F+"GreatVibes-Regular.ttf",250)
        bw=fb.getlength(big); x0=(W-bw)/2
        text(im,(W/2,cy),big,fb,WHITE,"ms")
        fs=font(F+"Inter-Medium.otf",34)
        text(im,(x0+40,cy-150),top,fs,WHITE,"ls")
        text(im,(x0+bw-30,cy+40),bottom,fs,WHITE,"rs")
        return shadow(im,0.3,10,2)
    return lambda t: ("g",draw)

# ---------- Style 5: Day In My Life (typed word by word, intro only)
def dayinmylife(lines=("day","in my","life"),sub="MINI VLOG",end=3.0):
    words=[(li,w) for li,l in enumerate(lines) for w in l.split()]
    def draw(n):
        im=canvas(); f=font(F+"Poppins-ExtraBold.ttf",150); x=150; y=760; lh=128
        shown={}
        for li,w in words[:n]: shown.setdefault(li,[]).append(w)
        for li,ws in shown.items(): text(im,(x,y+li*lh)," ".join(ws),f,WHITE,"ls",track=-6)
        if n>=len(words): text(im,(x+6,y+(len(lines)-1)*lh+70),sub,font(F+"Inter-SemiBold.otf",40),WHITE,"ls",track=2)
        return shadow(im,0.35,10,3)
    def fn(t):
        if t>=end: return (None,None)
        n=min(len(words),int(t/0.28)+1)
        if t<0.15: return (None,None)
        return (("d",n),lambda: draw(n))
    return fn

# ---------- Style 9: A Day In My Life (pink serif caps + white script)
def adayin(big="A DAY IN",script="My Life",sub=("Daily dose","of happiness"),pink=PINK):
    def draw():
        im=canvas(); cy=880
        fb=font(F+"BodoniModa-VF.ttf",230,axes=[800,11])
        text(im,(W/2,cy),big,fb,pink+(255,),"ms",sx=0.7,track=-6)
        fs=font(F+"PinyonScript-Regular.ttf",120)
        text(im,(W/2+200,cy+80),script,fs,WHITE,"rs")
        fsub=font(F+"CormorantGaramond-VF.ttf",36,axes=[500])
        text(im,(W/2-330,cy+55),sub[0],fsub,WHITE,"ls"); text(im,(W/2-330,cy+95),sub[1],fsub,WHITE,"ls")
        return shadow(im,0.28,10,2)
    return lambda t: ("a",draw)

def star(d,cx,cy,r,fill):
    pts=[]
    import math
    for i in range(8):
        a=math.pi/4*i; rr=r if i%2==0 else r*0.28
        pts.append((cx+rr*math.cos(a-math.pi/2),cy+rr*math.sin(a-math.pi/2)))
    d.polygon(pts,fill=fill)
def typed(seq,t,start,rate):
    n=int((t-start)/rate)+1 if t>=start else 0
    return max(0,min(len(seq),n))

def weekenddiaries(a="weekend",b="diaries",pink=PINK):
    def draw():
        im=canvas(); cy=900
        fa=font(F+"Nunito-900.ttf",160); fb=font(F+"PlayfairDisplay-BoldItalic.ttf",150)
        text(im,(W/2,cy-40),a,fa,pink+(255,),"ms",track=-4)
        text(im,(W/2+30,cy+90),b,fb,CREAM+(255,),"ms")
        d=ImageDraw.Draw(im); wa=fa.getlength(a)
        star(d,W/2+wa/2+30,cy-130,18,(255,255,255,235)); star(d,W/2-wa/2-10,cy+70,12,(255,255,255,220)); star(d,W/2+fb.getlength(b)/2+60,cy+40,9,(255,255,255,210))
        return shadow(im,0.3,9,2)
    return lambda t:("wd",draw)

def dailyvlog(small="Daily",big="Vlog",sub="a day with me",pink=PINK):
    def draw():
        im=canvas(); cy=900
        fs=font(F+"CormorantGaramond-VF.ttf",58,axes=[500]); fb=font(F+"GreatVibes-Regular.ttf",270)
        text(im,(W/2-150,cy-140),small,fs,WHITE,"ls")
        text(im,(W/2,cy),big,fb,pink+(255,),"ms")
        text(im,(W/2+40,cy+90),sub,font(F+"CormorantGaramond-VF.ttf",50,axes=[500]),WHITE,"ls")
        return shadow(im,0.35,10,2)
    return lambda t:("dv",draw)

def minivlog(label="mini vlog"):
    def draw():
        im=canvas(); text(im,(W/2,H/2),label,font(F+"Inter-Medium.otf",44),WHITE,"ms"); return shadow(im,0.4,6,2)
    return lambda t:("mv",draw)

def weekend_glow(top="a mini vlog",l1="week",l2="end",sub="weekend so far so good",end=3.6):
    def draw(p):
        im=canvas(); cy=860; f=font(F+"Poppins-ExtraBold.ttf",230)
        text(im,(W/2,cy-70),top,font(F+"Inter-SemiBold.otf",40),WHITE,"ms")
        text(im,(W/2,cy+120),l1,f,WHITE,"ms",track=-10); text(im,(W/2,cy+300),l2,f,WHITE,"ms",track=-10)
        text(im,(W/2,cy+380),sub.upper(),font(F+"Inter-SemiBold.otf",30),WHITE,"ms",track=3)
        a=np.array(im)[:,:,3]
        glow=Image.fromarray(a).filter(ImageFilter.GaussianBlur(22))
        g=Image.new("RGBA",(W,H),(255,240,225,0)); g.putalpha(Image.fromarray((np.array(glow)*0.7).astype(np.uint8)))
        out=Image.alpha_composite(g,im)
        if p<1:
            out=out.filter(ImageFilter.GaussianBlur(int((1-p)*18)))
            al=np.array(out); al[:,:,3]=(al[:,:,3]*p).astype(np.uint8); out=Image.fromarray(al)
        return out
    def fn(t):
        if t>=end: return (None,None)
        p=min(1,t/0.6); k=round(p*10)
        if t>end-0.3: k=("o",)
        return (("wg",k),lambda: draw(min(1,k/10) if isinstance(k,int) else 1))
    return fn

def travel(l1="mini vlog",l2="FLORIDA",sub="travel vlog",name="YOUR NAME",pink=PINK,end=3.5):
    def draw():
        im=canvas(); cy=860
        text(im,(W/2,cy),l1,font(F+"Poppins-ExtraBold.ttf",120),WHITE,"ms",track=-4)
        text(im,(W/2,cy+125),l2,font(F+"ArchivoBlack-Regular.ttf",125),WHITE,"ms",track=-2)
        fs=font(F+"Inter-Medium.otf",32); sw=fs.getlength(sub+"  |  ")
        tw=sw+fs.getlength(name); x=W/2-tw/2
        text(im,(x,cy+190),sub+"  |  ",fs,WHITE,"ls"); text(im,(x+sw,cy+190),name,fs,pink+(255,),"ls")
        return shadow(im,0.4,10,3)
    return lambda t:(("tv",),draw) if 0.2<t<end else (None,None)

def scripttyped(l1="Weekend",l2="Diaries",sub="Just the little things."):
    full=l1+l2
    def draw(n,cur):
        im=canvas(); cy=880; f=font(F+"PinyonScript-Regular.ttf",175)
        a=l1[:n]; b=l2[:max(0,n-len(l1))]
        text(im,(W/2-60,cy),a,f,WHITE,"ms") if a else None
        if b: text(im,(W/2+60,cy+160),b,f,WHITE,"ms")
        if n>=len(full): text(im,(W/2+60,cy+225),sub,font(F+"Inter-Medium.otf",34),WHITE,"ms")
        if cur:
            d=ImageDraw.Draw(im)
            if b: x=W/2+60+f.getlength(l2)/2*(len(b)/len(l2))*2-f.getlength(l2)/2; y=cy+160
            else: x=W/2-60-f.getlength(l1)/2+f.getlength(a); y=cy
            d.rectangle([x+8,y-120,x+12,y+20],fill=(255,255,255,230))
        return shadow(im,0.3,10,2)
    def fn(t):
        n=typed(full,t,0.2,0.11); cur=n<len(full) or int(t*2.5)%2==0
        if t>3.4: cur=False
        if n==0: return (None,None)
        return (("st",n,cur),lambda: draw(n,cur))
    return fn

def recap(small="recap of today",big="Day In The Life",sub="the little moments",end=3.6):
    def draw(n,cur):
        im=canvas(); cy=880; f=font(F+"PlayfairDisplay-VF.ttf",112)
        text(im,(W/2,cy-110),small,font(F+"Inter-Medium.otf",36),WHITE,"ms")
        s=big[:n]; x0=W/2-f.getlength(big)/2
        text(im,(x0,cy),s,f,WHITE,"ls",sx=0.9)
        if n>=len(big): text(im,(W/2,cy+70),sub,font(F+"Inter-SemiBold.otf",44),WHITE,"ms")
        if cur:
            x=x0+f.getlength(s)*0.9; ImageDraw.Draw(im).rectangle([x+8,cy-95,x+12,cy+18],fill=(255,255,255,230))
        return shadow(im,0.35,10,2)
    def fn(t):
        if t>=end: return (None,None)
        n=typed(big,t,0.3,0.07); cur=n<len(big) or int(t*2.5)%2==0
        return (("rc",n,cur),lambda: draw(n,cur))
    return fn

def morning(l1="morning vlog",l2="7.00 - 9.30",end=3.2):
    full=l1+"\n"+l2
    def draw(n):
        im=canvas(); f=font(F+"Inter-Medium.otf",54); s=full[:n].split("\n")
        text(im,(W/2,H/2-20),s[0],f,WHITE,"ms")
        if len(s)>1: text(im,(W/2,H/2+50),s[1],f,WHITE,"ms")
        return shadow(im,0.4,8,2)
    def fn(t):
        if t>=end: return (None,None)
        n=typed(full,t,0.15,0.07)
        return (None,None) if n==0 else (("mo",n),lambda: draw(n))
    return fn


def hx(h): h=h.lstrip("#"); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def make(style,tx,col):
    g=lambda i,d: tx[i] if i<len(tx) and str(tx[i]).strip() else d
    if style=="glimpse": return glimpse(g(0,"a small"),g(1,"glimpse"),g(2,"of today"))
    if style=="dayinmylife": return dayinmylife((g(0,"day"),g(1,"in my"),g(2,"life")),g(3,"MINI VLOG"))
    if style=="adayin":
        s=g(2,"Daily dose of happiness").split(); k=max(1,len(s)//2)
        return adayin(g(0,"A DAY IN"),g(1,"My Life"),(" ".join(s[:k])," ".join(s[k:])),pink=col)
    if style=="weekenddiaries": return weekenddiaries(g(0,"weekend"),g(1,"diaries"),pink=col)
    if style=="dailyvlog": return dailyvlog(g(0,"Daily"),g(1,"Vlog"),g(2,"a day with me"),pink=col)
    if style=="minivlog": return minivlog(g(0,"mini vlog"))
    if style=="weekendglow": return weekend_glow(g(0,"a mini vlog"),g(1,"week"),g(2,"end"),g(3,"weekend so far so good"))
    if style=="travel": return travel(g(0,"mini vlog"),g(1,"FLORIDA"),g(2,"travel vlog"),g(3,"YOUR NAME"),pink=col)
    if style=="scriptdiaries": return scripttyped(g(0,"Weekend"),g(1,"Diaries"),g(2,"Just the little things."))
    if style=="recap": return recap(g(0,"recap of today"),g(1,"Day In The Life"),g(2,"the little moments"))
    if style=="morning": return morning(g(0,"morning vlog"),g(1,"7.00 - 9.30"))
    raise SystemExit("unknown style "+style)
def clip_seg(src,ss,dur,out):
    pre=(sdr_vf(src) or "").rstrip(",")
    vf=(pre+"," if pre else "")+"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{ss:.3f}","-i",src,"-t",f"{dur:.3f}","-an","-vf",vf,"-c:v","libx264","-preset","medium","-crf","14",*TAGS,out],check=True)
def main():
    work=os.path.abspath(sys.argv[1]); C=json.load(open(os.path.join(work,"vlog.json")))
    style=C["style"]; col=hx(C.get("color","#E796B4")); ex=set(C.get("extras",[]))
    seg=0.85 if style=="minivlog" else 1.15
    clips=C["clips"]; tmp=os.path.join(work,"_vlog"); os.makedirs(tmp,exist_ok=True); parts=[]; marks=[]
    if "Montage intro" in ex:   # 6 quick flashes of the day's best moments
        for j,c in enumerate(clips[:: max(1,len(clips)//6)][:6]):
            p=os.path.join(tmp,f"m{j}.mp4"); clip_seg(os.path.join(work,c["file"]),c.get("start",0)+c.get("dur",seg)/2,0.25,p); parts.append(p)
    t=0.25*len(parts)
    for j,c in enumerate(clips):
        d=float(c.get("dur",seg)); p=os.path.join(tmp,f"c{j}.mp4"); clip_seg(os.path.join(work,c["file"]),float(c.get("start",0)),d,p); parts.append(p)
        marks.append((t,t+d,c.get("label",""))); t+=d
    lst=os.path.join(tmp,"list.txt"); open(lst,"w").write("".join(f"file '{p}'\n" for p in parts))
    base=os.path.join(tmp,"base.mp4")
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",lst,"-c","copy",base],check=True)
    title=make(style,C.get("text",[]),col); intro=0.25*(len(parts)-len(clips))
    rng=np.random.default_rng(7); grain=[(rng.normal(0,1,(H//2,W//2))) for _ in range(4)]
    def frame(tt):
        k,fn=title(tt-intro) if tt>=intro else (None,None)
        keys=[k]; layers=[]
        if fn: layers.append(fn)
        cut=min((abs(tt-a) for a,_,_ in marks[1:]),default=9)
        if "Flash cut" in ex and cut<0.08: keys.append(("fl",round(cut,2))); layers.append(lambda c=cut: Image.new("RGBA",(W,H),(255,255,255,int(150*(1-c/0.08)))))
        if "Light flicker" in ex and (int(tt*30)%41) in (0,1): keys.append(("lf",int(tt*30)%41)); layers.append(lambda: Image.new("RGBA",(W,H),(255,244,230,34)))
        if "Time stamps" in ex:
            for a,b,lab in marks:
                if lab and a<=tt<b: keys.append(("ts",lab)); layers.append(lambda lab=lab: shadow(_ts(lab),0.4,6,2))
        if "Film grain" in ex:
            gi=int(tt*12)%4; keys.append(("gr",gi)); layers.append(lambda gi=gi: _grain(grain[gi]))
        if not layers: return (None,None)
        def comp():
            im=canvas()
            for L in layers: im=Image.alpha_composite(im,L())
            return im
        return (tuple(keys),comp)
    out=os.path.join(work,"out"); os.makedirs(out,exist_ok=True); dst=os.path.join(out,C.get("name","vlog")+".mp4")
    render(base,dst,frame); print("ok",dst)
def _ts(lab):
    im=canvas(); text(im,(70,H-170),lab,font(F+"Inter-Medium.otf",40),WHITE,"ls"); return im
def _grain(g):
    a=np.clip(128+g*40,0,255).astype(np.uint8); im=Image.fromarray(a).resize((W,H)).convert("RGBA"); arr=np.array(im); arr[:,:,3]=14; return Image.fromarray(arr)
if __name__=="__main__": main()
