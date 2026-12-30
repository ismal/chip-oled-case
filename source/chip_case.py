"""Case for a Next Thing Co C.H.I.P. (v1.0) with a 3.12" SSD1322 OLED in front and the ports at the back. All mm.
x = left>right seen from the front, y = front>back, z = up.   Needs: pip install manifold3d numpy
Run it to write the STL files:  python chip_case.py          Check the design:  python check_case.py
Built on the ideas of github.com/ismal/music-streamer-case (MIT)."""
import os
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS, OpType

# ================= THE PARTS =================
# ---- Screen, seen from the front, header on the RIGHT, from the top left corner of its board ----
D_W, D_H, D_T = 100.5, 33.5, 1.0
D_HOLES = [(x, y) for x in (2.25, 97.25) for y in (2.5, 31.0)]
D_FRAME, D_FRAME_T = (5.0, 1.4, 89.5, 29.8), 2.8          # black frame: left, top, width, height; thickness
D_VA = (10.35, 4.4, 78.8, 21.2)                           # visible area: left, top, width, height
D_BACK, D_PLUG = 2.5, 17.0                                # parts / plugs behind the board
D_HEADER = (95.0, 7.0, 5.0, 20.0)
# ---- C.H.I.P. v1.0, from drawing NTC-100088. "u" = from the board edge next to the screw hole, "v" = from the connector edge ----
C_W, C_L, C_T = 41.0, 60.3, 1.6                           # board only; 60.5 in the drawing includes the USB lip
C_HOLE = (4.0, 4.0)                                       # u, v of the only screw hole (3.08 wide)
C_HEAD_H = 8.6                                            # GPIO sockets above the board
C_USBA  = (13.9, 4.2, 14.7, 7.3)                          # u of centre, height of centre above board, width, height (with lip)
C_JACK  = (26.55, 2.5, 5.0)                               # u, height, diameter
C_MICRO = (37.0, 1.3, 7.7, 2.6)                           # u, height, width, height
C_BUTTON = (8.8, 57.9)                                    # u, v of the power button
C_BELOW = 2.5                                             # parts below the board

# ================= THE CASE =================
HWALL, HTOP, GAP = 2.4, 2.4, 0.3                          # hood walls and top, gap between hood and platform
FL, PANEL_T, BACK_T = 3.0, 2.5, 2.4                       # floor, front panel, back panel
UP_W, UP_D, GROOVE_Y, GROOVE_T, GROOVE_D = 3.2, 7.5, 1.5, 2.8, 1.7   # uprights with grooves for the front panel
WINDOW_GAP, WINDOW_BEVEL = 0.3, 1.0
D_POST_D, D_PILOT_D, D_POST_H = 4.8, 2.0, 3.0             # M2.5 x 5 straight into plastic
D_LIFT = 0.4                                              # screen board above the floor
STANDOFF = 4.0                                            # C.H.I.P. board above the floor
SKIN = 1.2                                                # thickness left around the ports
FIT = 0.3                                                 # play around the C.H.I.P. board
CX = 14.0                                                 # left edge of the C.H.I.P. board
HPOST_D, PAD, SCREW_HOLE, HEAD_D, HEAD_H, M3_PILOT = 6.5, 1.5, 3.4, 6.6, 2.2, 2.6

W = 2*(HWALL+GAP+UP_W+0.5) + D_W + 1.0                    # the window is centred, so the board sits 0.5 off centre
PX0, PX1 = HWALL+GAP, W-HWALL-GAP
DX = W/2 - D_VA[0] - D_VA[2]/2                            # left edge of the screen board
below = FL + D_LIFT + D_H - D_VA[1] - D_VA[3] - WINDOW_GAP   # case below the window = case above the window
H = 2*below + D_VA[3] + 2*WINDOW_GAP
ZTOP = H - HTOP
DZ = FL + D_LIFT + D_H                                    # top edge of the screen board
PY = GROOVE_Y + 0.15                                      # outer face of the front panel
DY = PY + PANEL_T + D_POST_H                              # front of the screen board
BLOCK = 5.6                                               # depth of the block that holds the front edge of the C.H.I.P.
CYF = DY + D_T + D_BACK + 1.2 + BLOCK + FIT               # front edge of the C.H.I.P. board
CYB = CYF + C_L                                           # its connector edge
D = CYB + 0.2 + BACK_T                                    # depth of the case
CZ = FL + STANDOFF; CZT = CZ + C_T                        # bottom / top of the C.H.I.P. board
cu = lambda u: CX + u
cv = lambda v: CYB - v
HPOSTS = [(7.2, 36.0), (W-7.2, 36.0), (7.2, D-16), (W-7.2, D-16)]
P_X0, P_X1, P_TOP = PX0+UP_W-GROOVE_D+.25, PX1-UP_W+GROOVE_D-.25, ZTOP-.4

# ---------------- helpers ----------------
def box(x0, x1, y0, y1, z0, z1): return M.cube((x1-x0, y1-y0, z1-z0)).translate((x0, y0, z0))
def cyl(x, y, z0, z1, d, n=64): return M.cylinder(z1-z0, d/2, d/2, n).translate((x, y, z0))
def poly(pts, h):
    pts = np.array(pts, float); nxt = np.roll(pts, -1, 0)
    if (pts[:, 0]*nxt[:, 1]-nxt[:, 0]*pts[:, 1]).sum() < 0: pts = pts[::-1]           # counter-clockwise
    return M.extrude(CS([pts]), h)
def along_y(pts, y0, y1): return poly([(x, -z) for x, z in pts], y1-y0).rotate((-90, 0, 0)).translate((0, y0, 0))   # pts = (x, z)
def along_x(pts, x0, x1): return poly(pts, x1-x0).rotate((90, 0, 90)).translate((x0, 0, 0))                          # pts = (y, z)
def cyl_y(x, z, y0, y1, d, n=64): return M.cylinder(y1-y0, d/2, d/2, n).rotate((-90, 0, 0)).translate((x, y0, z))
def union(l): return M.batch_boolean(l, OpType.Add)

# ---------------- platform: floor, back panel, uprights, C.H.I.P. holder ----------------
def make_platform():
    add = [box(PX0, PX1, 0, D, 0, FL), box(PX0, PX1, D-BACK_T, D, 0, ZTOP-.3)]
    g0, g1, web = GROOVE_Y, GROOVE_Y+GROOVE_T, UP_W-GROOVE_D
    up = [(PX0, 0), (PX0+UP_W, 0), (PX0+UP_W, g0), (PX0+web, g0), (PX0+web, g1), (PX0+UP_W, g1), (PX0+UP_W, UP_D), (PX0, UP_D)]
    for pts in (up, [(W-x, y) for x, y in up][::-1]): add.append(poly(pts, ZTOP-.3-FL+.1).translate((0, 0, FL-.1)))
    add.append(box(18, W-18, g1+.05, g1+1.6, FL-.1, FL+1.0))                        # ridge that stops the panel bowing inwards
    for x, y in HPOSTS: add.append(box(max(PX0, x-5), min(PX1, x+5), y-4.4, y+4.4, FL-.1, FL+PAD))
    for x0, x1, dy in ((PX0, PX0+2.5, 9), (PX1-2.5, PX1, 9), (cu(C_W)+5, cu(C_W)+7.5, 12), (84, 86.5, 12)):   # fins against bending
        add.append(along_x([(D-BACK_T-dy, FL-.1), (D-BACK_T+.1, FL-.1), (D-BACK_T+.1, 34), (D-BACK_T-2, 34), (D-BACK_T-dy, 34-(dy-2))], x0, x1))
    # C.H.I.P. holder
    hx, hy = cu(C_HOLE[0]), cv(C_HOLE[1]); wall = D-BACK_T+.1
    add.append(cyl(hx, hy, FL-.1, CZ, 6.4))                                         # screw post
    add.append(box(cu(C_W-10), cu(C_W-.4), cv(2.0), wall, FL-.1, CZ))               # carries the corner with the micro USB
    add.append(box(cu(8), cu(27), CYF-FIT-BLOCK, CYF-FIT, FL-.1, CZT-.15))          # block for the clamp, also stops the board when you plug in
    add.append(box(cu(8), cu(27), CYF-FIT-.1, CYF+1.5, FL-.1, CZ))                  # carries the front edge
    for x0, x1 in ((CX-FIT-2, CX-FIT), (cu(C_W)+FIT, cu(C_W)+FIT+2)):               # side guides
        add.append(box(x0, x1, CYF+2, CYF+12, FL-.1, CZT))
    cut = []
    for x, y in HPOSTS: cut += [cyl(x, y, -1, FL+PAD+1, SCREW_HOLE), cyl(x, y, -1, HEAD_H, HEAD_D)]
    cut.append(cyl(hx, hy, 1.4, CZ+1, D_PILOT_D, 32))
    for u in CLAMP_U: cut.append(cyl(cu(u), CYF-FIT-BLOCK/2, 1.4, CZT+1, D_PILOT_D, 32))
    # ports: a shallow pocket so that thick plugs go in fully, then an opening for each port
    pk = D-BACK_T+SKIN; zb, zt = CZT-3.5, CZT+C_USBA[1]+6.0
    cut.append(along_x([(pk, zb), (D+1, zb), (D+1, zt+(D+1-pk)), (pk, zt)], cu(4.0), cu(44.0)))
    u, z, w, h = C_USBA; cut.append(box(cu(u)-w/2-.4, cu(u)+w/2+.4, D-BACK_T-1, D, CZT-.3, CZT+z+h/2+.5))
    u, z, w, h = C_MICRO; cut.append(box(cu(u)-w/2-.5, cu(u)+w/2+.5, D-BACK_T-1, D, CZT+z-h/2-.4, CZT+z+h/2+.5))
    u, z, d = C_JACK; cut.append(cyl_y(cu(u), CZT+z, D-BACK_T-1, D, d+1.2))
    for i in range(4): cut.append(box(cu(9.5+i*4.6), cu(12.1+i*4.6), cv(47), cv(27), -1, FL+1))     # air for the processor, below the board
    return union(add) - union(cut)

# ---------------- clamp: small bar, two fingers reach over the board where no parts are ----------------
CLAMP_U, FINGER_U, CLAMP_T = (10.0, 25.0), (12.95, 21.6), 1.6
def make_clamp():
    y1 = CYF-FIT; bar = box(cu(8), cu(27), y1-BLOCK, y1, CZT, CZT+CLAMP_T)
    fing = [box(cu(u-.8), cu(u+.8), y1-.1, CYF+1.2, CZT, CZT+CLAMP_T) for u in FINGER_U]
    return union([bar]+fing) - union([cyl(cu(u), y1-BLOCK/2, CZT-1, CZT+5, 2.9, 32) for u in CLAMP_U])

# ---------------- front panel ----------------
def make_front():
    add = [box(P_X0, P_X1, PY, PY+PANEL_T, FL, P_TOP)]
    cut = []
    for x, y in D_HOLES:
        add.append(cyl_y(DX+x, DZ-y, PY+PANEL_T-.1, DY, D_POST_D)); cut.append(cyl_y(DX+x, DZ-y, PY+1.0, DY+1, D_PILOT_D, 32))
    l, t, w, h = D_VA; g, b = WINDOW_GAP, WINDOW_BEVEL
    x0, x1, z0, z1 = DX+l-g, DX+l+w+g, DZ-t-h-g, DZ-t+g
    cut.append(box(x0, x1, PY-1, PY+PANEL_T+1, z0, z1))
    c = lambda k, y: [(x, y, z) for x in (x0-k, x1+k) for z in (z0-k, z1+k)]
    cut.append(M.hull_points(np.array(c(b+.01, PY-.01) + c(0, PY+b))))              # bevel around the window
    return union(add) - union(cut)

# ---------------- hood ----------------
SLOT_W, SLOT_PITCH = 2.6, 5.5
SLOT_X = [cu(C_BUTTON[0])+i*SLOT_PITCH for i in range(6)]                            # the first slot is right above the power button
SLOT_Y = [(cv(C_BUTTON[1])-1.5, 44.0), (48.0, 72.0)]
def make_hood():
    c = 1.8                                                                          # bevel along the two long top edges
    add = [along_y([(0, 0), (W, 0), (W, H-c), (W-c, H), (c, H), (0, H-c)], 0, D) - box(HWALL, W-HWALL, -1, D+1, -1, ZTOP)]
    add.append(box(15, W-15, D-BACK_T-2.6, D-BACK_T-.3, ZTOP-2, ZTOP+.1))            # rib that steadies the back panel
    pb = FL+PAD
    for x, y in HPOSTS:
        add.append(cyl(x, y, pb, ZTOP+.1, HPOST_D))
        xs = (HWALL-.1, x) if x < W/2 else (x, W-HWALL+.1); add.append(box(*xs, y-2, y+2, pb, ZTOP+.1))
    cut = [cyl(x, y, pb-1, pb+12, M3_PILOT, 32) for x, y in HPOSTS]
    for x in SLOT_X:
        for xx in (x, W-x):
            for y0, y1 in SLOT_Y: cut.append(box(xx-SLOT_W/2, xx+SLOT_W/2, y0, y1, ZTOP-1, H+1))
    return union(add) - union(cut)

def make_test(platform):      # small print to try the C.H.I.P.: its holder and the port openings
    keep = box(cu(-3), cu(C_W+3.5), CYF-FIT-BLOCK-1, D, 0, 25)
    lighten = box(cu(7), cu(C_W-6), CYF+4, cv(16), -1, FL+1)
    return (platform ^ keep) - lighten

def bed(m, rot=(0, 0, 0)):    # turn to print position and put it on the bed
    m = m.rotate(rot); b = m.bounding_box(); return m.translate((-b[0], -b[1], -b[2]))
def tris(m):
    g = m.to_mesh(); return np.asarray(g.vert_properties)[:, :3][np.asarray(g.tri_verts)]
def save(path, m):
    t = tris(m).astype("<f4"); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-20
    rec = np.zeros(len(t), dtype=[("n", "<f4", 3), ("t", "<f4", (3, 3)), ("a", "<u2")]); rec["n"], rec["t"] = n, t
    with open(path, "wb") as f: f.write(b"\0"*80+np.uint32(len(t)).tobytes()+rec.tobytes())
    b = m.bounding_box(); print(f"{os.path.basename(path):26s} {b[3]-b[0]:6.1f} x {b[4]-b[1]:5.1f} x {b[5]-b[2]:5.1f} mm  {m.volume()/1000:5.1f} cm3")

platform, clamp, front, hood = make_platform(), make_clamp(), make_front(), make_hood()
PRINT = {"case_platform": bed(platform), "case_front_panel": bed(front, (90, 0, 0)), "case_hood": bed(hood, (180, 0, 0)),
         "chip_clamp": bed(clamp), "test_chip_holder": bed(make_test(platform))}
if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl"); os.makedirs(out, exist_ok=True)
    for n, m in PRINT.items(): save(os.path.join(out, n+".stl"), m)
    print(f"closed case {W:.1f} x {D:.1f} x {H:.1f} mm | below window {below:.2f}, above {H-(DZ-D_VA[1]+WINDOW_GAP):.2f}")
