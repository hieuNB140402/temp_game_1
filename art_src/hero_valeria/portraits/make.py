"""Her pictures for the posters, the cards and the avatar, from the figure the rig is built of (long sword, no scarf): <venv python> make.py <avatar out png>
mortal.png, corrupted.png: the guard, one pixel a cell. The avatar: head and shoulders without the sword, seven pixels a cell."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rig/tools"))
import figure as f  # noqa: E402
from PIL import Image  # noqa: E402

for dark, name in ((False, "mortal"), (True, "corrupted")):
    im = Image.fromarray(f.build(HERE.parent / "source", dark)[0]); im.crop(im.getbbox()).save(HERE / (name + ".png"))
parts = f.build(HERE.parent / "source", False)[1]
for n in ("blade", "hand_f", "hand_n", "fore_f"): parts[n] = parts[n] * 0
bust = Image.fromarray(f.stack(parts)[0]).crop((16 + f.OX, 6 + f.OY, 37 + f.OX, 27 + f.OY)).resize((147, 147), 0)
out = Image.new("RGBA", (152, 152)); out.paste(bust, (2, 3)); out.save(sys.argv[1], optimize=True)
