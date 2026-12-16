from PIL import Image, ImageDraw, ImageFont
F="/home/user/video1/fonts/PatrickHand.ttf"; R="/home/user/video4/"
def make(src,lines,out,size,crop=None,left=False,bottom=False):
    im=Image.open(R+src).convert("RGB")
    if crop: im=im.crop(crop)
    im=im.resize((1920,1080),Image.LANCZOS); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(F,size) if lines else None; y=1080-int(size*1.15) if bottom else 50
    for ln in lines:
        w=d.textbbox((0,0),ln,font=f,stroke_width=14)[2]
        x=(1920-w)//2 if bottom else (60 if left else 1920-60-w)
        d.text((x,y),ln,font=f,fill="#FFD640",stroke_width=14,stroke_fill="#3A2214"); y+=int(size*0.95)
    im.save(R+out,quality=92)
# A: Hugh overwhelmed by accounts (crop to left 2/3 so Hugh is big)
make("img/h_steward.png",["MOSTLY PAPERWORK"],"thumbnail_A.jpg",220,crop=(0,40,1120,670),bottom=True)
# B: the crane myth
make("img/k_crane.png",["NO","CRANE"],"thumbnail_B.jpg",250)
make("img/h_steward.png",[],"thumbnail_C.jpg",0,crop=(0,90,1120,720))
ims=[Image.open(f"{R}thumbnail_{k}.jpg").resize((640,360)) for k in "ABC"]
s=Image.new("RGB",(1940,360),"white")
for i,m in enumerate(ims): s.paste(m,(i*650,0))
s.save("/tmp/claude-0/s/764674551046/scratchpad/thumbs.jpg")
