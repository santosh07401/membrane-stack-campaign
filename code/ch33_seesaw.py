#!/usr/bin/env python3
"""CH33: the seesaw test. Pantheon+ Hubble residuals vs line-of-sight
density from completeness-weighted 2MRS. Registered 2026-12-30.
env-DE: slope d(dmu)/d(delta) < 0; Lambda: 0."""
import numpy as np

C = 299792.458
OM = 0.315

# ---- Pantheon+ ----
lines = open("data/pantheon_plus.dat").read().strip().split("\n")
hdr = lines[0].split()
ix = {k: i for i, k in enumerate(hdr)}
rows = [l.split() for l in lines[1:]]
def colf(name):
    return np.array([float(r[ix[name]]) for r in rows])
zHD, zCMB = colf("zHD"), colf("zCMB")
mu, mue = colf("MU_SH0ES"), colf("MU_SH0ES_ERR_DIAG")
iscal = colf("IS_CALIBRATOR")
ra, dec = colf("RA"), colf("DEC")
sel = (iscal == 0) & (zHD > 0.01) & (zHD < 0.06) & (mue > 0)
print(f"Pantheon+ SNe in 0.01<zHD<0.06, non-calibrator: {sel.sum()}")

def mu_model(z):
    out = np.zeros_like(z)
    for i, zi in enumerate(z):
        zz = np.linspace(0, zi, 200)
        E = np.sqrt(OM*(1+zz)**3 + 1-OM)
        dc = np.trapezoid(C/70.0/E, zz)
        out[i] = 5*np.log10((1+zi)*dc) + 25
    return out

# equatorial -> galactic unit vectors
def eq2gal_vec(ra_deg, dec_deg):
    ar, dr = np.deg2rad(ra_deg), np.deg2rad(dec_deg)
    v_eq = np.column_stack([np.cos(dr)*np.cos(ar), np.cos(dr)*np.sin(ar), np.sin(dr)])
    M = np.array([[-0.0548755604, -0.8734370902, -0.4838350155],
                  [ 0.4941094279, -0.4448296300,  0.7469822445],
                  [-0.8676661490, -0.1980763734,  0.4559837762]])
    return v_eq @ M.T

# ---- 2MRS with completeness weights (flows8 recipe) ----
def read_tsv(path, cols):
    lines2 = [l for l in open(path) if not l.startswith("#") and l.strip()]
    h = lines2[0].rstrip("\n").split("\t")
    cx = {c: h.index(c) for c in cols}
    out = {c: [] for c in cols}
    for l in lines2[1:]:
        p = l.rstrip("\n").split("\t")
        if len(p) < len(h):
            continue
        try:
            vals = [float(p[cx[c]]) for c in cols]
        except ValueError:
            continue
        for c, v in zip(cols, vals):
            out[c].append(v)
    return {c: np.array(v) for c, v in out.items()}

H0L = 74.6
tm = read_tsv("data/2mrs.tsv", ["GLON", "GLAT", "Kcmag", "cz"])
ok2 = (tm["cz"] > 100) & (tm["Kcmag"] > 0)
l2, b2 = tm["GLON"][ok2], tm["GLAT"][ok2]
APL, APB = 264.02, 48.25
czc = tm["cz"][ok2] + 369.8*(np.sin(np.deg2rad(b2))*np.sin(np.deg2rad(APB)) +
      np.cos(np.deg2rad(b2))*np.cos(np.deg2rad(APB))*np.cos(np.deg2rad(l2-APL)))
d2 = np.clip(czc/H0L, 1.0, None)
s2 = d2 < 240
l2, b2, d2 = l2[s2], b2[s2], d2[s2]
bins = np.arange(0, 250, 10)
cnt, _ = np.histogram(d2, bins=bins)
dc_ = 0.5*(bins[:-1]+bins[1:])
dens = cnt/(dc_**2+1)
ref = np.median(dens[(dc_ > 20) & (dc_ < 60)])
phi = np.clip(dens/ref, 0.02, 1.5)
wcomp = np.clip(1.0/phi[np.clip(np.digitize(d2, bins)-1, 0, len(phi)-1)], 1, 20)
g2 = np.column_stack([np.cos(np.deg2rad(b2))*np.cos(np.deg2rad(l2)),
                      np.cos(np.deg2rad(b2))*np.sin(np.deg2rad(l2)),
                      np.sin(np.deg2rad(b2))])
pos2 = g2*d2[:, None]
print(f"2MRS galaxies (d<240): {len(d2)}")

def los_density(nhat, dsn):
    out = np.zeros(len(nhat))
    for i, (n, ds) in enumerate(zip(nhat, dsn)):
        along = pos2 @ n
        perp2 = (pos2**2).sum(1) - along**2
        m = (along > 10) & (along < min(ds, 220)) & (perp2 < 400)
        out[i] = wcomp[m].sum() / max(min(ds, 220)-10, 1)
    return out

for ztag, zz in [("zHD", zHD), ("zCMB", zCMB)]:
    s = sel & (zz > 0.01)
    nh = eq2gal_vec(ra[s], dec[s])
    dsn = zz[s]*C/H0L
    dmu = mu[s] - mu_model(zz[s])
    D = los_density(nh, dsn)
    # normalize by distance-matched median -> delta
    med = np.zeros_like(D)
    qz = np.quantile(dsn, np.linspace(0, 1, 6))
    for k in range(5):
        m = (dsn >= qz[k]) & (dsn <= qz[k+1])
        med[m] = np.median(D[m])
    delta = D/med - 1
    w = 1/mue[s]**2
    dmu = dmu - np.sum(w*dmu)/np.sum(w)
    A = np.column_stack([delta, np.ones_like(delta)])
    p = np.linalg.solve(A.T @ (A*w[:, None]), A.T @ (w*dmu))
    rng = np.random.default_rng(33)
    bs = []
    for _ in range(2000):
        i = rng.integers(0, len(delta), len(delta))
        try:
            bs.append(np.linalg.solve(A[i].T @ (A[i]*w[i][:, None]),
                                      A[i].T @ (w[i]*dmu[i]))[0])
        except np.linalg.LinAlgError:
            pass
    e = np.std(bs)
    print(f"\n[{ztag}] N={s.sum()}, delta range {np.percentile(delta,5):+.2f}.."
          f"{np.percentile(delta,95):+.2f}")
    print(f"  slope d(dmu)/d(delta) = {p[0]:+.4f} +/- {e:.4f} mag "
          f"({p[0]/e:+.1f} sig)  [env-DE wants NEGATIVE]")
np.savez("ch33_result.npz", slope=p[0], err=e)
