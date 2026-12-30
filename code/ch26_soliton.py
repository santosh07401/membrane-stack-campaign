"""CH26: soliton-core scaling test on SPARC dwarfs.

Deformation-DM (branon-soliton) prediction: r_c * Vflat = hbar/m_eff,
one m_eff for all galaxies -> slope(log rc, log V) = -1, low scatter.
Registered 2026-12-29 in dipsearch/LOG.md before this script ran.
"""
import numpy as np
from scipy.optimize import curve_fit

G = 4.300917e-6  # kpc (km/s)^2 / Msun

# ---- Table 1: inclination, quality, Vflat ----
t1 = {}
for line in open("sparc_t1.tsv"):
    if line.startswith("#") or not line.strip():
        continue
    c = line.rstrip("\n").split("\t")
    if len(c) < 20:
        continue
    try:
        name = c[1].strip()
        inc = float(c[7]); Q = int(c[19])
        vflat = float(c[17]); evflat = float(c[18])
    except ValueError:
        continue
    t1[name] = (inc, Q, vflat, evflat)
print(f"Table1 galaxies: {len(t1)}")

# ---- mass models ----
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
print(f"MassModels galaxies: {len(gal)}")

def vhalo2(r, rho0, rc):
    return 4*np.pi*G*rho0*rc**2 * (1.0 - (rc/r)*np.arctan(r/rc))

results = []
nsel = 0
for name, rows in gal.items():
    if name not in t1:
        continue
    inc, Q, vflat, evflat = t1[name]
    a = np.array(rows)
    R, Vobs, eV, Vgas, Vdisk, Vbul = a[:,1], a[:,2], a[:,3], a[:,4], a[:,5], a[:,6]
    if Q > 2 or inc < 30 or len(R) < 6 or vflat <= 0 or vflat > 120:
        continue
    nsel += 1
    vb2 = Vgas*np.abs(Vgas) + 0.5*Vdisk**2 + 0.7*Vbul**2
    eVc = np.clip(eV, 2.0, None)

    def model(r, lrho0, lrc):
        return np.sqrt(np.clip(vb2 + vhalo2(r, 10**lrho0, 10**lrc), 0, None))

    try:
        popt, pcov = curve_fit(model, R, Vobs, p0=[7.5, 0.0], sigma=eVc,
                               bounds=([4.0, -2.0], [10.5, 2.0]), maxfev=20000)
    except Exception:
        continue
    lrho0, lrc = popt
    rc = 10**lrc
    erc_dex = np.sqrt(pcov[1,1])
    chi2r = np.sum(((model(R, *popt)-Vobs)/eVc)**2) / max(len(R)-2, 1)
    # QC: fractional rc error <50% (~0.18 dex), core resolved inside data
    if erc_dex > 0.18 or rc >= R.max() or rc <= 1.05*10**-2:
        continue
    # m_eff = hbar/(rc*V) in eV
    m_ev = 1.054571817e-34/(rc*3.0857e19*vflat*1e3)*5.609588e35
    results.append((name, vflat, rc, erc_dex, chi2r, m_ev))

res = np.array([(r[1], r[2], r[3], r[5]) for r in results])
print(f"selected dwarfs: {nsel}, pass fit+QC: {len(results)}")
lv, lrc = np.log10(res[:,0]), np.log10(res[:,1])

# slope with bootstrap
A = np.vstack([lv, np.ones_like(lv)]).T
slope, icpt = np.linalg.lstsq(A, lrc, rcond=None)[0]
rng = np.random.default_rng(26)
bs = []
for _ in range(5000):
    i = rng.integers(0, len(lv), len(lv))
    bs.append(np.linalg.lstsq(A[i], lrc[i], rcond=None)[0][0])
bs = np.array(bs)
print(f"\nslope d(log rc)/d(log V) = {slope:+.2f} +/- {np.std(bs):.2f}")
print(f"soliton prediction: -1.00 | distance: {abs(slope+1)/np.std(bs):.1f} sigma")
print(f"CDM-feedback-like (>=0)? {'YES' if slope - 2*np.std(bs) > 0 else 'not at 2sig'}")

lm = np.log10(res[:,3])
print(f"\nimplied m_eff: median {10**np.median(lm):.2e} eV, scatter {np.std(lm):.2f} dex (registered gate: <0.5 dex)")
print(f"m_eff range: {res[:,3].min():.2e} .. {res[:,3].max():.2e} eV")

order = np.argsort(res[:,0])
print(f"\n{'galaxy':14s} {'Vflat':>6s} {'rc kpc':>7s} {'+/-dex':>6s} {'chi2r':>6s} {'m_eff eV':>9s}")
for i in order:
    r = results[i]
    print(f"{r[0]:14s} {r[1]:6.1f} {r[2]:7.2f} {r[3]:6.2f} {r[4]:6.1f} {r[5]:9.2e}")
np.savez("ch26_result.npz", res=res, names=[r[0] for r in results],
         slope=slope, slope_err=np.std(bs))
