"""The owner's 64 x 64 pictures in the clips' own space. Clips, solver and effects count in units of 6 rig px (4.254 pt), as they were written; a cell of the
pictures is 7 rig px = 4.963 pt, the pixel of every other hero. So a cell is 7/6 unit. Art (cut_plan, under, edits) is written in picture cells."""
CELL, UNIT = 7, 6
OX, OY, SIZE = 8, 16, 80          # where the picture lies in the working canvas: room for raised arms and a longer blade
MID, SOLE = 29.0, 62.0            # the picture's own middle and floor line
AT = (38.5, 78.0)                 # ... in units


def U(x, y): return (AT[0] + (x - MID) * CELL / UNIT, AT[1] + (y - SOLE) * CELL / UNIT)
def C(ux, uy): return (MID + (ux - AT[0]) * UNIT / CELL, SOLE + (uy - AT[1]) * UNIT / CELL)
