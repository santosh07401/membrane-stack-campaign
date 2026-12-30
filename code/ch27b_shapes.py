"""CH27b: three-shapes rerun with DR4 triple-screen.
Flagged star = has nss_acceleration_astro solution (acc=1) or
|rv_renormalised_gof| > 4 (SB wobble). Drop pairs with EITHER
component flagged. Registered prediction: triples -> rise dies
without statistics collapse; gravity -> rise survives."""
import numpy as np
from astropy.io import fits

rng = np.random.default_rng(273)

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
k = (mg_t > 2) & (mg_t < 16); mg_t, ms_t = mg_t[k], ms_t[k]

hdu = fits.open("wb_catalog.fits.gz", memmap=False)
d = hdu[1].data
cols = {c.name.lower(): c.name for c in hdu[1].columns}
def col(*names):
    for n in names:
        if n.lower() in cols:
            return np.asarray(d[cols[n.lower()]], dtype=float)
    raise KeyError(names)

par1, par2 = col("parallax1"), col("parallax2")
pmra1, pmra2 = col("pmra1"), col("pmra2")
pmde1, pmde2 = col("pmdec1"), col("pmdec2")
epmra1, epmra2 = col("pmra_error1"), col("pmra_error2")
epmde1, epmde2 = col("pmdec_error1"), col("pmdec_error2")
g1, g2 = col("phot_g_mean_mag1"), col("phot_g_mean_mag2")
rchance = col("R_chance_align")
try:
    s_au = col("sep_au")
except KeyError:
    s_au = col("pairdistance")*3600.0*(1000.0/par1)
ruwe1, ruwe2 = col("ruwe1"), col("ruwe2")
btype = d[cols["binary_type"]]
is_msms = np.char.strip(btype.astype(str)) == "MSMS"
sid1 = np.asarray(d[cols["source_id1"]], dtype=np.int64)
sid2 = np.asarray(d[cols["source_id2"]], dtype=np.int64)

dist = 1000.0/par1
MG1 = g1 + 5*np.log10(par1) - 10
MG2 = g2 + 5*np.log10(par2) - 10
m1 = 10**np.interp(MG1, mg_t, np.log10(ms_t))
m2 = 10**np.interp(MG2, mg_t, np.log10(ms_t))
mtot = m1 + m2
vc = 29.785*np.sqrt(mtot/s_au)
dmu = np.sqrt((pmra1-pmra2)**2 + (pmde1-pmde2)**2)
dv = 4.74047e-3*dmu*dist
sdv = 4.74047e-3*dist*np.sqrt(((pmra1-pmra2)**2*(epmra1**2+epmra2**2)
      + (pmde1-pmde2)**2*(epmde1**2+epmde2**2))/np.maximum(dmu,1e-12)**2)
aN = 5.93e-3*mtot/s_au**2
vt = dv/vc
laN = np.log10(aN)

base = (rchance < 0.1) & (dist < 200) & is_msms \
     & (MG1 > 4) & (MG1 < 14) & (MG2 > 4) & (MG2 < 14) \
     & (par1 > 0) & (par2 > 0) & (sdv < 0.2) & (s_au > 50) \
     & (ruwe1 < 1.2) & (ruwe2 < 1.2)

# ---- DR4 flags ----
acc = {}; rvgof = {}
for line in open("ch27b_flags.tsv"):
    p = line.rstrip("\n").split("\t")
    if len(p) < 4:
        continue
    try:
        s = int(p[0]); a = int(p[3])
        g = float(p[2])
    except ValueError:
        continue
    acc[s] = max(acc.get(s, 0), a)
    if np.isfinite(g):
        rvgof[s] = g
print(f"flags loaded: {len(acc)} stars, {sum(acc.values())} with acceleration solutions, "
      f"{len(rvgof)} with rv gof")

def lookup(sids, table, default):
    return np.array([table.get(int(s), default) for s in sids])

acc1 = lookup(sid1, acc, -1)   # -1 = not queried / not in DR4
acc2 = lookup(sid2, acc, -1)
gof1 = np.abs(lookup(sid1, rvgof, 0.0))
gof2 = np.abs(lookup(sid2, rvgof, 0.0))
covered = base & (acc1 >= 0) & (acc2 >= 0)
flagged = (acc1 == 1) | (acc2 == 1)
rvflag = (gof1 > 4) | (gof2 > 4)
print(f"base {base.sum()} | both components screened {covered.sum()} | "
      f"acc-flagged pairs {np.sum(covered & flagged)} | rv-flagged {np.sum(covered & rvflag)}")

def mc_vt(n, superthermal=False):
    u = rng.random(n)
    e = u**(1/3) if superthermal else np.sqrt(u)
    M = rng.random(n)*2*np.pi
    E = M.copy()
    for _ in range(40):
        E -= (E - e*np.sin(E) - M)/(1 - e*np.cos(E))
    x, y = np.cos(E)-e, np.sqrt(1-e**2)*np.sin(E)
    r = 1 - e*np.cos(E)
    vx, vy = -np.sin(E)/r, np.sqrt(1-e**2)*np.cos(E)/r
    u1, u2, u3 = rng.random((3, n))
    q = np.stack([np.sqrt(1-u1)*np.sin(2*np.pi*u2), np.sqrt(1-u1)*np.cos(2*np.pi*u2),
                  np.sqrt(u1)*np.sin(2*np.pi*u3), np.sqrt(u1)*np.cos(2*np.pi*u3)])
    def rot(px, py, pz):
        w, xq, yq, zq = q
        return ((1-2*(yq**2+zq**2))*px + 2*(xq*yq-zq*w)*py + 2*(xq*zq+yq*w)*pz,
                2*(xq*yq+zq*w)*px + (1-2*(xq**2+zq**2))*py + 2*(yq*zq-xq*w)*pz, None)
    px, py, _ = rot(x, y, np.zeros_like(x))
    qx, qy, _ = rot(vx, vy, np.zeros_like(vx))
    s_proj = np.sqrt(px**2+py**2)
    return np.sqrt(qx**2+qy**2)*np.sqrt(s_proj)

def run(sel, vtcut, label, superthermal=False):
    VT = mc_vt(400_000, superthermal)
    edges = np.arange(-11.5, -6.9, 0.5)
    out = []
    for lo in edges[:-1]:
        m = sel & (laN >= lo) & (laN < lo+0.5) & np.isfinite(vt)
        n = m.sum()
        if n < 40:
            continue
        vto, vco, sdvo = vt[m], vc[m], sdv[m]
        REP = 20
        idx = rng.integers(0, len(VT), (REP, n))
        v_mod = VT[idx]*vco[None, :]
        ang = rng.random((REP, n))*2*np.pi
        nx = rng.normal(0, sdvo[None, :]/np.sqrt(2), (REP, n))
        ny = rng.normal(0, sdvo[None, :]/np.sqrt(2), (REP, n))
        dvm = np.sqrt((v_mod*np.cos(ang)+nx)**2 + (v_mod*np.sin(ang)+ny)**2)
        vtm = dvm/vco[None, :]
        med_o = np.median(vto[vto < vtcut])
        med_m = np.median(vtm[vtm < vtcut])
        bs = []
        for _ in range(500):
            i = rng.integers(0, n, n)
            v = vto[i]; v = v[v < vtcut]
            bs.append(np.median(v))
        out.append((lo+0.25, n, med_o/med_m, np.std(bs)/med_m))
    out = np.array(out)
    ctrl = out[out[:,0] > -9.0]; deep = out[out[:,0] < -10.5]
    c = np.average(ctrl[:,2], weights=1/ctrl[:,3]**2)
    ce = 1/np.sqrt(np.sum(1/ctrl[:,3]**2))
    dp = np.average(deep[:,2], weights=1/deep[:,3]**2)
    de = 1/np.sqrt(np.sum(1/deep[:,3]**2))
    boost = dp/c; berr = boost*np.sqrt((de/dp)**2+(ce/c)**2)
    print(f"{label:38s} N_deep={int(deep[:,1].sum()):5d} boost={boost:.3f}+/-{berr:.3f} "
          f"({(boost-1)/berr:+.1f} sig)")
    return out

print("\n--- CH27b: DR4 acceleration-cleaned three shapes ---")
run(covered, 1.5, "screened sample, no cleaning (ref)")
r_clean = run(covered & ~flagged, 1.5, "acc-cleaned")
run(covered & ~flagged & ~rvflag, 1.5, "acc + rv cleaned")
run(covered & flagged, 1.5, "FLAGGED pairs only (poison control)")
run(covered & ~flagged & ~rvflag, 1.5, "cleaned + superthermal MC", superthermal=True)
run(covered & ~flagged & ~rvflag & (dist < 125), 1.5, "cleaned + d<125")
print("\nper-bin, acc+rv cleaned:")
for row in run(covered & ~flagged & ~rvflag, 1.5, "(table)"):
    print(f"  logaN {row[0]:+5.2f}  N {int(row[1]):5d}  ratio {row[2]:.3f}+/-{row[3]:.3f}")
np.savez("ch27b_result.npz", clean=r_clean)

ipd1 = col("ipd_frac_multi_peak1"); ipd2 = col("ipd_frac_multi_peak2")
print("\n--- blind-window screen: ipd_frac_multi_peak (0.1-1 arcsec tertiaries) ---")
run(covered & ~flagged & ~rvflag & (ipd1 == 0) & (ipd2 == 0), 1.5, "acc+rv+ipd cleaned")
run(covered & ~flagged & ~rvflag & (ipd1 == 0) & (ipd2 == 0), 1.5,
    "ALL screens + superthermal MC", superthermal=True)
run(covered & (ipd1 > 2) | (ipd2 > 2), 1.5, "ipd-flagged only (poison control 2)")
