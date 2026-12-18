import sys, glob, numpy as np
from PIL import Image
for f in sorted(glob.glob(sys.argv[1] + '_*.png')):
    a = np.asarray(Image.open(f).convert('RGB')).astype(int)
    col = a[:, 3]
    top = next(y for y in range(300, a.shape[0]) if abs(col[y] - col[y - 1]).sum() > 12)
    floor = a[top + 2, 3]
    band = a[top:, :]
    diff = np.abs(band - floor).sum(-1) > 30
    rows = np.where(diff.any(1))[0]
    print(f.split('/')[-1], 'floor', top, 'below px', 0 if len(rows) == 0 else rows.max() + 1, 'cols', int(diff.any(0).sum()))
