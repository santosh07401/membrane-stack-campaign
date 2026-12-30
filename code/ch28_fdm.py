"""CH28: f_DM(Re) vs redshift — late-growing halos test.
RC100 (Nestor Shachar+23, Table 3, transcribed) vs SPARC z=0 baseline
at matched stellar mass (log M* 10-11.5, M/L_disk=0.5 at 3.6um).
Registered: ratio f_DM(z~2)/f_DM(z~0) < 0.5 (membrane-reactive)
vs ~0.7-0.9 (LCDM/TNG50)."""
import numpy as np

# RC100: (z, logMstar, fDM(<Re))
rc = np.array([
(0.61,10.85,0.44),(0.63,11.00,0.67),(0.66,11.11,0.14),(0.67,10.76,0.70),
(0.73,10.94,0.06),(0.73, 9.48,0.79),(0.75,11.25,0.20),(0.76, 9.82,0.41),
(0.79,10.77,0.10),(0.80,10.68,0.27),(0.80,10.63,0.36),(0.80,10.59,0.64),
(0.81,10.20,0.38),(0.82,10.93,0.08),(0.82, 9.49,0.70),(0.83,10.37,0.57),
(0.83,10.46,0.60),(0.85,10.73,0.38),(0.91,10.85,0.30),(0.91,10.77,0.50),
(0.91,11.13,0.17),(0.91,10.32,0.53),(0.91,10.71,0.31),(0.91,10.60,0.02),
(0.92,11.11,0.28),(0.99, 9.78,0.74),(1.02,10.31,0.65),(1.02, 9.59,0.74),
(1.02,10.45,0.12),(1.03,10.74,0.59),(1.03,10.80,0.42),(1.12,11.18,0.19),
(1.20,10.97,0.04),(1.23,11.23,0.27),(1.31,10.70,0.52),(1.36,10.57,0.46),
(1.36,10.44,0.35),(1.38,10.82,0.46),(1.40,10.90,0.31),(1.42,10.49,0.14),
(1.42,10.89,0.55),(1.42,10.96,0.15),(1.45,10.65,0.08),(1.48, 9.83,0.28),
(1.50,10.34,0.47),(1.50,11.08,0.13),(1.52,11.07,0.53),(1.53,10.81,0.12),
(1.53,11.33,0.34),(1.53,11.08,0.26),(1.53,10.25,0.19),(1.59,10.72,0.10),
(1.61,10.28,0.27),(1.61,10.61,0.31),(1.62,11.30,0.14),(1.62,11.19,0.06),
(1.65,10.18,0.27),(1.66, 9.90,0.35),(1.66,11.26,0.10),(2.00,10.89,0.56),
(2.02,10.34,0.45),(2.04,10.65,0.45),(2.06,10.76,0.21),(2.10,11.03,0.16),
(2.12,10.55,0.11),(2.13,10.60,0.55),(2.15, 9.92,0.21),(2.16,10.35,0.17),
(2.17,10.40,0.30),(2.17, 9.86,0.74),(2.17,10.60,0.56),(2.18,11.05,0.03),
(2.18,10.39,0.40),(2.19,11.00,0.27),(2.19,11.16,0.19),(2.19,10.60,0.22),
(2.20,10.62,0.04),(2.21,10.30,0.38),(2.22,10.50,0.16),(2.22,10.50,0.40),
(2.22,10.37,0.65),(2.22,10.39,0.41),(2.22,11.00,0.07),(2.24,10.43,0.27),
(2.24,11.08,0.16),(2.26,10.26,0.60),(2.26,10.96,0.06),(2.29, 9.96,0.69),
(2.31,10.57,0.40),(2.31,10.48,0.26),(2.38,11.04,0.24),(2.39,11.50,0.10),
(2.39,11.04,0.03),(2.43,10.59,0.39),(2.44,10.57,0.07),(2.45, 9.87,0.09),
(2.45,10.33,0.28),(2.45, 9.66,0.63),(2.47,10.51,0.08),(2.52,11.05,0.08)])
print(f"RC100 transcribed: {len(rc)} galaxies")

# ---- SPARC z=0 baseline ----
t1 = {}
for line in open("sparc_t1.tsv"):
    if line.startswith("#") or not line.strip():
        continue
    c = line.rstrip("\n").split("\t")
    if len(c) < 20:
        continue
    try:
        t1[c[1].strip()] = (float(c[7]), int(c[19]), float(c[9]), float(c[13]))
        # (inc, Q, L3.6 [1e9 Lsun], Rdisk [kpc])
    except ValueError:
        continue

gal = {}
for line in open("MassModels.mrt"):
    c = line.split()
    if len(c) != 10:
        continue
    try:
        vals = [float(x) for x in c[1:]]
    except ValueError:
        continue
    gal.setdefault(c[0], []).append(vals)

fdm0, ms0 = [], []
for name, rows in gal.items():
    if name not in t1:
        continue
    inc, Q, L36, Rd = t1[name]
    if Q > 2 or inc < 30 or L36 <= 0 or Rd <= 0:
        continue
    lM = np.log10(0.5 * L36 * 1e9)
    if not (10.0 <= lM <= 11.5):
        continue
    a = np.array(rows)
    R, Vobs, Vgas, Vdisk, Vbul = a[:,1], a[:,2], a[:,4], a[:,5], a[:,6]
    Re = 1.68 * Rd
    if Re < R.min() or Re > R.max():
        continue
    vo = np.interp(Re, R, Vobs)
    vb2 = (np.interp(Re, R, Vgas*np.abs(Vgas))
           + 0.5*np.interp(Re, R, Vdisk**2) + 0.7*np.interp(Re, R, Vbul**2))
    f = 1.0 - vb2/vo**2
    if np.isfinite(f):
        fdm0.append(np.clip(f, 0, 1)); ms0.append(lM)
fdm0 = np.array(fdm0)
print(f"SPARC baseline (log M* 10-11.5, Q<=2, i>=30): {len(fdm0)} galaxies")
print(f"  f_DM(Re) z=0: median {np.median(fdm0):.3f} +/- {1.253*np.std(fdm0)/np.sqrt(len(fdm0)):.3f}")

# ---- matched-mass RC100 bins ----
m = (rc[:,1] >= 10.0) & (rc[:,1] <= 11.5)
rcm = rc[m]
print(f"RC100 matched mass: {len(rcm)}")
for zlo, zhi in [(0.6, 1.2), (1.2, 1.9), (1.9, 2.6)]:
    s = rcm[(rcm[:,0] >= zlo) & (rcm[:,0] < zhi)]
    med = np.median(s[:,2])
    err = 1.253*np.std(s[:,2])/np.sqrt(len(s))
    print(f"  z {zlo}-{zhi}: N={len(s):3d} median f_DM = {med:.3f} +/- {err:.3f}")

z0 = np.median(fdm0); z0e = 1.253*np.std(fdm0)/np.sqrt(len(fdm0))
hi = rcm[(rcm[:,0] >= 1.9)]
z2 = np.median(hi[:,2]); z2e = 1.253*np.std(hi[:,2])/np.sqrt(len(hi))
ratio = z2/z0
rerr = ratio*np.sqrt((z2e/z2)**2 + (z0e/z0)**2)
print(f"\nRATIO f_DM(z~2)/f_DM(z~0) = {ratio:.3f} +/- {rerr:.3f}")
print("registered: membrane-reactive < 0.5 | LCDM/TNG50 ~ 0.7-0.9")
np.savez("ch28_result.npz", rc=rc, fdm0=fdm0, ratio=ratio, rerr=rerr)
