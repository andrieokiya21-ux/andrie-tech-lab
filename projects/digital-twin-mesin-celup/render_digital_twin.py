from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os, subprocess, wave, struct

W,H=720,1280
FPS=30
DUR=24
OUT=os.path.expanduser('~/workspace/your_files/lab-teknologi/digital-twin-mesin-celup')
os.makedirs(OUT,exist_ok=True)
B='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
R='/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
def font(s,b=True): return ImageFont.truetype(B if b else R,s)
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=clamp(x); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
def mix(c1,c2,t): return tuple(int(lerp(a,b,t)) for a,b in zip(c1,c2))
def rr(d,box,r,fill=None,outline=None,width=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def text(d,xy,s,f,fill=(255,255,255),anchor='mm',spacing=6): d.multiline_text(xy,s,font=f,fill=fill,anchor=anchor,align='center',spacing=spacing)
def wrap(s,n):
    words=s.split(); lines=[]; cur=''
    for w in words:
        if len(cur+' '+w)>n: lines.append(cur); cur=w
        else: cur=(cur+' '+w).strip()
    if cur: lines.append(cur)
    return '\n'.join(lines)

# background
base=Image.new('RGB',(W,H))
px=base.load()
for y in range(H):
    for x in range(W):
        t=y/H; glow=max(0,1-math.hypot(x-360,y-520)/760)
        px[x,y]=mix(mix((5,17,38),(8,42,72),t),(12,83,110),glow*.45)

def draw_machine(d,cx,cy,s,t,fabric,digital=False,alert=0):
    # shadow / platform
    d.ellipse([cx-190*s,cy+178*s,cx+190*s,cy+225*s],fill=(3,12,28))
    rr(d,[cx-185*s,cy+165*s,cx+185*s,cy+190*s],12*s,fill=(20,55,82),outline=(70,180,220) if digital else (120,150,175),width=max(2,int(3*s)))
    # vessel body horizontal capsule
    body=[cx-175*s,cy-105*s,cx+175*s,cy+165*s]
    rr(d,body,92*s,fill=(14,54,82) if digital else (35,72,96),outline=(80,225,255) if digital else (190,215,230),width=max(3,int(5*s)))
    # liquid
    level=cy+20*s+math.sin(t*2)*4*s
    d.rounded_rectangle([cx-158*s,level,cx+158*s,cy+148*s],radius=70*s,fill=(10,105,145) if digital else (12,88,128))
    # waves
    pts=[]
    for i in range(41):
        x=cx-150*s+i*7.5*s; y=level+math.sin(i*.55+t*5)*5*s; pts.append((x,y))
    d.line(pts,fill=(100,225,255),width=max(2,int(4*s)))
    # fabric rope loops
    for k in range(3):
        off=k*42*s
        pts=[]
        for i in range(81):
            a=i/80*math.tau
            x=cx+math.cos(a)*(118-k*13)*s
            y=cy+48*s+math.sin(a)*(72-k*8)*s+math.sin(a*3+t*4+k)*4*s
            pts.append((x,y))
        d.line(pts+[pts[0]],fill=fabric,width=max(5,int(13*s)),joint='curve')
        # moving highlights
        for j in range(5):
            a=(t*.55+j/5+k*.13)%1*math.tau
            x=cx+math.cos(a)*(118-k*13)*s; y=cy+48*s+math.sin(a)*(72-k*8)*s
            d.ellipse([x-7*s,y-7*s,x+7*s,y+7*s],fill=(255,255,255))
    # top nozzle / reel
    rr(d,[cx-58*s,cy-145*s,cx+58*s,cy-92*s],18*s,fill=(22,78,108),outline=(160,220,245),width=max(2,int(4*s)))
    d.ellipse([cx-34*s,cy-137*s,cx+34*s,cy-69*s],fill=(12,35,58),outline=(255,199,82),width=max(3,int(6*s)))
    for a in [t*2,t*2+2.1,t*2+4.2]:
        d.line([cx,cy-103*s,cx+math.cos(a)*29*s,cy-103*s+math.sin(a)*29*s],fill=(255,199,82),width=max(2,int(5*s)))
    # pipes
    d.line([cx+145*s,cy-72*s,cx+205*s,cy-72*s,cx+205*s,cy+130*s],fill=(110,190,220),width=max(4,int(10*s)),joint='curve')
    d.line([cx-145*s,cy+105*s,cx-205*s,cy+105*s,cx-205*s,cy-35*s],fill=(80,150,190),width=max(4,int(9*s)),joint='curve')
    # sensor dots
    sensors=[(-130,-62),(132,-28),(112,118),(-118,118)]
    for i,(sx,sy) in enumerate(sensors):
        pulse=.5+.5*math.sin(t*5+i*1.7)
        col=(255,92,92) if alert and i==1 else mix((50,220,255),(255,220,110),pulse)
        x,y=cx+sx*s,cy+sy*s
        d.ellipse([x-15*s,y-15*s,x+15*s,y+15*s],outline=col,width=max(2,int(3*s)))
        d.ellipse([x-6*s,y-6*s,x+6*s,y+6*s],fill=col)
    if digital:
        for i in range(5):
            y=cy-82*s+i*52*s
            d.line([cx-160*s,y,cx+160*s,y],fill=(45,145,190),width=1)
        for i in range(7):
            x=cx-150*s+i*50*s
            d.line([x,cy-92*s,x,cy+150*s],fill=(35,120,165),width=1)

def caption(d,s,sub=''):
    rr(d,[42,1012,678,1188],28,fill=(4,20,42),outline=(55,145,190),width=2)
    text(d,(360,1068),wrap(s,31),font(34),fill=(255,255,255))
    if sub: text(d,(360,1148),sub,font(21,False),fill=(160,215,240))

def dashboard(d,t,alert=0):
    rr(d,[54,742,666,982],28,fill=(6,28,54),outline=(65,175,225),width=3)
    text(d,(360,778),'DIGITAL TWIN • LIVE SIMULASI',font(24),fill=(120,225,255))
    # temp graph
    rr(d,[82,812,408,946],18,fill=(8,38,68),outline=(45,110,155),width=2)
    text(d,(245,838),'GRAFIK PROSES',font(19),fill=(190,225,245))
    pts=[]
    for i in range(41):
        x=104+i*7; p=i/40
        y=922-72*ease(min(1,p*1.25)) + (18*math.sin(p*18) if alert and p>.62 else 4*math.sin(p*12+t*2))
        pts.append((x,y))
    d.line(pts,fill=(255,92,92) if alert else (80,235,190),width=5,joint='curve')
    # metrics
    labels=[('SENSOR','AKTIF'),('KAIN','BERPUTAR'),('RISIKO','TINGGI' if alert else 'RENDAH')]
    for i,(a,b) in enumerate(labels):
        y=818+i*48
        text(d,(455,y),a,font(18),fill=(150,200,230),anchor='lm')
        col=(255,105,105) if alert and i==2 else (110,240,195)
        text(d,(640,y),b,font(20),fill=col,anchor='rm')

frames=[]
for n in range(FPS*DUR):
    t=n/FPS
    im=base.copy(); d=ImageDraw.Draw(im,'RGBA')
    # particles/grid
    for i in range(36):
        x=(i*97+t*(12+i%5*4))%W; y=(i*61+t*18)%H
        d.ellipse([x,y,x+3,y+3],fill=(90,200,240,90))
    # header
    text(d,(360,62),'LAB TEKNOLOGI ANDRIE',font(24),fill=(255,205,95))
    text(d,(360,112),'DIGITAL TWIN',font(54),fill=(255,255,255))
    text(d,(360,162),'MESIN CELUP',font(42),fill=(105,225,255))
    fabric=mix((238,226,198),(22,145,170),ease(clamp((t-5)/9)))
    alert=1 if 12<=t<17 else 0
    if t<3:
        p=ease(t/3)
        draw_machine(d,360,500,.92,t,fabric,False)
        # twin outline emerging
        if p>.35:
            rr(d,[92,300,628,690],42,outline=(80,230,255),width=4)
            text(d,(360,278),'KEMBARAN DIGITALNYA MUNCUL',font(25),fill=(130,235,255))
        caption(d,'Mesin celup punya kembaran digital','Simulasi edukasi • bukan data produksi')
    elif t<7:
        p=ease((t-3)/4)
        draw_machine(d,lerp(360,205,p),500,lerp(.92,.60,p),t,fabric,False)
        if p>.25: draw_machine(d,lerp(360,515,p),500,lerp(.92,.60,p),t,fabric,True)
        text(d,(205,250),'MESIN NYATA',font(24),fill=(255,255,255))
        text(d,(515,250),'DIGITAL TWIN',font(24),fill=(110,230,255))
        # data arrows
        for i in range(4):
            y=405+i*62; x=350+((t*90+i*35)%55)
            d.line([345,y,392,y],fill=(255,205,95),width=4)
            d.polygon([(392,y),(378,y-8),(378,y+8)],fill=(255,205,95))
            d.ellipse([x-5,y-5,x+5,y+5],fill=(255,255,255))
        caption(d,'Sensor mengirim data ke kembarannya','Suhu • waktu • aliran • kondisi kain')
    elif t<12:
        draw_machine(d,360,455,.78,t,fabric,True)
        dashboard(d,t,0)
        caption(d,'Proses bisa dilihat sebelum masalah terjadi','Grafik bergerak mengikuti simulasi')
    elif t<17:
        draw_machine(d,360,455,.78,t,fabric,True,alert=1)
        dashboard(d,t,1)
        # alert badge
        pulse=.5+.5*math.sin(t*8)
        rr(d,[150,238,570,304],24,fill=mix((120,25,35),(190,45,55),pulse),outline=(255,150,150),width=3)
        text(d,(360,271),'RISIKO WARNA TIDAK RATA',font(27),fill=(255,255,255))
        caption(d,'Twin memprediksi risiko lebih awal','Operator bisa memeriksa sebelum kain bermasalah')
    elif t<21:
        draw_machine(d,360,455,.78,t,fabric,True)
        dashboard(d,t,0)
        # check
        d.ellipse([300,228,420,348],fill=(20,170,120),outline=(170,255,220),width=5)
        d.line([330,290,355,318,398,258],fill=(255,255,255),width=13,joint='curve')
        caption(d,'Keputusan lebih cepat, proses lebih terkendali','Manusia tetap memegang kendali')
    else:
        p=ease((t-21)/3)
        draw_machine(d,360,470,.72,t,fabric,True)
        rr(d,[62,742,658,968],30,fill=(5,27,52),outline=(255,205,95),width=3)
        text(d,(360,800),'Membangun sistem.',font(40),fill=(255,255,255))
        text(d,(360,858),'Menciptakan karya.',font(40),fill=(255,205,95))
        text(d,(360,922),'LAB TEKNOLOGI ANDRIE OKIYA',font(23),fill=(150,220,250))
        caption(d,'Ini baru awalnya','Digital twin • AI vision • teknologi tekstil')
    # progress
    rr(d,[54,1228,666,1242],7,fill=(25,65,95))
    rr(d,[54,1228,68+598*t/DUR,1242],3,fill=(255,205,95))
    frames.append(im)

# audio: gentle tech arpeggio + pad
sr=44100; total=sr*DUR
notes=[261.63,329.63,392,523.25,392,329.63]
with wave.open(os.path.join(OUT,'audio.wav'),'wb') as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
    buf=bytearray()
    for i in range(total):
        tt=i/sr
        env=min(1,tt/1.2,(DUR-tt)/1.5)
        pad=.10*math.sin(2*math.pi*130.81*tt)+.07*math.sin(2*math.pi*196*tt)
        idx=int(tt*2)%len(notes); local=(tt*2)%1
        arp=.16*math.exp(-local*3)*math.sin(2*math.pi*notes[idx]*tt)
        bass=.08*math.sin(2*math.pi*65.41*tt) if int(tt)%2==0 else 0
        v=max(-.85,min(.85,(pad+arp+bass)*env))
        buf += struct.pack('<hh',int(v*32767),int(v*32767))
    wf.writeframes(buf)

silent=os.path.join(OUT,'silent.mp4')
cmd=['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-profile:v','main','-pix_fmt','yuv420p','-crf','20','-preset','medium',silent]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for im in frames: proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()
final=os.path.join(OUT,'animasi-digital-twin-mesin-celup.mp4')
subprocess.run(['ffmpeg','-y','-i',silent,'-i',os.path.join(OUT,'audio.wav'),'-c:v','copy','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',final],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for sec in [1,5,9,14,19,22]:
    frames[sec*FPS].save(os.path.join(OUT,f'frame-{sec:02d}.jpg'),quality=92)
print(final)
