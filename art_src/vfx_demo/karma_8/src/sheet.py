import json, sys
from PIL import Image, ImageDraw
T="/tmp/claude-1000/s/521384565402/scratchpad/"
name=sys.argv[1]; ts=[float(x) for x in sys.argv[2].split(",")]
box=(0,300,540,580); cols=3
j=json.load(open(T+f"rk_{name}/times.json")); times=j["times"]; act=j["act"]
rows=(len(ts)+cols-1)//cols
W=Image.new("RGB",(cols*540,rows*280))
for n,t in enumerate(ts):
    i=min(range(len(times)), key=lambda k: abs(times[k]-(act+t*1000)))
    im=Image.open(T+f"rk_{name}/f{i:03d}.png").convert("RGB").crop(box)
    ImageDraw.Draw(im).text((6,4),f"{name} +{t}s",fill=(255,235,120)); W.paste(im,((n%cols)*540,(n//cols)*280))
W.save(T+f"s_{name}.png")
