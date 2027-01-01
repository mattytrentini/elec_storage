# /// script
# requires-python = ">=3.10"
# dependencies = ["cadquery"]
# ///
"""Wall-mounted side rails for Craftright 12-compartment boxes (Bunnings 2580706).

Run with `uv run box_rails.py`; STLs are written to ./stl, already oriented for
printing (wall face on the bed, no supports).

A row of N boxes side by side takes rail_left, N - 1 of rail_double, then
rail_right. Screws go through the rear panel, inside the slots.

Axes, as mounted: X sideways (+X into the box, for the left rail), Y out from
the wall, Z up. The box goes in with its 310 mm edge along the wall.

Each slot climbs by the vertical clearance over the rail length. A box hangs
past the rail, so it drops until its front-of-rail bottom and back top edges
touch; with that climb it then sits level.
"""

from pathlib import Path

import cadquery as cq

# Box, from the retail label. Measure yours and adjust.
BOX_W, BOX_D, BOX_H = 310.0, 200.0, 50.0

SLOTS = 4  # 4 is the most that fits the MK3 bed (250 mm)
RAIL_DEPTH = 90.0  # shelf length; keep under BOX_D / 2 so the box settles the same way every time
ENGAGE = 10.0  # how far each shelf reaches under the box
V_CLEAR = 1.2  # slot height minus box height
H_CLEAR = 1.5  # total side-to-side play, set when mounting

SHELF_T = 3.0
PANEL_T = 3.0
LEAD_IN = 1.0
BACK_W = 40.0  # rear panel width, from the inner face of the side panel
BACK_T = 4.0
SCREW_D = 4.5  # 8 gauge / 4 mm wood screw
HEAD_D = 9.0
HOLE_OFFSET = 32.0  # screw centre from the side panel; clears a 44 mm drill chuck past the shelves
WINDOW_WEB = 7.0  # material left above and below each window, next to the shelves
WINDOW_BRIDGE = 10.0  # flat far end of a side window as printed, between the 45 degree edges

SLOT_H = BOX_H + V_CLEAR
PITCH = SLOT_H + SHELF_T
# One screw per slot, at mid-height.
SCREW_Z = [i * PITCH + SHELF_T + SLOT_H / 2 for i in range(SLOTS)]


def rail_height(slots: int, rise: float) -> float:
    return slots * PITCH + SHELF_T + rise


def shelf(z: float, length: float, rise: float, floor: bool, ceiling: bool) -> cq.Workplane:
    """Shelf whose underside starts at height z at its back end.

    `floor`/`ceiling` chamfer the front end of the faces that a box slides past.
    """

    def climb(y: float) -> float:
        return rise * y / length

    pts = [(0.0, z)]
    if ceiling:
        pts += [(length - LEAD_IN, z + climb(length - LEAD_IN)), (length, z + rise + LEAD_IN)]
    else:
        pts += [(length, z + rise)]
    top = z + SHELF_T
    if floor:
        pts += [(length, top + rise - LEAD_IN), (length - LEAD_IN, top + climb(length - LEAD_IN))]
    else:
        pts += [(length, top + rise)]
    pts += [(0.0, top)]
    return cq.Workplane("YZ").polyline(pts).close().extrude(ENGAGE)


def channel(slots: int, length: float, rise: float) -> cq.Workplane:
    """Side panel plus shelves; inner face of the panel is at x = 0."""
    body = cq.Workplane("XY").box(
        PANEL_T, length, rail_height(slots, rise), centered=False
    ).translate((-PANEL_T, 0, 0))
    for i in range(slots + 1):
        body = body.union(shelf(i * PITCH, length, rise, floor=i < slots, ceiling=i > 0))
    return body


def brace(z: float) -> cq.Workplane:
    """Widens the shelf at height z to the full rear panel, tapering to nothing at the front.

    Lies within the shelf's own thickness, so it stays clear of boxes and the drill.
    """
    front = BACK_T + RAIL_DEPTH
    pts = [(ENGAGE, BACK_T, z), (BACK_W, BACK_T, z), (ENGAGE, front, z + V_CLEAR)]
    wire = cq.Wire.makePolygon([cq.Vector(*p) for p in pts], close=True)
    solid = cq.Solid.extrudeLinear(cq.Face.makeFromWires(wire), cq.Vector(0, 0, SHELF_T))
    return cq.Workplane().add(solid)


def cut_windows(rail: cq.Workplane) -> cq.Workplane:
    """Opens the side and rear panels between shelves to save print time.

    The side window's far edge is a 45 degree roof as printed, so needs no support.
    """
    y0, y1 = BACK_T + 10, BACK_T + RAIL_DEPTH - 8
    for i in range(SLOTS):
        z0 = i * PITCH + SHELF_T + WINDOW_WEB
        z1 = (i + 1) * PITCH - WINDOW_WEB
        roof = (z1 - z0 - WINDOW_BRIDGE) / 2
        pts = [(y0, z0), (y1 - roof, z0), (y1, z0 + roof), (y1, z1 - roof), (y1 - roof, z1), (y0, z1)]
        side = cq.Workplane("YZ", origin=(-PANEL_T, 0, 0)).polyline(pts).close().extrude(PANEL_T)
        back = cq.Workplane("XY").box(HOLE_OFFSET - 16, BACK_T, z1 - z0, centered=False)
        rail = rail.cut(side).cut(back.translate((6, 0, z0)))
    return rail


def left_rail() -> cq.Workplane:
    height = rail_height(SLOTS, V_CLEAR)

    back = cq.Workplane("XY").box(PANEL_T + BACK_W, BACK_T, height, centered=False)
    back = back.translate((-PANEL_T, 0, 0))
    rail = channel(SLOTS, RAIL_DEPTH, V_CLEAR).translate((0, BACK_T, 0)).union(back)
    for z in (0.0, SLOTS * PITCH):  # bottom and top shelves
        rail = rail.union(brace(z))
    rail = cut_windows(rail)

    for z in SCREW_Z:
        # Countersunk flush, so the box seats flat against the rear panel.
        hole = cq.Solid.makeCylinder(
            SCREW_D / 2, BACK_T, cq.Vector(HOLE_OFFSET, 0, z), cq.Vector(0, 1, 0)
        )
        sink_depth = (HEAD_D - SCREW_D) / 2  # 90 degree countersink
        sink = cq.Solid.makeCone(
            SCREW_D / 2,
            HEAD_D / 2,
            sink_depth,
            cq.Vector(HOLE_OFFSET, BACK_T - sink_depth, z),
            cq.Vector(0, 1, 0),
        )
        rail = rail.cut(hole).cut(sink)

    # Engraved "this way up" triangle, above the top screw.
    z = SCREW_Z[-1] + 10
    arrow = (
        cq.Workplane("XZ", origin=(0, BACK_T, 0))
        .polyline([(HOLE_OFFSET - 3, z), (HOLE_OFFSET + 3, z), (HOLE_OFFSET, z + 7)])
        .close()
        .extrude(0.6)
    )
    return rail.cut(arrow)


def double_rail(left: cq.Workplane) -> cq.Workplane:
    """Two rails back to back, sharing one side panel."""
    return left.union(left.mirror("YZ", (-PANEL_T / 2, 0, 0)))


def to_bed(part: cq.Workplane) -> cq.Workplane:
    """Wall face down, long axis along the bed's X."""
    part = part.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 90)
    box = part.val().BoundingBox()
    return part.translate((-box.xmin, -box.ymin, -box.zmin))


def main() -> None:
    left = left_rail()
    parts = {
        "rail_left": left,
        "rail_right": left.mirror("YZ"),
        "rail_double": double_rail(left),
        # 20 mm slice of one slot: check the box fits before printing the rails.
        "fit_test": channel(1, 20.0, 0.0),
    }
    out = Path(__file__).parent / "stl"
    out.mkdir(exist_ok=True)
    for name, part in parts.items():
        printable = to_bed(part)
        size = printable.val().BoundingBox()
        cq.exporters.export(printable, str(out / f"{name}.stl"), tolerance=0.02)
        print(f"{name}: {size.xlen:.1f} x {size.ylen:.1f} x {size.zlen:.1f} mm")

    inner = BOX_W + H_CLEAR
    print(f"Screw columns across each box: {inner - 2 * HOLE_OFFSET:.1f} mm")
    print(f"Upright to upright, centre to centre: {inner + PANEL_T:.1f} mm")
    print("Screw heights from rail bottom:", ", ".join(f"{z:.1f}" for z in SCREW_Z), "mm")


if __name__ == "__main__":
    main()
