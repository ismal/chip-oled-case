"""Checks chip_case.py with stand-ins for the real parts: collisions, assembly, plugs, screws, printability."""
import sys
import numpy as np
from chip_case import *

ub = lambda u0, u1, v0, v1, z0, z1: box(cu(u0), cu(u1), cv(v1), cv(v0), CZT+z0, CZT+z1)   # box in board coordinates, z from board top
db = lambda x, y, w, h, y0, y1: box(DX+x, DX+x+w, DY+y0, DY+y1, DZ-y-h, DZ-y)
def chip():
    board = poly([(cu(0), cv(3.4)), (cu(3.4), cv(0)), (cu(C_W), cv(0)), (cu(C_W), cv(C_L)), (cu(0), cv(C_L))], C_T).translate((0, 0, CZ)) - cyl(cu(4), cv(4), 0, 50, 3.08)
    p = {"board": board}
    p["socket U13"], p["socket U14"] = ub(.2, 5.3, 9.4, 60.2, 0, C_HEAD_H), ub(35.7, 40.8, 9.4, 60.2, 0, C_HEAD_H)
    pins = [ub(u-.25, u+.25, 10.7+2.54*i-.25, 10.7+2.54*i+.25, -C_T-1.95, -C_T) for u in (1.47, 4.01, 37.0, 39.55) for i in range(20)]
    p["socket pins"] = union(pins)
    u, z, w, h = C_USBA; p["USB-A"] = ub(u-6.6, u+6.6, -.2, 13.4, 0, z+2.9) + ub(u-w/2, u+w/2, -.39, 0, z-h/2, z+h/2)
    p["USB-A legs"] = ub(u-7.8, u-5.8, 9.2, 11.4, -C_T-2.2, 0) + ub(u+5.8, u+7.8, 9.2, 11.4, -C_T-2.2, 0)
    u, z, d = C_JACK; p["audio jack"] = ub(u-3.35, u+3.35, 1.44, 13.5, 0, 5.05) + cyl_y(cu(u), CZT+z, cv(2), cv(-.1), d)
    u, z, w, h = C_MICRO; p["micro USB"] = ub(u-w/2, u+w/2, -.2, 5.2, z-h/2, z+h/2)
    p["battery socket"] = ub(29.6, 35.7, 54, 60.3, 0, 4.9); p["power button"] = ub(6, 11.6, 56.1, 59.8, 0, 2.0)
    p["antenna"] = ub(14.33, 18.65, 57.8, 59.8, 0, 1.3); p["C51"] = ub(19.1, 20.2, 59.0, 59.6, 0, .8); p["R7"] = ub(22.98, 26.0, 57.9, 59.6, 0, .8); p["C48 R45"] = ub(12.1, 13.6, 56, 57.95, 0, .8)
    p["parts below"] = ub(5.6, 35.4, 12, 57.9, -C_T-C_BELOW, -C_T) + ub(9.1, 30.0, 1.0, 12, -C_T-C_BELOW, -C_T) + ub(30.0, 35.0, 5.2, 12, -C_T-1.5, -C_T)
    return p
def screen():
    back = (db(7.5, 2, 86, D_H-4, D_T, D_T+D_BACK))
    return {"screen board": db(0, 0, D_W, D_H, 0, D_T) - union([cyl_y(DX+x, DZ-y, 0, 40, 2.9) for x, y in D_HOLES]), "screen frame": db(*D_FRAME, -D_FRAME_T, 0),
            "screen parts": back, "screen plugs": db(*D_HEADER, D_T, D_T+D_PLUG)}
def screws():
    s = {f"screen screw {i+1}": cyl_y(DX+x, DZ-y, DY+D_T, DY+D_T+1.8, 5.0) for i, (x, y) in enumerate(D_HOLES)}
    s["C.H.I.P. screw"] = cyl(cu(4), cv(4), CZT, CZT+1.8, 5.0)
    for i, u in enumerate(CLAMP_U): s[f"clamp screw {i+1}"] = cyl(cu(u), CYF-FIT-BLOCK/2, CZT+CLAMP_T, CZT+CLAMP_T+1.8, 5.0)
    return s
def cables():      # jumper wires in the GPIO sockets (14 high plug + 5 for the bend), plugs at the back
    c = {"jumpers U14": ub(35.7, 40.8, 9.4, 60.2, C_HEAD_H, C_HEAD_H+19), "jumpers U13": ub(.2, 5.3, 9.4, 60.2, C_HEAD_H, C_HEAD_H+19)}
    y0 = D-BACK_T+SKIN+.05
    u, z, *_ = C_USBA; c["USB-A plug"] = box(cu(u)-8, cu(u)+8, y0, y0+30, CZT+z-4.25, CZT+z+4.25)
    u, z, _ = C_JACK; c["audio plug"] = cyl_y(cu(u), CZT+z, y0, y0+25, 9)
    u, z, *_ = C_MICRO; c["micro USB plug"] = box(cu(u)-5.5, cu(u)+5.5, y0, y0+25, CZT+z-3.75, CZT+z+3.75)
    return c

if __name__ == "__main__":
    bad = []
    def say(ok, text): print("ok  " if ok else "BAD ", text); ok or bad.append(text)
    C, S, R, K = chip(), screen(), screws(), cables()
    parts = {**C, **S, **R, **K}; printed = {"platform": platform, "clamp": clamp, "front panel": front, "hood": hood}
    for n, m in printed.items(): say(len(m.decompose()) == 1 and m.status().name == "NoError", f"{n}: one closed solid")
    hits = [(a, b, round((p ^ q).volume(), 2)) for a, p in printed.items() for b, q in parts.items() if (p ^ q).volume() > .01]
    names = list(printed); hits += [(a, b, round((printed[a] ^ printed[b]).volume(), 2)) for i, a in enumerate(names) for b in names[i+1:] if (printed[a] ^ printed[b]).volume() > .01]
    groups = [C, {**S}, {**{k: v for k, v in R.items()}}, K]
    for i, g in enumerate(groups):
        for h in groups[i+1:]:
            for a, p in g.items():
                for b, q in h.items():
                    if (p ^ q).volume() > .01: hits.append((a, b, round((p ^ q).volume(), 2)))
    pl = list(K.items()); hits += [(a, b) for i, (a, p) in enumerate(pl) for b, q in pl[i+1:] if (p ^ q).volume() > .01]
    say(not hits, f"nothing overlaps {hits or ''}")
    # clearances that matter
    for a, b, need in [("platform", "socket pins", .4), ("platform", "parts below", .3), ("platform", "USB-A legs", .8), ("platform", "USB-A", .15), ("clamp", "C51", .3), ("clamp", "R7", .3), ("clamp", "antenna", .3),
                       ("clamp", "power button", .3), ("hood", "jumpers U14", 1.0), ("hood", "screen board", .25), ("platform", "screen board", .25), ("platform", "screen plugs", 1.0), ("hood", "screen plugs", .8)]:
        g = printed[a].min_gap(parts[b], 10); say(g >= need, f"gap {a} - {b}: {g:.2f} mm (wanted {need})")
    g = min(S["screen parts"].min_gap(clamp, 20), S["screen parts"].min_gap(platform.trim_by_plane((0, 1, 0), 9), 20)); say(g > .8, f"gap screen parts - C.H.I.P. holder: {g:.2f} mm")
    g = R["C.H.I.P. screw"].min_gap(C["USB-A"]+C["socket U13"], 20); say(g > .3, f"gap C.H.I.P. screw head - USB-A / socket: {g:.2f} mm")
    # assembly
    U = lambda d, skip=(): union([v for k, v in d.items() if k not in skip])
    wired = U(C)+U(S)+U(R)+U({k: v for k, v in K.items() if "jumpers" in k})
    m = max(((hood.translate((0, 0, dz)) ^ (platform+front+clamp+wired)).volume()) for dz in np.arange(0, 48, 1.5)); say(m < .01, f"hood goes straight down ({m:.2f})")
    pan = front+U(S)+U({k: v for k, v in R.items() if "screen" in k}); rest = platform+clamp+U(C)+U({k: v for k, v in R.items() if "screen" not in k})
    m = max((pan.translate((0, 0, dz)) ^ rest).volume() for dz in np.arange(0, 48, 1.5)); say(m < .01, f"front panel with screen slides down into the grooves ({m:.2f})")
    ch = U(C); best = None
    for tilt in (4, 6, 8, 10):                    # ports into the wall first, then lower the front edge
        worst = 0
        for a in np.linspace(0, tilt, 9):
            q = ch.translate((0, -CYB, -CZ)).rotate((a*-1, 0, 0)).translate((0, CYB, CZ)); worst = max(worst, (q ^ platform).volume())
        best = worst if best is None else min(best, worst)
    say(best < .3, f"C.H.I.P. tips in, ports first (deepest overlap {best:.2f} mm3)")
    # a plug being pushed in / pulled out must not move the board
    say((U(C).translate((0, -.45, 0)) ^ platform).volume() > .1, "the block stops the board when a plug is pushed in")
    ov = (clamp.translate((0, 0, -.3)) ^ C["board"]).volume()/.3; say(ov > 2, f"clamp presses on the board, contact {ov:.1f} mm2"); say(FINGER_U[0]-.8 > 11.6, "clamp leaves the power button free")
    say((cyl(cu(C_BUTTON[0]), cv(C_BUTTON[1]), CZT+2.1, H+5, 2.2) ^ (hood+clamp+platform+front+U(S))).volume() < .01, "a 2 mm stick reaches the power button through the first slot")
    # ports open through the wall
    for n, (u, z, w, h) in {"USB-A": (C_USBA[0], C_USBA[1], 12.5, 5.2), "micro USB": (C_MICRO[0], C_MICRO[1], 7.0, 2.0), "audio": (C_JACK[0], C_JACK[1], 3.6, 3.6)}.items():
        say((box(cu(u)-w/2, cu(u)+w/2, D-6, D+5, CZT+z-h/2, CZT+z+h/2) ^ (platform+hood)).volume() < .01, f"{n} opening is clear")
    say((db(*D_VA, -20, -D_FRAME_T-.01) ^ (front+hood+platform)).volume() < .01, "whole visible area of the screen is free")
    # screws
    print(f"     thread: screen {5-D_T-0:.1f} of {D_POST_H+PANEL_T-1:.1f} deep | C.H.I.P. {5-C_T:.1f} of {CZ-1.4:.1f} | clamp {5-CLAMP_T:.1f} of {CZT-.15-1.4:.1f} | hood M3x10 {10-(FL+PAD-HEAD_H):.1f} of 12")
    # printing: faces that hang over more than 45 degrees, other than the bed
    for n, m in PRINT.items():
        t = tris(m); nn = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); ar = np.linalg.norm(nn, axis=1)/2; nz = nn[:, 2]/(2*ar+1e-12)
        f = (nz < -.75) & (t[:, :, 2].min(1) > .05); lay = {}
        for z, a in zip(t[f][:, :, 2].min(1).round(1), ar[f]): lay[float(z)] = lay.get(float(z), 0)+a
        base = ar[(nz < -.99) & (t[:, :, 2].max(1) < .01)].sum(); print(f"     {n}: on the bed {base:.0f} mm2; ceilings (height: mm2)", {k: round(v) for k, v in sorted(lay.items()) if v > 3})
    print("\nALL CHECKS PASSED" if not bad else f"\n{len(bad)} PROBLEM(S)"); sys.exit(bool(bad))
