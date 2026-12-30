"""CH30: void ISW stack — compensated aperture photometry on Planck
SMICA at Mao+17 BOSS void positions. Registered 2026-12-29 pre-data.
dT = mean(T, theta<0.7*thv) - mean(T, 0.7-1.4*thv); nulls = galactic
longitude rotations of the whole void set."""
import numpy as np, healpy as hp

rng = np.random.default_rng(30)
OM = 0.31
C = 299792.458

def DM_comoving(z, n=256):   # comoving distance, flat LCDM, Mpc
    zz = np.linspace(0, z, n)
    E = np.sqrt(OM*(1+zz)**3 + 1-OM)
    return np.trapezoid(C/70.0/E, zz)

# ---- voids ----
V = []
for line in open("voids_mao17.tsv"):
    if line.startswith("#") or not line.strip():
        continue
    c = line.rstrip("\n").split("\t")
    if len(c) < 8:
        continue
    try:
        ra, de, z, reff = float(c[2]), float(c[3]), float(c[4]), float(c[5])
    except ValueError:
        continue
    V.append((ra, de, z, reff))
V = np.array(V)
print(f"voids: {len(V)}")

# ---- map ----
m = hp.read_map("smica.fits", field=0)
nside = hp.get_nside(m)
m = hp.ud_grade(m, 512) * 1e6          # uK
nside = 512
print(f"map loaded, nside {nside}, rms {np.std(m):.1f} uK")

# galactic coords of void centers
theta_eq = np.deg2rad(90 - V[:,1]); phi_eq = np.deg2rad(V[:,0])
rot = hp.Rotator(coord=["C", "G"])
thg, phg = rot(theta_eq, phi_eq)
b_gal = 90 - np.rad2deg(thg)
l_gal = np.rad2deg(phg)

# angular radii
dm = np.array([DM_comoving(z) for z in V[:,2]])
thv = V[:,3] / dm                       # radians (small angle)
ok = (np.abs(b_gal) > 30) & (thv > np.deg2rad(0.2)) & (thv < np.deg2rad(5))
print(f"usable voids (|b|>30, 0.2-5 deg): {ok.sum()}, "
      f"median radius {np.rad2deg(np.median(thv[ok])):.2f} deg")

def stack(lg, bg, tv):
    vals = []
    for li, bi, ti in zip(lg, bg, tv):
        vec = hp.ang2vec(np.deg2rad(90-bi), np.deg2rad(li))
        inner = m[hp.query_disc(nside, vec, 0.7*ti)]
        outer_all = m[hp.query_disc(nside, vec, 1.4*ti)]
        no = len(outer_all); ni = len(inner)
        if ni < 4 or no - ni < 4:
            continue
        if np.max(np.abs(outer_all)) > 500:
            continue
        s_out = (outer_all.sum() - inner.sum()) / (no - ni)
        vals.append(inner.mean() - s_out)
    return np.array(vals)

lg, bg, tv = l_gal[ok], b_gal[ok], thv[ok]
re = V[ok, 3]
obs = stack(lg, bg, tv)
print(f"stacked: {len(obs)} apertures, dT = {obs.mean():+.3f} uK "
      f"(median {np.median(obs):+.3f})")

# nulls: rotate the whole set in galactic longitude
NN = 400
null_means = []
for k in range(NN):
    dl = rng.uniform(20, 340)
    nv = stack((lg + dl) % 360, bg, tv)
    if len(nv) > 0.5*len(obs):
        null_means.append(nv.mean())
null_means = np.array(null_means)
sig = (obs.mean() - null_means.mean()) / null_means.std()
print(f"nulls: {len(null_means)} rotations, mean {null_means.mean():+.3f}, "
      f"std {null_means.std():.3f} uK")
print(f"SIGNAL: {obs.mean():+.3f} uK, significance {sig:+.2f} sigma")

# registered membrane signature: size split
med_r = np.median(re)
big = stack(lg[re >= med_r], bg[re >= med_r], tv[re >= med_r])
sml = stack(lg[re < med_r], bg[re < med_r], tv[re < med_r])
nb = []; ns = []
for k in range(200):
    dl = rng.uniform(20, 340)
    nb.append(stack((lg[re >= med_r]+dl) % 360, bg[re >= med_r], tv[re >= med_r]).mean())
    ns.append(stack((lg[re < med_r]+dl) % 360, bg[re < med_r], tv[re < med_r]).mean())
print(f"\nLARGE voids (Reff>={med_r:.0f} Mpc): {big.mean():+.3f} uK "
      f"({(big.mean()-np.mean(nb))/np.std(nb):+.2f} sig, N={len(big)})")
print(f"SMALL voids: {sml.mean():+.3f} uK "
      f"({(sml.mean()-np.mean(ns))/np.std(ns):+.2f} sig, N={len(sml)})")
np.savez("ch30_result.npz", obs=obs, nulls=null_means, re=re,
         big=big.mean(), sml=sml.mean())
