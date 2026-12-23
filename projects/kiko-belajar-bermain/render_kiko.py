from PIL import Image,ImageDraw,ImageFont
import math,os,subprocess,wave,struct
W,H,FPS,DUR=720,1280,30,32
OUT=os.path.expanduser('~/workspace/your_files/lab-teknologi/konten-anak-kiko');os.makedirs(OUT,exist_ok=True)
B='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf';R='/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
def F(s,b=True):return ImageFont.truetype(B if b else R,s)
def clamp(x):return max(0,min(1,x))
def ease(x):x=clamp(x);return x*x*(3-2*x)
def lerp(a,b,t):return a+(b-a)*t
def mix(a,b,t):return tuple(int(lerp(x,y,t)) for x,y in zip(a,b))
def rr(d,b,r,**kw):d.rounded_rectangle(b,radius=r,**kw)
def txt(d,p,s,f,fill=(45,55,90),anchor='mm'):d.multiline_text(p,s,font=f,fill=fill,anchor=anchor,align='center',spacing=5)
def star(d,cx,cy,r,fill):
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rad=r if i%2==0 else r*.45;pts.append((cx+math.cos(a)*rad,cy+math.sin(a)*rad))
    d.polygon(pts,fill=fill)
def cloud(d,x,y,s=1):
    for dx,dy,r in [(-55,15,42),(0,-12,58),(58,16,45),(0,25,55)]:d.ellipse([x+(dx-r)*s,y+(dy-r)*s,x+(dx+r)*s,y+(dy+r)*s],fill=(255,255,255))
def bunny(d,x,y,s,t,wave=False,jump=0):
    y-=abs(math.sin(t*4))*jump
    # ears
    sway=math.sin(t*3)*8*s
    for side in [-1,1]:
        ex=x+side*48*s+sway*side
        d.ellipse([ex-30*s,y-245*s,ex+30*s,y-95*s],fill=(255,255,255),outline=(225,190,205),width=max(2,int(4*s)))
        d.ellipse([ex-15*s,y-220*s,ex+15*s,y-120*s],fill=(255,183,213))
    # feet/body/head
    d.ellipse([x-88*s,y+118*s,x-8*s,y+165*s],fill=(255,255,255),outline=(225,190,205),width=max(2,int(4*s)))
    d.ellipse([x+8*s,y+118*s,x+88*s,y+165*s],fill=(255,255,255),outline=(225,190,205),width=max(2,int(4*s)))
    d.ellipse([x-82*s,y-10*s,x+82*s,y+145*s],fill=(255,250,252),outline=(225,190,205),width=max(2,int(4*s)))
    d.ellipse([x-48*s,y+45*s,x+48*s,y+132*s],fill=(255,226,238))
    # arms
    if wave:
        a=-.8+math.sin(t*8)*.35
        d.line([x+68*s,y+45*s,x+(68+math.cos(a)*75)*s,y+(45+math.sin(a)*75)*s],fill=(255,255,255),width=max(8,int(28*s)))
        d.ellipse([x+(125+math.cos(a)*20)*s,y+(-35+math.sin(a)*20)*s,x+(165+math.cos(a)*20)*s,y+(5+math.sin(a)*20)*s],fill=(255,255,255),outline=(225,190,205),width=3)
    else:d.line([x+68*s,y+45*s,x+125*s,y+95*s],fill=(255,255,255),width=max(8,int(28*s)))
    d.line([x-68*s,y+45*s,x-125*s,y+95*s],fill=(255,255,255),width=max(8,int(28*s)))
    d.ellipse([x-105*s,y-145*s,x+105*s,y+45*s],fill=(255,255,255),outline=(225,190,205),width=max(2,int(4*s)))
    # bow
    bx,by=x+72*s,y-132*s
    d.polygon([(bx,by),(bx-48*s,by-28*s),(bx-48*s,by+28*s)],fill=(255,92,145));d.polygon([(bx,by),(bx+48*s,by-28*s),(bx+48*s,by+28*s)],fill=(255,92,145));d.ellipse([bx-16*s,by-16*s,bx+16*s,by+16*s],fill=(255,190,70))
    # face blink
    blink=1 if (t%3.2)<.12 else 0
    for side in [-1,1]:
        ex=x+side*42*s
        if blink:d.line([ex-16*s,y-55*s,ex+16*s,y-55*s],fill=(45,45,70),width=max(3,int(6*s)))
        else:
            d.ellipse([ex-17*s,y-78*s,ex+17*s,y-34*s],fill=(45,45,70));d.ellipse([ex-6*s,y-72*s,ex+5*s,y-58*s],fill=(255,255,255))
        d.ellipse([x+side*78*s-24*s,y-38*s,x+side*78*s+24*s,y-8*s],fill=(255,190,205))
    d.polygon([(x-11*s,y-38*s),(x+11*s,y-38*s),(x,y-24*s)],fill=(255,105,150))
    d.arc([x-38*s,y-42*s,x+2*s,y-2*s],15,145,fill=(120,70,90),width=max(3,int(5*s)));d.arc([x-2*s,y-42*s,x+38*s,y-2*s],35,165,fill=(120,70,90),width=max(3,int(5*s)))
def bird(d,x,y,s,t):
    flap=math.sin(t*10)*18*s
    d.ellipse([x-58*s,y-38*s,x+58*s,y+48*s],fill=(80,190,255),outline=(45,130,190),width=max(2,int(4*s)))
    d.ellipse([x+22*s,y-72*s,x+92*s,y-8*s],fill=(120,215,255),outline=(45,130,190),width=max(2,int(4*s)))
    d.polygon([(x+86*s,y-42*s),(x+125*s,y-30*s),(x+86*s,y-18*s)],fill=(255,170,55))
    d.ellipse([x+52*s,y-55*s,x+70*s,y-37*s],fill=(40,45,70));d.ellipse([x+57*s,y-52*s,x+64*s,y-45*s],fill=(255,255,255))
    d.polygon([(x-10*s,y-5*s),(x-82*s,y-38*s-flap),(x-70*s,y+28*s)],fill=(45,145,220))
    d.polygon([(x-52*s,y+18*s),(x-105*s,y+5*s),(x-92*s,y+48*s)],fill=(45,145,220))
    d.ellipse([x-25*s,y+5*s,x+42*s,y+45*s],fill=(225,248,255))
def caption(d,s):
    rr(d,[42,1015,678,1185],34,fill=(255,255,255),outline=(255,190,80),width=5)
    txt(d,(360,1100),s,F(37),fill=(55,65,105))
def bg(d,t):
    for i in range(28):
        x=(i*83+t*15)%W;y=90+(i*47)%620
        star(d,x,y,7+(i%3)*3,(255,225,120))
    cloud(d,105+math.sin(t*.5)*18,190,.75);cloud(d,610+math.cos(t*.4)*15,275,.62);cloud(d,360,105,.55)
    d.ellipse([-180,850,900,1420],fill=(105,205,125))
    d.ellipse([-260,940,520,1420],fill=(80,190,110));d.ellipse([250,930,980,1420],fill=(125,218,140))
    for i in range(26):
        x=(i*61)%W;y=940+(i*37)%250
        d.line([x,y,x+5,y-28],fill=(45,155,85),width=4)
        if i%3==0:
            for a in range(5):d.ellipse([x+math.cos(a*1.256)*13-10,y-38+math.sin(a*1.256)*13-10,x+math.cos(a*1.256)*13+10,y-38+math.sin(a*1.256)*13+10],fill=[(255,120,165),(255,205,80),(170,140,255)][i%3])
            d.ellipse([x-8,y-46,x+8,y-30],fill=(255,240,150))

frames=[]
for n in range(FPS*DUR):
    t=n/FPS;im=Image.new('RGB',(W,H),(155,225,255));d=ImageDraw.Draw(im,'RGBA')
    # sky gradient bands
    for y in range(0,900,8):d.rectangle([0,y,W,y+8],fill=mix((130,215,255),(225,250,255),y/900))
    # sun
    d.ellipse([545,55,675,185],fill=(255,220,85));d.ellipse([565,75,655,165],fill=(255,238,145))
    bg(d,t)
    txt(d,(360,62),'KIKO DAN BINTANG CERIA',F(34),fill=(70,80,140))
    if t<5:
        bunny(d,300,650,1.05,t,wave=True,jump=10);bird(d,535,520,.9,t)
        txt(d,(360,250),'Halo, teman-teman!',F(58),fill=(255,92,145))
        txt(d,(360,320),'Ayo belajar sambil bermain',F(36),fill=(70,95,150))
        caption(d,'Halo! Aku Kiko.\nAyo bermain dan belajar!')
    elif t<12:
        bunny(d,190,690,.82,t,jump=6)
        # tree and apples count
        d.rectangle([565,500,610,850],fill=(145,90,55));d.ellipse([430,250,745,590],fill=(65,180,95));d.ellipse([475,300,700,540],fill=(90,205,115))
        pos=[(500,360),(590,320),(660,390),(540,470),(645,500)]
        shown=min(5,max(1,int((t-5)/1.25)+1))
        for i,(x,y) in enumerate(pos):
            if i<shown:
                d.ellipse([x-34,y-30,x+34,y+38],fill=(255,75,90),outline=(190,45,65),width=4);d.line([x,y-28,x+8,y-52],fill=(110,70,40),width=6);d.ellipse([x+5,y-58,x+42,y-35],fill=(70,190,100))
                d.ellipse([x-22,y-58,x+22,y-14],fill=(255,255,255));txt(d,(x,y-36),str(i+1),F(30),fill=(255,75,90))
        txt(d,(360,235),'Ayo berhitung!',F(56),fill=(255,92,145))
        caption(d,'Satu, dua, tiga,\n empat, lima apel!')
    elif t<19:
        bunny(d,360,720,.9,t,jump=14)
        shapes=[('MERAH',(255,85,105)),('KUNING',(255,205,70)),('BIRU',(80,175,255)),('UNGU',(175,125,255))]
        for i,(name,col) in enumerate(shapes):
            p=ease((t-12-i*.8)/1.2);x=115+i*165;y=lerp(760,390,p)+math.sin(t*3+i)*12
            if p>0:
                d.line([360,650,x,y+105],fill=(90,90,120),width=3)
                if i==0:d.ellipse([x-58,y-72,x+58,y+72],fill=col)
                elif i==1:star(d,x,y,72,col)
                elif i==2:rr(d,[x-58,y-58,x+58,y+58],18,fill=col)
                else:d.polygon([(x,y-72),(x-66,y+58),(x+66,y+58)],fill=col)
                txt(d,(x,y+112),name,F(24),fill=(70,80,130))
        txt(d,(360,220),'Warna dan bentuk!',F(54),fill=(255,92,145))
        caption(d,'Merah, kuning, biru, ungu.\nWarna-warni ceria!')
    elif t<26:
        # puddle and stepping stones, bird crosses
        d.ellipse([95,850,625,985],fill=(95,195,255));d.ellipse([145,875,575,955],fill=(150,225,255))
        stones=[(170,900),(285,865),(405,900),(525,865)]
        cols=[(255,120,165),(255,205,80),(120,220,160),(175,140,255)]
        for (x,y),col in zip(stones,cols):d.ellipse([x-58,y-28,x+58,y+28],fill=col,outline=(255,255,255),width=5)
        p=ease((t-19)/6);bx=lerp(120,600,p);by=790-abs(math.sin(p*math.pi*4))*55
        bunny(d,185,650,.78,t,wave=True);bird(d,bx,by,.82,t)
        txt(d,(360,235),'Ayo menolong teman!',F(52),fill=(255,92,145))
        caption(d,'Pelan-pelan ya, Pio.\nKiko menemanimu!')
    else:
        bunny(d,285,680,1.0,t,wave=True,jump=24);bird(d,520,560,.95,t)
        for i in range(18):
            x=70+(i*37+t*45)%580;y=260+((i*53+t*70)%430);star(d,x,y,13,[(255,205,80),(255,120,165),(120,220,255)][i%3])
        txt(d,(360,235),'Hebat!',F(66),fill=(255,92,145))
        txt(d,(360,305),'Berani mencoba dan suka menolong',F(34),fill=(70,95,150))
        caption(d,'Sampai jumpa, teman-teman!\nTetap ceria dan baik hati!')
    rr(d,[54,1228,666,1242],7,fill=(255,255,255));rr(d,[54,1228,68+598*t/DUR,1242],3,fill=(255,120,165))
    frames.append(im)

# cheerful music
sr=44100;notes=[523.25,587.33,659.25,783.99,659.25,587.33,523.25,587.33]
with wave.open(os.path.join(OUT,'music.wav'),'wb') as wf:
    wf.setnchannels(2);wf.setsampwidth(2);wf.setframerate(sr);buf=bytearray()
    for i in range(sr*DUR):
        tt=i/sr;env=min(1,tt/1,(DUR-tt)/1.5);idx=int(tt*2)%len(notes);loc=(tt*2)%1
        v=.15*math.exp(-loc*2.5)*math.sin(2*math.pi*notes[idx]*tt)+.06*math.sin(2*math.pi*261.63*tt)+.04*math.sin(2*math.pi*392*tt)
        v=max(-.8,min(.8,v*env));buf+=struct.pack('<hh',int(v*32767),int(v*32767))
    wf.writeframes(buf)
silent=os.path.join(OUT,'silent.mp4')
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-profile:v','main','-pix_fmt','yuv420p','-crf','20','-preset','medium',silent],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for im in frames:proc.stdin.write(im.tobytes())
proc.stdin.close();proc.wait()
for sec in [2,8,15,22,29]:frames[sec*FPS].save(os.path.join(OUT,f'frame-{sec:02d}.jpg'),quality=92)
print(silent)
