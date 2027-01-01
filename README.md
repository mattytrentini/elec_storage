# Wall rails for Craftright 12-compartment boxes

3D-printable rails that hold
[Craftright 12 compartment organiser boxes](https://www.bunnings.com.au/craftright-12-compartment-organiser-storage-box_p2580706)
(Bunnings 2580706) on a wall. Boxes slide in from the front, four high, with the
310 mm edge along the wall and the latch facing out. Sized for a Prusa MK3.

The design has been checked in CAD only; it has not yet been load-tested. The box
size (310 × 200 × 50 mm) comes from the retail label.

## Parts

For a row of N stacks of boxes, print one left rail, N − 1 double rails and one
right rail.

| File (in `stl/`) | Purpose | Print size (mm) | PETG, if solid |
|---|---|---|---|
| `fit_test.stl` | 20 mm slice of one slot | 57 × 13 × 20 | |
| `rail_left.stl` | Left end of a row | 221 × 43 × 94 | about 101 g |
| `rail_double.stl` | Shared upright between two stacks | 221 × 83 × 94 | about 160 g |
| `rail_right.stl` | Right end of a row | 221 × 43 × 94 | about 101 g |

## Printing

1. Print `fit_test.stl` first and slide it onto the short side of a real box. If
   the fit is wrong, measure the box, change `BOX_H` and rebuild.
2. Print the rails as exported: rear panel on the bed, no supports.
3. Use PETG if the rails will be somewhere warm; PLA can creep under load.

PrusaSlicer 2.9.4 estimates for an MK3 with its stock `DRAFT` profiles
(`0.30mm DRAFT @MK3`, or `0.40mm DRAFT @0.6 nozzle MK3`) and Generic filament:

| Nozzle, filament | End rail | Double rail |
|---|---|---|
| 0.4 mm, PLA | 4 h 13 | 6 h 22 |
| 0.4 mm, PETG | 4 h 17 | 6 h 29 |
| 0.6 mm, PLA | 2 h 36 | 3 h 57 |
| 0.6 mm, PETG | 3 h 11 | 4 h 52 |

## Mounting

- Four countersunk 8 gauge (4 mm) screws per slotted face, into studs or with
  suitable wall plugs. The engraved triangle points up.
- Drive the screws from the front with the boxes out. A chuck up to 44 mm across
  fits between the shelves. The screw heads are 90 mm behind the shelf tips, so a
  long driver bit (about 100 mm) keeps a wider drill body clear.
- Mount the left rail plumb. Put a box in it and the next rail, level the box,
  then mark that rail's holes. Repeat along the row.

| Dimension | mm |
|---|---|
| Screw columns either side of each box | 247.5 |
| Upright to upright, centre to centre | 314.5 |
| Screw heights from the bottom of a rail | 28.6, 82.8, 137.0, 191.2 |

## Changing the design

The model is [CadQuery](https://cadquery.readthedocs.io/) in `box_rails.py`.
With [uv](https://docs.astral.sh/uv/) installed, this fetches the dependencies,
rewrites `stl/` and prints the sizes and screw positions:

```bash
uv run box_rails.py
```

The settings are constants at the top of the script:

| Constant | Meaning |
|---|---|
| `BOX_W`, `BOX_D`, `BOX_H` | Box dimensions |
| `SLOTS` | Boxes per stack; 4 is the most that fits the MK3 bed |
| `RAIL_DEPTH` | Shelf length; keep under half of `BOX_D` so boxes settle level |
| `ENGAGE` | Width of shelf under each side of a box |
| `V_CLEAR` | Slot height minus box height |
| `H_CLEAR` | Side-to-side play, set when mounting |
| `SHELF_T` | Shelf thickness |
| `WINDOW_WEB` | Material left beside each shelf around the windows |
| `HOLE_OFFSET` | Screw distance from the upright; `BACK_W` should stay 8 mm larger |

Each slot rises by `V_CLEAR` from back to front. A box hangs past the end of the
rail, so it drops by that clearance and ends up level.

## Licence

[MIT](LICENSE)
