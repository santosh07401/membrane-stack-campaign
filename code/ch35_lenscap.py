"""CH35 part 3: Planck lensing cap test at the flow apex.
Mean kappa in 19-deg caps at the mid-shell apex (l=287,b=44), the
global V_ext (306,14), and Shapley (312,31), vs 2000 random caps
(|b|>25, mask-weighted). LCDM's missing parent: excess ~ +0.003."""
import numpy as np, healpy as hp, tarfile, os

if not os.path.exists("MV_dat_klm.fits"):
    t = tarfile.open("lensing.tgz")
    names = t.getnames()
    klm_n = [n for n in names if n.endswith("dat_klm.fits") and "/MV/" in n][0]
    mask_n = [n for n in names if n.endswith("mask.fits.gz")][0]
    t.extract(klm_n); t.extract(mask_n)
    os.rename(klm_n, "MV_dat_klm.fits"); os.rename(mask_n, "lens_mask.fits.gz")
    print(f"extracted {klm_n}, {mask_n}")

NS = 256
klm = hp.read_alm("MV_dat_klm.fits")
lmax = hp.Alm.getlmax(len(klm))
fl = np.zeros(lmax+1); fl[8:41] = 1.0
klm = hp.almxfl(klm, fl)
kmap = hp.alm2map(klm, NS)
mask = hp.ud_grade(hp.read_map("lens_mask.fits.gz"), NS)
mask = (mask > 0.5).astype(float)
print(f"kappa map nside {NS}, fsky {mask.mean():.3f}, rms {np.std(kmap[mask>0]):.4f}")

RAD = np.deg2rad(19.0)
def capmean(l, b):
    vec = hp.ang2vec(np.deg2rad(90-b), np.deg2rad(l))
    pix = hp.query_disc(NS, vec, RAD)
    m = mask[pix]
    if m.sum() < 0.35*len(pix):
        return np.nan
    return np.sum(kmap[pix]*m)/m.sum()

targets = [("mid-shell apex (287,44)", 287, 44),
           ("global V_ext (306,14)", 306, 14),
           ("Shapley A3558 (312,31)", 311.98, 30.73)]

rng = np.random.default_rng(35)
rand = []
while len(rand) < 2000:
    l = rng.uniform(0, 360); sb = rng.uniform(-1, 1)
    b = np.degrees(np.arcsin(sb))
    if abs(b) < 25:
        continue
    v = capmean(l, b)
    if np.isfinite(v):
        rand.append(v)
rand = np.array(rand)
print(f"random caps: {len(rand)}, mean {rand.mean():+.5f}, std {rand.std():.5f}")

print(f"\n{'target':28s} {'kappa_cap':>9s} {'excess':>8s} {'sigma':>6s}")
for name, l, b in targets:
    v = capmean(l, b)
    ex = v - rand.mean()
    print(f"{name:28s} {v:+9.5f} {ex:+8.5f} {ex/rand.std():+6.1f}")
print(f"\nLCDM missing-parent prediction toward apex: excess ~ +0.0025 to +0.0036")
np.savez("ch35_result.npz", rand=rand)
