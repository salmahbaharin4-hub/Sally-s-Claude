# Stiker LIVE Year End Sale (PNG lutsinar) + gambar contoh susunan skrin LIVE
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math
D=os.path.dirname(os.path.abspath(__file__)); F=D+'/fonts/'; C=D+'/cut/'
OUT=os.path.join(D,'../../live-stiker'); os.makedirs(OUT,exist_ok=True)
def font(n,s): return ImageFont.truetype(F+n,s)
CIN=lambda s:font('cinzel-latin-900-normal.ttf',s)
MON=lambda s:font('montserrat-latin-800-normal.ttf',s)
MONI=lambda s:font('montserrat-latin-700-italic.ttf',s)
GV=lambda s:font('great-vibes-latin-400-normal.ttf',s)
GOLD=[(255,240,180),(240,196,90),(190,135,40),(250,215,120)]
BROWN=(60,30,10)

def gold_fill(size):
    w,h=size; g=Image.new('RGBA',size)
    px=g.load()
    for y in range(h):
        t=y/max(1,h-1)
        seg=min(int(t*3),2); u=t*3-seg
        a,b=GOLD[seg],GOLD[seg+1]
        c=tuple(int(a[i]+(b[i]-a[i])*u) for i in range(3))
        for x in range(w): px[x,y]=c+(255,)
    return g

def gold_text(txt,fnt,stroke=6,shadow=True,fill=None):
    d=ImageDraw.Draw(Image.new('L',(1,1)))
    l,t,r,b=d.textbbox((0,0),txt,font=fnt,stroke_width=stroke)
    w,h=r-l+20,b-t+20
    m=Image.new('L',(w,h)); ImageDraw.Draw(m).text((10-l,10-t),txt,font=fnt,fill=255)
    ms=Image.new('L',(w,h)); ImageDraw.Draw(ms).text((10-l,10-t),txt,font=fnt,fill=255,stroke_width=stroke,stroke_fill=255)
    im=Image.new('RGBA',(w+12,h+12))
    if shadow:
        sh=Image.new('RGBA',(w,h),(20,8,0,170)); im.paste(sh,(8,8),ms.filter(ImageFilter.GaussianBlur(4)))
    im.paste(Image.new('RGBA',(w,h),BROWN+(255,)),(0,0),ms)
    im.paste(fill if fill else gold_fill((w,h)),(0,0),m) if not isinstance(fill,tuple) else im.paste(Image.new('RGBA',(w,h),fill+(255,)),(0,0),m)
    return im.crop(im.getbbox())

def stack(items,gap=6,align='c'):
    W=max(i.width for i in items); H=sum(i.height for i in items)+gap*(len(items)-1)
    im=Image.new('RGBA',(W,H)); y=0
    for i in items:
        x=(W-i.width)//2 if align=='c' else 0
        im.alpha_composite(i,(x,y)); y+=i.height+gap
    return im

def glow(im,r=18,col=(255,210,110),a=150):
    pad=r*2; big=Image.new('RGBA',(im.width+pad*2,im.height+pad*2))
    al=Image.new('L',big.size); al.paste(im.split()[3],(pad,pad))
    g=Image.new('RGBA',big.size,col+(0,)); g.putalpha(al.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,v*a//100)))
    big.alpha_composite(g); big.alpha_composite(im,(pad,pad)); return big

def prod(name,h):
    p=Image.open(C+name).convert('RGBA'); p=p.resize((int(p.width*h/p.height),h),Image.LANCZOS)
    # bayang lembut di bawah supaya nampak terapung
    sh=Image.new('RGBA',(p.width,int(h*0.18)));ImageDraw.Draw(sh).ellipse((p.width*0.15,0,p.width*0.85,sh.height),fill=(0,0,0,110))
    sh=sh.filter(ImageFilter.GaussianBlur(8))
    im=Image.new('RGBA',(p.width,h+sh.height+10)); im.alpha_composite(sh,(0,h-sh.height//3)); im.alpha_composite(p,(0,0))
    return im

def save(im,n): im.save(f'{OUT}/{n}.png'); return im

# 1) Tajuk utama
s1=save(glow(stack([gold_text('YEAR END SALE',CIN(110),7),
    gold_text('Selagi Stok Ada!',GV(110),4,fill=(255,250,235))],2)),'01-year-end-sale-selagi-stok-ada')
# 2) Lencana BELI 2 PERCUMA 1
def badge(top,mid,bot,d=420,base=(150,20,30)):
    im=Image.new('RGBA',(d+40,d+40)); dr=ImageDraw.Draw(im); c=(d+40)//2
    n=24
    pts=[(c+(d/2 if i%2==0 else d/2*0.88)*math.cos(math.pi*i/n),c+(d/2 if i%2==0 else d/2*0.88)*math.sin(math.pi*i/n)) for i in range(2*n)]
    dr.polygon(pts,fill=(205,150,50)); dr.ellipse((c-d*0.41,c-d*0.41,c+d*0.41,c+d*0.41),fill=base)
    dr.ellipse((c-d*0.38,c-d*0.38,c+d*0.38,c+d*0.38),outline=(250,215,120),width=5)
    for txt,f,y in ((top,MON(46),-0.2),(mid,CIN(120),0.02),(bot,MON(32),0.22)):
        t=gold_text(txt,f,4,shadow=False); 
        if t.width>d*0.62: t=t.resize((int(d*0.62),int(t.height*d*0.62/t.width)),Image.LANCZOS)
        im.alpha_composite(t,(c-t.width//2,int(c+y*d-t.height/2)))
    return im
s2=save(badge('BELI 2','+1','PERCUMA 5GM'),'02-lencana-beli2-percuma1')
# 3) FREE GIFT + FREE SHIPPING
s3=save(glow(stack([gold_text('🎁',MON(10),0) if False else gold_text('FREE GIFT',CIN(90),6),
    gold_text('Selagi stok ada',MONI(44),3,fill=(255,250,235))],0)),'03-free-gift')
# 4-6) Produk terapung + tag tawaran (tiada latar)
def float_prod(fn,name,offer,h=330):
    p=glow(prod(fn,h),22,(255,225,150),120)
    lab=stack([gold_text(name,CIN(54),5),gold_text(offer,MON(36),4,fill=(255,250,235))],0)
    return stack([p,lab],-30)
s4=save(float_prod('P_hydra.png','HYDRA FRESH','Beli 2 + percuma 5gm'),'04-terapung-hydra-fresh')
s5=save(float_prod('P_ans.png','ADVANCE NIGHT SPA','Beli 2 + percuma 5gm'),'05-terapung-advance-night-spa')
s6=save(float_prod('P_serum.png','INTELLIGENCE SERUM','Beli 2 + percuma 5gm',380),'06-terapung-intelligence-serum')
# 7) CTA beg kuning
def bag(w=150):
    im=Image.new('RGBA',(w,int(w*1.1))); d=ImageDraw.Draw(im)
    d.arc((w*0.28,0,w*0.72,w*0.5),180,360,fill=(120,70,10),width=int(w*0.07))
    d.rounded_rectangle((0,w*0.25,w,w*1.08),radius=w*0.1,fill=(255,200,20),outline=(150,95,10),width=5)
    return im
cta=stack([gold_text('TEKAN',CIN(72),6),gold_text('BEG KUNING',CIN(80),6),gold_text('Checkout terus dalam LIVE',MONI(36),3,fill=(255,250,235))],0)
row=Image.new('RGBA',(cta.width+190,max(cta.height,180))); row.alpha_composite(bag(),(0,(row.height-165)//2)); row.alpha_composite(cta,(185,(row.height-cta.height)//2))
s7=save(glow(row),'07-tekan-beg-kuning')
# 8) Kumpulan semua produk terapung (tanpa latar)
items=[glow(prod(fn,h),26,(255,225,150),90) for fn,h in (('P_serum.png',300),('P_hydra.png',170),('P_ans.png',170),('P_cleanser.png',300))]
gw=sum(i.width for i in items)-40*(len(items)-1); gh=max(i.height for i in items)
grp=Image.new('RGBA',(gw,gh)); x=0
for k,i in enumerate(items):
    grp.alpha_composite(i,(x,gh-i.height-(0 if k%2==0 else 40))); x+=i.width-40
s8=save(grp.crop(grp.getbbox()),'08-semua-produk-terapung')

# Panel atas: semua stiker di bahagian atas skrin; bawah kosong untuk produk sebenar
W,H=1080,1920
def fitw(im,w): return im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
panel=Image.new('RGBA',(W,900))
t=fitw(s1,640); panel.alpha_composite(t,((W-t.width)//2,110))
prods=[fitw(s4,300),fitw(s5,300),fitw(s6,250)]
xs=[20,390,800]; top=110+t.height+10
for im,x in zip(prods,xs): panel.alpha_composite(im,(x,top+(prods[0].height-im.height)))
y2=top+prods[0].height+5
b=fitw(s2,190); c=fitw(s7,560)
rw=b.width+20+c.width; x0=(W-rw)//2
panel.alpha_composite(b,(x0,y2)); panel.alpha_composite(c,(x0+b.width+20,y2+(b.height-c.height)//2))
panel=panel.crop((0,0,W,max(y2+b.height,y2+c.height)+10))
panel.save(f'{OUT}/09-panel-atas-semua.png')
bg=Image.new('RGBA',(W,H)); px=bg.load()
for y in range(H):
    tt=y/H; col=(int(70+40*tt),int(25+15*tt),int(30+10*tt))
    for x in range(W): px[x,y]=col+(255,)
d=ImageDraw.Draw(bg)
d.ellipse((330,820,750,1300),fill=(120,80,70)); d.rounded_rectangle((220,1220,860,1920),radius=200,fill=(110,70,65))
lab=gold_text('(Kak Sally + produk sebenar)',MONI(36),2,shadow=False,fill=(230,200,190)); bg.alpha_composite(lab,((W-lab.width)//2,1040))
d.rounded_rectangle((270,1500,810,1660),radius=20,outline=(230,200,190),width=4)
lab=gold_text('ruang kosong untuk tunjuk produk',MONI(26),2,shadow=False,fill=(230,200,190)); bg.alpha_composite(lab,((W-lab.width)//2,1565))
bg.alpha_composite(panel,(0,0))
d=ImageDraw.Draw(bg)
d.rounded_rectangle((30,40,250,100),radius=30,fill=(90,60,60)); d.rounded_rectangle((270,52,350,88),radius=8,fill=(254,44,85))
d.text((282,54),'LIVE',font=MON(28),fill='white')
bg.convert('RGB').save(f'{OUT}/contoh-skrin-live.jpg',quality=92)
print('ok', panel.size)
