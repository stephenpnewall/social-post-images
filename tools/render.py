import sys, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
POP="/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf"
ROB="/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf"
def pop(w,s): return ImageFont.truetype(POP%w,s)
def rob(w,s):
    f=ImageFont.truetype(ROB,s)
    try: f.set_variation_by_axes([{"Regular":400,"Medium":500,"Bold":700}[w],100])
    except Exception: pass
    return f
BRANDS={
 "oc":dict(bg=(17,17,17),bg2=(34,22,24),acc=(153,28,33),acct=(190,45,50),txt=(248,248,244),sub=(200,200,196),font=pop,site="oxbridgecontent.co.uk",dark=True),
 "pss":dict(bg=(236,244,244),bg2=(255,255,255),acc=(52,165,173),acct=(24,124,132),txt=(0,0,0),sub=(70,70,70),font=rob,site="personalstatementservice.com",dark=False),
}
def bg(b,W,H):
    c=BRANDS[b]; im=Image.new("RGB",(W,H),c["bg"]); px=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; col=tuple(int(c["bg"][i]*(1-t)+c["bg2"][i]*t) for i in range(3)); px.line([(0,y),(W,y)],fill=col)
    return im
def photo_bg(b,path,W,H):
    im=Image.open(path).convert("RGB"); r=max(W/im.width,H/im.height)
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
    l=(im.width-W)//2; t=(im.height-H)//2; im=im.crop((l,t,l+W,t+H))
    col=(17,17,17) if b=="oc" else (10,48,52)
    ov=Image.new("RGB",(W,H),col)
    mask=Image.new("L",(W,H)); m=ImageDraw.Draw(mask)
    for y in range(H):  # lighter at top, heavier where text sits
        a=int(255*(0.68+0.14*min(1,y/H*1.6))); m.line([(0,y),(W,y)],fill=a)
    return Image.composite(ov,im,mask)
import os
LOGO_DIR=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","assets","logos")
def add_logo(im,brand,photo,W,H,top):
    from PIL import ImageChops
    name={"oc":"oc-reverse.png"}.get(brand)
    if brand=="pss": name="pss-white-a.png" if photo else "pss-colour.png"
    p=os.path.join(LOGO_DIR,name); lg=Image.open(p).convert("RGBA")
    if brand=="pss" and not photo:  # plain PSS: white logo on a brand-teal band
        lg=Image.open(os.path.join(LOGO_DIR,"pss-white-a.png")).convert("RGBA"); lg=lg.crop(lg.getchannel("A").getbbox())
        w=380; lg=lg.resize((w,int(lg.height*w/lg.width)),Image.LANCZOS)
        bh=lg.height+90; by=0 if H<1400 else 200
        ImageDraw.Draw(im).rectangle([0,by,W,by+bh],fill=(52,165,173))
        im.paste(lg,(90,by+45),lg); return
    if False:
        lg=lg.convert("RGB"); bb=ImageChops.invert(lg.convert("L")).getbbox(); lg=lg.crop(bb)
        w=380; lg=lg.resize((w,int(lg.height*w/lg.width)),Image.LANCZOS)
        reg=im.crop((90,top,90+lg.width,top+lg.height)); im.paste(ImageChops.multiply(reg,lg),(90,top)); return
    bb=lg.getchannel("A").getbbox(); lg=lg.crop(bb)
    w=380 if brand=="pss" else 420
    lg=lg.resize((w,int(lg.height*w/lg.width)),Image.LANCZOS); im.paste(lg,(90,top),lg)
def wrap(d,text,font,maxw):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
def render(brand,text,out,W=1080,H=1350,review=False,y0=None,photo=None,logo=False):
    c=dict(BRANDS[brand])
    if photo: c['txt']=(248,248,244); c['sub']=(225,225,220); c['acct']=(120,215,222) if brand=='pss' else (225,80,85)
    im=photo_bg(brand,photo,W,H) if photo else bg(brand,W,H); d=ImageDraw.Draw(im)
    segs=[s.strip() for s in text.split("•")]
    mx=90; maxw=W-2*mx
    safe_top=260 if H>1400 else 110; safe_bot=H-(360 if H>1400 else 150)
    F=c["font"]
    y=(safe_top+50) if y0 is None else y0
    ystart=y
    if review:
        quote,attr=segs[0],segs[-1]
        for size in (64,58,52,46,42,38):
            f=F("Medium" if brand=="oc" else "Medium",size); L=wrap(d,quote,f,maxw)
            h=len(L)*int(size*1.35)
            if y+h+120<safe_bot: break
        for l in L: d.text((mx,y),l,font=f,fill=c["txt"]); y+=int(size*1.35)
        y+=40; d.text((mx,y),attr,font=F("Medium",38),fill=c["acct"])
    else:
        head=segs[0]; rest=segs[1:]
        for size in (92,84,76,68,60,54):
            f=F("Bold",size); L=wrap(d,head,f,maxw)
            if len(L)<=5 and (len(L)*int(size*1.2)+len(rest)*140+y)<safe_bot: break
        for l in L: d.text((mx,y),l,font=f,fill=c["txt"]); y+=int(size*1.2)
        y+=50
        for r in rest:
            fs=F("Regular",46); RL=wrap(d,r,fs,maxw-40)
            d.rectangle([mx,y+8,mx+8,y+8+len(RL)*58-14],fill=c["acc"])
            for l in RL: d.text((mx+34,y),l,font=fs,fill=c["sub"]); y+=58
            y+=26
    d.text((mx,safe_bot+20),c["site"],font=F("Medium",34),fill=c["acc"])
    if y0 is None:
        block=y-ystart; top=safe_top+((safe_bot-safe_top)-block)//2
        return render(brand,text,out,W,H,review,y0=max(top,safe_top+50),photo=photo,logo=logo)
    d.rectangle([mx,ystart-50,mx+90,ystart-42],fill=c["acc"])
    if logo: add_logo(im,brand,photo,W,H,safe_top-20)
    im.save(out,"JPEG",quality=92); print(out,im.size,"text_end_y",y,"limit",safe_bot)
if __name__=="__main__":
    brand,text,out,kind,rev=sys.argv[1:6]
    photo=sys.argv[6] if len(sys.argv)>6 and sys.argv[6]!='-' else None
    logo=len(sys.argv)>7 and sys.argv[7]=='logo'
    W,H=(1080,1350) if kind=="feed" else (1080,1920)
    render(brand,text,out,W,H,rev=="1",photo=photo,logo=logo)
