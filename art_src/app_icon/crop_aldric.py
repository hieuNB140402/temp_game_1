"""The first frame of hai_canh.gif as a mark of its own: Aldric cut out of the battlefield skull, six points a cell. python crop_aldric.py <skull 512 png> <out png>"""
import sys
from PIL import Image
b = Image.open(sys.argv[1]).convert("RGB").resize((256, 256), 0)
b.crop((85, 107, 171, 193)).resize((516, 516), 0).crop((2, 2, 514, 514)).save(sys.argv[2], optimize=True)
