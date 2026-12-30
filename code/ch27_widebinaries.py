"""CH27: wide-binary three-shapes test (Newton / MOND / membrane).

Registered 2026-12-29 in dipsearch/LOG.md BEFORE data arrived.
Statistic: vt = dv_sky / sqrt(G Mtot / s_proj), median per a_N bin,
divided by a pair-matched Newtonian Monte Carlo (thermal e, random
orientation/phase, per-pair velocity noise, same vt<1.5 tail cut).
"""
import numpy as np
from astropy.io import fits

rng = np.random.default_rng(27)

# ---------- mass-magnitude relation (Pecaut-Mamajek) ----------
mg_t, ms_t = [], []
for line in open("eem_table.txt"):
    c = line.split()
    if len(c) < 31 or not c[0].endswith("V") or line.startswith("#"):
        continue
    try:
        mg = float(c[13]); msun = float(c[30])
    except ValueError:
        continue
    mg_t.append(mg); ms_t.append(msun)
mg_t = np.array(mg_t); ms_t = np.array(ms_t)
o = np.argsort(mg_t); mg_t, ms_t = mg_t[o], ms_t[o]
keep = (mg_t > 2.0) & (mg_t < 16.0)
mg_t, ms_t = mg_t[keep], ms_t[keep]
print(f"mass relation: {len(mg_t)} anchor points, M_G {mg_t.min():.1f}..{mg_t.max():.1f}")

def mass_of_MG(MG):
    return 10**np.interp(MG, mg_t, np.log10(ms_t))

# ---------- catalog ----------
hdu = fits.open("wb_catalog.fits.gz", memmap=False)
d = hdu[1].data
cols = {c.name.lower(): c.name for c in hdu[1].columns}
def col(*names):
    for n in names:
        if n.lower() in cols:
            return np.asarray(d[cols[n.lower()]], dtype=float)
    raise KeyError(names)

par1 = col("parallax1"); par2 = col("parallax2")
pmra1, pmra2 = col("pmra1"), col("pmra2")
pmde1, pmde2 = col("pmdec1"), col("pmdec2")
epmra1, epmra2 = col("pmra_error1"), col("pmra_error2")
epmde1, epmde2 = col("pmdec_error1"), col("pmdec_error2")
g1, g2 = col("phot_g_mean_mag1"), col("phot_g_mean_mag2")
rchance = col("R_chance_align")
try:
    s_au_cat = col("sep_au")
    theta_as = None
except KeyError:
    s_au_cat = None
    try:
        theta_as = col("sep_arcsec", "pairdistance_arcsec")
    except KeyError:
        theta_as = col("pairdistance") * 3600.0   # deg -> arcsec
try:
    ruwe1, ruwe2 = col("ruwe1"), col("ruwe2")
    has_ruwe = True
except KeyError:
    has_ruwe = False
try:
    btype = d[cols["binary_type"]]
    is_msms = np.char.strip(btype.astype(str)) == "MSMS"
except KeyError:
    is_msms = np.ones(len(par1), bool)
print(f"catalog rows: {len(par1)}  (ruwe available: {has_ruwe})")

dist = 1000.0 / par1                       # pc
MG1 = g1 + 5*np.log10(par1) - 10
MG2 = g2 + 5*np.log10(par2) - 10
m1, m2 = mass_of_MG(MG1), mass_of_MG(MG2)
mtot = m1 + m2
s_au = s_au_cat if s_au_cat is not None else theta_as * dist
vc = 29.785 * np.sqrt(mtot / s_au)         # km/s
dmu = np.sqrt((pmra1-pmra2)**2 + (pmde1-pmde2)**2)
dv = 4.74047e-3 * dmu * dist               # km/s
sdv = 4.74047e-3 * dist * np.sqrt(
    ((pmra1-pmra2)**2*(epmra1**2+epmra2**2) +
     (pmde1-pmde2)**2*(epmde1**2+epmde2**2)) / np.maximum(dmu, 1e-12)**2)
aN = 5.93e-3 * mtot / s_au**2              # m/s^2

sel = (rchance < 0.1) & (dist < 200) & is_msms \
    & (MG1 > 4) & (MG1 < 14) & (MG2 > 4) & (MG2 < 14) \
    & (par1 > 0) & (par2 > 0) & (sdv < 0.2) & (s_au > 50)
if has_ruwe:
    sel &= (ruwe1 < 1.2) & (ruwe2 < 1.2)
print(f"pass cuts: {sel.sum()}")
vt = dv / vc

# ---------- universal Newtonian vt Monte Carlo ----------
def mc_orbits(n):
    e = np.sqrt(rng.random(n))                       # thermal
    M = rng.random(n) * 2*np.pi
    E = M.copy()
    for _ in range(40):
        E -= (E - e*np.sin(E) - M) / (1 - e*np.cos(E))
    # a=1, GM=1
    x, y = np.cos(E)-e, np.sqrt(1-e**2)*np.sin(E)
    r = 1 - e*np.cos(E)
    vx, vy = -np.sin(E)/r, np.sqrt(1-e**2)*np.cos(E)/r
    # random 3D orientation: rotate orbital plane by random rotation
    u1, u2, u3 = rng.random((3, n))
    q = np.stack([np.sqrt(1-u1)*np.sin(2*np.pi*u2), np.sqrt(1-u1)*np.cos(2*np.pi*u2),
                  np.sqrt(u1)*np.sin(2*np.pi*u3),  np.sqrt(u1)*np.cos(2*np.pi*u3)])
    def rot(px, py, pz):
        w, xq, yq, zq = q
        rx = (1-2*(yq**2+zq**2))*px + 2*(xq*yq-zq*w)*py + 2*(xq*zq+yq*w)*pz
        ry = 2*(xq*yq+zq*w)*px + (1-2*(xq**2+zq**2))*py + 2*(yq*zq-xq*w)*pz
        rz = 2*(xq*zq-yq*w)*px + 2*(yq*zq+xq*w)*py + (1-2*(xq**2+yq**2))*pz
        return rx, ry, rz
    px, py, pz = rot(x, y, np.zeros_like(x))
    qx, qy, qz = rot(vx, vy, np.zeros_like(vx))
    s_proj = np.sqrt(px**2 + py**2)                  # sky = xy plane
    v_sky = np.sqrt(qx**2 + qy**2)
    return v_sky * np.sqrt(s_proj)                   # vt, universal

VT_MC = mc_orbits(400_000)
print(f"MC universal vt: median {np.median(VT_MC):.3f}")

# ---------- binned three-shapes comparison ----------
edges = np.arange(-11.5, -6.9, 0.5)
laN = np.log10(aN)
print(f"\n{'bin log aN':>12s} {'N':>6s} {'<s>kAU':>7s} {'ratio':>6s} {'+/-':>5s}")
rows = []
for lo in edges[:-1]:
    hi = lo + 0.5
    m = sel & (laN >= lo) & (laN < hi) & np.isfinite(vt)
    n = m.sum()
    if n < 50:
        continue
    vto, vco, sdvo = vt[m], vc[m], sdv[m]
    # pair-matched noisy MC (20 draws per pair)
    REP = 20
    idx = rng.integers(0, len(VT_MC), (REP, n))
    v_mod = VT_MC[idx] * vco[None, :]
    nx = rng.normal(0, sdvo[None, :]/np.sqrt(2), (REP, n))
    ny = rng.normal(0, sdvo[None, :]/np.sqrt(2), (REP, n))
    # add noise vectorially: model velocity along random direction
    ang = rng.random((REP, n)) * 2*np.pi
    dvm = np.sqrt((v_mod*np.cos(ang)+nx)**2 + (v_mod*np.sin(ang)+ny)**2)
    vtm = dvm / vco[None, :]
    tail_o = vto < 1.5
    tail_m = vtm < 1.5
    med_o = np.median(vto[tail_o])
    med_m = np.median(vtm[tail_m])
    ratio = med_o / med_m
    bs = []
    for _ in range(1000):
        i = rng.integers(0, n, n)
        v = vto[i]; v = v[v < 1.5]
        bs.append(np.median(v))
    err = np.std(bs) / med_m
    rows.append((lo+0.25, n, np.mean(s_au[m])/1e3, ratio, err))
    print(f"{lo:+5.1f}..{hi:+5.1f} {n:6d} {np.mean(s_au[m])/1e3:7.2f} {ratio:6.3f} {err:5.3f}")

rows = np.array(rows)
ctrl = rows[rows[:,0] > -9.0]
deep = rows[rows[:,0] < -10.5]
if len(ctrl) and len(deep):
    c = np.average(ctrl[:,3], weights=1/ctrl[:,4]**2)
    ce = 1/np.sqrt(np.sum(1/ctrl[:,4]**2))
    dp = np.average(deep[:,3], weights=1/deep[:,4]**2)
    de = 1/np.sqrt(np.sum(1/deep[:,4]**2))
    boost = dp/c
    berr = boost*np.sqrt((de/dp)**2+(ce/c)**2)
    print(f"\ncontrol (aN>1e-9): {c:.3f}+/-{ce:.3f} | deep (aN<1e-10.5): {dp:.3f}+/-{de:.3f}")
    print(f"deep/control boost = {boost:.3f} +/- {berr:.3f}")
    print(f"Newton/membrane predict 1.00 | MOND-like ~1.2")
    print(f"distance from flat: {(boost-1)/berr:+.1f} sigma | from MOND x1.2: {(boost-1.2)/berr:+.1f} sigma")
np.savez("ch27_result.npz", rows=rows)
