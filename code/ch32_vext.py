#!/usr/bin/env python3
"""CH32 — the V_ext trial (K2). Shell-wise residual bulk flow:
amplitude convergence + alignment with the visible dipole.
H_ours: shrinks with depth, drifts toward g-hat.
H_foreign (A2 push tier): stable >=150 km/s beyond 200 Mpc,
stable direction, >60 deg from g-hat. Registered 2026-12-30."""
import numpy as np

H0, RMAX, SOFT = 74.6, 200.0, 2.0
exec(open("flows.py").read().split("# ---------- 2MRS flux dipole")[0]
     .replace('print(f"CF4 usable galaxies: {good.sum():,}")', ""))

tm = read_tsv("data/2mrs.tsv", ["GLON", "GLAT", "Kcmag", "cz"])
ok2 = (tm["cz"] > 100) & (tm["Kcmag"] > 0)
l2, b2 = tm["GLON"][ok2], tm["GLAT"][ok2]
APL, APB = 264.02, 48.25
czc = tm["cz"][ok2] + 369.8 * (
    np.sin(np.deg2rad(b2)) * np.sin(np.deg2rad(APB)) +
    np.cos(np.deg2rad(b2)) * np.cos(np.deg2rad(APB)) *
    np.cos(np.deg2rad(l2 - APL)))
d2 = np.clip(czc / H0, 1.0, None)
sel2 = d2 < RMAX
l2, b2, d2 = l2[sel2], b2[sel2], d2[sel2]
K = tm["Kcmag"][ok2][sel2]
L = 10 ** (-0.4 * K) * d2 ** 2
bins = np.arange(0, RMAX + 10, 10)
cnt, _ = np.histogram(d2, bins=bins)
dc = 0.5 * (bins[:-1] + bins[1:])
dens = cnt / (dc ** 2 + 1)
ref = np.median(dens[(dc > 20) & (dc < 60)])
phi = np.clip(dens / ref, 0.02, 1.5)
wcomp = 1.0 / phi[np.clip(np.digitize(d2, bins) - 1, 0, len(phi) - 1)]
wgt = L * np.clip(wcomp, 1, 20)
r2v = np.column_stack([np.cos(np.deg2rad(b2)) * np.cos(np.deg2rad(l2)),
                       np.cos(np.deg2rad(b2)) * np.sin(np.deg2rad(l2)),
                       np.sin(np.deg2rad(b2))])
pos2 = r2v * d2[:, None]

# visible-gravity dipole g-hat (1/r^2 luminosity-weighted, from origin)
gvec = ((wgt / d2**2)[:, None] * r2v).sum(0)
gl, gb = vec_to_lb(gvec)
print(f"2MRS visible dipole g-hat: l={gl:.1f} b={gb:.1f}")

# 2MRS-predicted radial velocity for ALL usable CF4 (no RMAX cut on CF4)
use = good & (d < 450)
posc = rhat[use] * d[use][:, None]
upred = np.zeros(use.sum())
CH = 800
for i0 in range(0, use.sum(), CH):
    P = posc[i0:i0 + CH]
    dr = pos2[None, :, :] - P[:, None, :]
    rr = np.sqrt((dr ** 2).sum(-1) + SOFT ** 2)
    ker = wgt[None, :] / rr ** 3
    vv = (ker[:, :, None] * dr).sum(1)
    upred[i0:i0 + CH] = (vv * rhat[use][i0:i0 + CH]).sum(1)
upred *= 1.0 / np.median(np.abs(upred))

uu, dd, rh, su = u[use], d[use], rhat[use], sig_u[use]
w = 1.0 / su ** 2

# global beta from full fit (beta, V(3), monopole)
A = np.column_stack([upred, rh, dd])
M = A.T @ (A * w[:, None]); y = A.T @ (w * uu)
p = np.linalg.solve(M, y)
beta = p[0]
Vg = p[1:4]
lg_, bg_ = vec_to_lb(Vg)
cosg = Vg @ gvec / np.linalg.norm(Vg) / np.linalg.norm(gvec)
print(f"global fit: beta={beta:.3f}, V_ext={np.linalg.norm(Vg):.0f} km/s "
      f"-> l={lg_:.0f} b={bg_:.0f}, angle to g-hat {np.degrees(np.arccos(cosg)):.0f} deg")

rng = np.random.default_rng(32)
ures = uu - beta * upred
shells = [(20, 100), (100, 200), (200, 400)]
print(f"\n{'shell Mpc':>12s} {'N':>6s} {'|V|':>5s} {'err':>4s} "
      f"{'l':>5s} {'b':>5s} {'ang(g)':>6s} {'ang(Vglob)':>9s}")
res = []
for lo, hi in shells:
    s = (dd >= lo) & (dd < hi)
    n = s.sum()
    As = np.column_stack([rh[s], dd[s]])
    ws = w[s]
    Ms = As.T @ (As * ws[:, None]); ys = As.T @ (ws * ures[s])
    ps = np.linalg.solve(Ms, ys)
    V = ps[:3]
    bs = []
    for _ in range(500):
        i = rng.integers(0, n, n)
        Ab, wb, ub = As[i], ws[i], ures[s][i]
        try:
            pb = np.linalg.solve(Ab.T @ (Ab * wb[:, None]), Ab.T @ (wb * ub))
            bs.append(pb[:3])
        except np.linalg.LinAlgError:
            pass
    bs = np.array(bs)
    Verr = np.std(np.linalg.norm(bs, axis=1))
    lv, bv = vec_to_lb(V)
    ang_g = np.degrees(np.arccos(np.clip(V @ gvec /
            (np.linalg.norm(V)*np.linalg.norm(gvec)), -1, 1)))
    ang_V = np.degrees(np.arccos(np.clip(V @ Vg /
            (np.linalg.norm(V)*np.linalg.norm(Vg)), -1, 1)))
    print(f"{lo:5d}-{hi:<5d} {n:6d} {np.linalg.norm(V):5.0f} {Verr:4.0f} "
          f"{lv:5.0f} {bv:5.0f} {ang_g:6.0f} {ang_V:9.0f}")
    res.append((lo, hi, n, np.linalg.norm(V), Verr, lv, bv, ang_g, ang_V))

inner, outer = res[0], res[-1]
conv = outer[3] / inner[3]
converr = conv * np.sqrt((outer[4]/outer[3])**2 + (inner[4]/inner[3])**2)
print(f"\nconvergence ratio |V|(200-400)/|V|(20-100) = {conv:.2f} +/- {converr:.2f}")
print(f"H_ours wants << 1; H_foreign wants ~1 with |V|outer >= 150 km/s")
print(f"outer shell: {outer[3]:.0f} +/- {outer[4]:.0f} km/s, "
      f"{outer[7]:.0f} deg from visible dipole")
np.savez("ch32_result.npz", res=np.array(res), beta=beta, Vg=Vg, gvec=gvec)
