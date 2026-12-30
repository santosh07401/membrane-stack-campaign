"""CH36: the birth axis. Quadrupole/octopole preferred axes from
SMICA vs the river axis (V_ext). Registered 2026-12-30 pre-data."""
import numpy as np, healpy as hp

LMAX = 3

def lb2v(l, b):
    l, b = np.deg2rad(l), np.deg2rad(b)
    return np.array([np.cos(b)*np.cos(l), np.cos(b)*np.sin(l), np.sin(b)])

def axis_angle(v1, v2):
    return np.degrees(np.arccos(np.clip(abs(v1 @ v2), 0, 1)))

def mdisp_axis(alm_l, ell, nside=32):
    npix = hp.nside2npix(nside)
    best_v, best_s = None, -1
    for p in range(npix):
        th, ph = hp.pix2ang(nside, p)
        if th > np.pi/2 + 1e-9:
            continue
        a = alm_l.copy()
        hp.rotate_alm(a, -ph, -th, 0.0, lmax=LMAX)
        s = 0.0
        for mm in range(1, ell+1):
            s += 2*mm*mm*abs(a[hp.Alm.getidx(LMAX, ell, mm)])**2
        if s > best_s:
            best_s, best_v = s, np.array(hp.pix2vec(nside, p))
    return best_v

# ---- self-test: pure |m|=l pattern rotated to a known axis ----
vs = lb2v(140, 35)
e1 = np.cross([0, 0, 1.0], vs); e1 /= np.linalg.norm(e1)
e2 = np.cross(vs, e1)
pixv = np.array(hp.pix2vec(64, np.arange(hp.nside2npix(64)))).T
ct = pixv @ vs
Phi = np.arctan2(pixv @ e2, pixv @ e1)
tst = hp.map2alm((1-ct**2)*np.cos(2*Phi), lmax=LMAX)
vrec = mdisp_axis(tst, 2)
vtrue = lb2v(140, 35)
err = axis_angle(vrec, vtrue)
print(f"self-test: recovered axis {err:.1f} deg from truth "
      f"({'PASS' if err < 4 else 'FAIL - check convention'})")
if err >= 4:
    raise SystemExit("rotation convention failed self-test")

# ---- data ----
m = hp.read_map("smica.fits", field=0)
m = hp.ud_grade(m, 128) * 1e6
alm = hp.map2alm(m, lmax=8)
def extract(ell):
    out = np.zeros(hp.Alm.getsize(LMAX), complex)
    for mm in range(ell+1):
        out[hp.Alm.getidx(LMAX, ell, mm)] = alm[hp.Alm.getidx(8, ell, mm)]
    return out

n2 = mdisp_axis(extract(2), 2)
n3 = mdisp_axis(extract(3), 3)
def v2lb(v):
    l = np.degrees(np.arctan2(v[1], v[0])) % 360
    b = np.degrees(np.arcsin(np.clip(v[2], -1, 1)))
    return l, b
l2, b2 = v2lb(n2); l3, b3 = v2lb(n3)
print(f"\nquadrupole axis: (l,b) = ({l2:.0f}, {b2:.0f})")
print(f"octopole   axis: (l,b) = ({l3:.0f}, {b3:.0f})")

ang23 = axis_angle(n2, n3)
print(f"\nG1 quad-oct angle = {ang23:.1f} deg  "
      f"(chance P = {1-np.cos(np.deg2rad(ang23)):.3f})")

if n2 @ n3 < 0:
    n3s = -n3
else:
    n3s = n3
joint = n2 + n3s
joint /= np.linalg.norm(joint)
lj, bj = v2lb(joint)
print(f"joint axis: (l,b) = ({lj:.0f}, {bj:.0f})")

targets = [("river V_ext (306,14)", 306, 14),
           ("river mid-shell (287,44)", 287, 44),
           ("CMB dipole (264,48)", 264.02, 48.25),
           ("ecliptic pole (96,30)", 96.38, 29.81)]
print(f"\n{'target':28s} {'ang(n2)':>8s} {'ang(n3)':>8s} {'ang(joint)':>10s}")
for name, l, b in targets:
    v = lb2v(l, b)
    print(f"{name:28s} {axis_angle(n2,v):8.1f} {axis_angle(n3,v):8.1f} "
          f"{axis_angle(joint,v):10.1f}")
aj = axis_angle(joint, lb2v(306, 14))
print(f"\nG2 joint-to-river = {aj:.1f} deg (gate: <30; chance P = "
      f"{1-np.cos(np.deg2rad(aj)):.3f})")
np.savez("ch36_result.npz", n2=n2, n3=n3, joint=joint)
