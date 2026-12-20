"""One printable chassis. XY webs use horizontal bed coordinates (X, -T)."""
import cadquery as cq
import numpy as np
from scipy.spatial import Delaunay

# World coordinates: bottom of the module and lower PMMA both at Z=0.
BLE_WIDTH, BLE_DEPTH, BLE_HEIGHT = 214., 19., 19.5
BLE_SIDES = ((164-BLE_WIDTH/2, 1), (164+BLE_WIDTH/2, -1))
SLOT_Z, SLOT_START = 9.75, 4.
BLE_GAP = .45

FIT = 0.55             # provisional lateral clearance per side, mm
WEB_TOP = 7.6          # world Z; bed contact at Z=5
FRAME_Z = -1.5         # underside of steel in plate coordinates
# Pilot radii for tapped plastic, subject to print/coupon verification.
FRAME_PILOT = 1.025    # M2.5
PANEL_PILOT = 1.25     # M3
KEEPER_PILOT = .8      # M2


def cells(mounts, poly):
    # Branches fan out from the six seats. Reserve the rear cross-tie,
    # continuous side rails, front rim and three palm contact islands.
    nodes = np.array([
        *mounts, (94, 24), (164, 24), (234, 24),
        (14, 63), (104, 76), (224, 76), (314, 63),
        (14, 158), (104, 126), (164, 111), (224, 126), (314, 158),
        (164, 178), (78, 201), (164, 201), (250, 201),
        (17, 241), (100, 241), (164, 241), (228, 241), (311, 241)
    ], dtype=float)
    for tri in Delaunay(nodes).simplices:
        pts = nodes[tri]
        # Inset each triangle by a constant normal distance, then round
        # the vertices in proportion to the space available at this junction.
        lengths = np.linalg.norm(np.roll(pts, 1, 0) - np.roll(pts, -1, 0), axis=1)
        center = np.average(pts, axis=0, weights=lengths)
        radius = abs(np.linalg.det(pts[1:] - pts[0])) / lengths.sum()
        inset = 3.6 if center[1] < 175 else 4.1
        if radius < inset + 3 or center[0] < 19 or center[0] > 309:
            continue
        inner = center + (pts - center) * (1 - inset / radius)
        tool = poly(inner.tolist(), 3, 26).edges('|Z').fillet((radius-inset)*.68)
        yield tool


def build(box, pin, poly, tilt, mounts, bolts, width, depth):
    # Start on a single flat printing plane. All cell openings go through
    # the bed face. The remaining roof follows the inclined top panel.
    slab = box(width/2, depth/2, 5, width, depth, 24, 4)
    slab = slab.cut(tilt(box(164, 126, 2.25, 360, 300, 30)))
    def pocket(w, t0, t1, z, radius):
        return tilt(box(164, (t0+t1)/2, z, w+2*FIT, t1-t0+2*FIT, 33, radius))
    # Stepped shoulder matches the wide rear ears and narrower wrist section.
    stop = box(164, 126, WEB_TOP, 360, 300, 30)
    slab = slab.cut(pocket(304, 22, 32, -24, 1.25).intersect(stop))
    slab = slab.cut(pocket(294, 25, 181, -24, 2).intersect(stop))
    slab = slab.cut(pocket(294, 179, 233, FRAME_Z-.55, 1.5))
    # Keep the adapter tongue path open above the rear tie. The guides
    # overlap the cheeks so that they print as part of the same shell.
    # Overlap the inclined pocket even at the high edge. Stopping at
    # T=21.5 leaves an unprintable sliver spanning the entire bay.
    slab = slab.cut(box(164, 7, 3, BLE_WIDTH+2*BLE_GAP, 31, 28))
    slab = slab.cut(tilt(box(122, 18, -10, 46, 26, 6, 1)))
    slab = slab.cut(tilt(box(42.3, 11, -10.9, 16, 30, 10, 2)))
    for x, sign in BLE_SIDES:
        start = SLOT_START + .2
        rail = box(x-.55*sign, (start+BLE_DEPTH)/2, SLOT_Z-.75,
                   3, BLE_DEPTH-start, 1.5)
        slab = slab.union(rail)
    # Underside windows have no ceilings. The DIP must remain reachable.
    for tool in cells(mounts, poly):
        slab = slab.cut(tool)
    # Both rear cheeks and the cassette meet the keeper at Y=0.
    # Short contact pads rise through the wrist opening, not through the steel.
    for x in (78, 164, 250):
        slab = slab.union(tilt(pin(x, 201, -5, 4, 7.25)))
    # Solid bosses terminate exactly on the frame underside. No bottom screws.
    bed = box(164, 126, 5, 360, 300, 30)
    for i, (x, t) in enumerate(mounts):
        r = (5, 5, 6.4, 6.4, 6, 6)[i]
        boss = tilt(pin(x, t, -23, r, 23+FRAME_Z)).intersect(bed)
        slab = slab.union(boss).cut(tilt(pin(x, t, -8, FRAME_PILOT, 8)))
    for x, t in bolts:
        slab = slab.cut(tilt(pin(x, t, -2.95, PANEL_PILOT, 7))).cut(pin(x, t, 4, PANEL_PILOT, 6.1))
    for x in (52.65, 278):
        slab = slab.cut(cq.Workplane('XZ').center(x, 14).circle(KEEPER_PILOT).extrude(6.6))
    assert len(slab.solids().vals()) == 1 and slab.val().isValid()
    return slab
