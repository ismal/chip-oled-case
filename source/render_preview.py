"""Draws the preview pictures. Needs matplotlib too."""
import os
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from multiprocessing import Pool
import chip_case as c, check_case as k
def render(objs, elev, azim, W=1000, H=680, near=None):          # small z-buffer renderer
    e, a = np.radians([elev, azim]); f = -np.array([np.cos(e)*np.cos(a), np.cos(e)*np.sin(a), np.sin(e)])
    r = np.array([-np.sin(a), np.cos(a), 0]); u = np.cross(r, f); T = np.concatenate([o for o, _ in objs])
    col = np.concatenate([np.tile(q, (len(o), 1)) for o, q in objs]); P = np.stack([T@r, T@u, T@f], -1)
    R = P.reshape(-1, 3) if near is None else np.array(near, float)@np.stack([r, u, f], -1)
    lo, hi = R.min(0), R.max(0); s = min(W/(hi[0]-lo[0]), H/(hi[1]-lo[1]))*.94; m = (lo+hi)/2
    X, Y, Z = (P[..., 0]-m[0])*s+W/2, H/2-(P[..., 1]-m[1])*s, P[..., 2]
    n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12
    L = -f+.7*u-.5*r; L /= np.linalg.norm(L); sh = .4+.6*np.abs(n@L); img = np.ones((H, W, 3)); zb = np.full((H, W), np.inf)
    for x, y, z, q, b in zip(X, Y, Z, col, sh):
        x0, x1, y0, y1 = max(int(x.min()), 0), min(int(x.max())+1, W-1), max(int(y.min()), 0), min(int(y.max())+1, H-1)
        d = (y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1+1), np.arange(y0, y1+1))
        A = ((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/d; B = ((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/d; w = 1-A-B
        zz = A*z[0]+B*z[1]+w*z[2]; ok = (A >= -1e-6) & (B >= -1e-6) & (w >= -1e-6) & (zz < zb[y0:y1+1, x0:x1+1])
        zb[y0:y1+1, x0:x1+1][ok] = zz[ok]; img[y0:y1+1, x0:x1+1][ok] = np.array(q)*b
    return img
PLAT, FRONT, HOOD, CLAMP = [.78, .82, .86], [.55, .75, .92], [.90, .86, .74], [.93, .45, .35]
def colour(n):
    if "jumper" in n or "plugs" in n: return [.95, .75, .35]
    if n == "board": return [.25, .27, .32]
    if n == "screen board": return [.25, .5, .85]
    if "USB" in n and "plug" not in n or "pins" in n or "screw" in n: return [.85, .80, .62]
    if "plug" in n: return [.55, .55, .6]
    if n == "battery socket": return [.95, .95, .92]
    return [.16, .17, .20]
def lit():      # something to show on the screen
    return [(c.tris(k.db(10.35+3+i*3.7, 23-h, 2.6, h, -k.D_FRAME_T-.05, -k.D_FRAME_T)), [.45, 1, .95]) for i, h in enumerate([4, 7, 11, 9, 14, 12, 8, 10, 15, 13, 9, 6, 11, 14, 10, 7, 5, 9, 6, 3])]
def view(i):
    t = c.tris; pl, fr, hd, cl = (t(c.platform), PLAT), (t(c.front), FRONT), t(c.hood), (t(c.clamp), CLAMP)
    ch = [(t(m), colour(n)) for n, m in k.chip().items()]; sc = [(t(m), colour(n)) for n, m in k.screen().items()]+lit()
    sw = [(t(m), colour(n)) for n, m in k.screws().items()]; al = [pl, fr, cl]+ch+sc+sw
    near = [(x, y, z) for x in (8, 60) for y in (12, 40) for z in (2, 20)]
    return render(*[(al+[(hd, HOOD)], 18, -62), (al+[(hd, HOOD)], 16, 118), (al+[(hd+[0, 0, 55], HOOD)], 26, -58),
                    (al, 62, -80), ([pl, cl], 50, -60), ([pl, cl]+ch+[s for s in sw if 1], 46, -50, 1000, 680, near)][i])
if __name__ == "__main__":
    with Pool(6) as p: imgs = p.map(view, range(6))
    T = ["Closed, front", "Closed, back: USB-A, audio/TV and micro USB (power)", "Hood lifts straight up", "All parts from above", "Bare platform and clamp", "C.H.I.P. holder: one screw at the back, clamp at the front"]
    fig, ax = plt.subplots(3, 2, figsize=(14, 14.6))
    for a, im, s in zip(ax.flat, imgs, T): a.imshow(im); a.set_title(s, fontsize=13); a.axis("off")
    fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images", "preview.png"), dpi=95)
