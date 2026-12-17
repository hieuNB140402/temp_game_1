import json, sys
from PIL import Image, ImageDraw, ImageFont
T="/tmp/claude-1000/s/521384565402/scratchpad/"
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",14)
def load(d):
    j=json.load(open(T+d+"/times.json")); return j["times"], j["act"]
def frame(d,times,act,t):
    i=min(range(len(times)), key=lambda k: abs(times[k]-(act+t*1000))); return Image.open(T+f"{d}/f{i:03d}.png").convert("RGB")
def sheet(d, ts, out, box=(0,230,540,640), cols=4, scale=0.62, label=""):
    times,act=load(d)
    cw,ch=int((box[2]-box[0])*scale),int((box[3]-box[1])*scale); rows=(len(ts)+cols-1)//cols
    W=Image.new("RGB",(cw*cols,ch*rows))
    for k,t in enumerate(ts):
        im=frame(d,times,act,t).crop(box).resize((cw,ch),Image.LANCZOS)
        dr=ImageDraw.Draw(im); dr.rectangle((0,0,cw,16),fill=(0,0,0)); dr.text((4,1),f"{label} +{t:.2f}s",fill=(255,235,120),font=font); W.paste(im,((k%cols)*cw,(k//cols)*ch))
    W.save(T+out)
if __name__=="__main__":
    d=sys.argv[1]; out=sys.argv[2]; ts=[float(x) for x in sys.argv[3].split(",")]
    sheet(d,ts,out,label=sys.argv[4] if len(sys.argv)>4 else "")
