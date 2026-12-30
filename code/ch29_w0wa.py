"""CH29: the w0-wa locus of structure-tracking push dark energy.
rho_push ∝ D(a)^2, D = linear growth factor (LCDM background approx,
Om0=0.315). w(a) = -1 - (1/3) dln(rho)/dlna = -1 - (2/3) f(a).
CPL-project over z in [0,1]; Mahalanobis vs DESI DR2+CMB+DESY5
Gaussian approx (w0=-0.752+/-0.057, wa=-0.86+/-0.22, rho=-0.85).
Also: max push admixture fraction x at 2 sigma."""
import numpy as np

Om0 = 0.315
a = np.linspace(0.02, 1.0, 4000)
E2 = Om0*a**-3 + (1-Om0)
E = np.sqrt(E2)
# growth factor D(a) = 5/2 Om0 E(a) int_0^a da'/(a' E)^3
integ = np.cumsum(1.0/(a*E)**3) * (a[1]-a[0])
D = 2.5*Om0*E*integ
D /= D[-1]
f = np.gradient(np.log(D), np.log(a))          # growth rate
Oma = Om0*a**-3/E2
print(f"check: f(a=1)={f[-1]:.3f} vs Om^0.55={Oma[-1]**0.55:.3f}")

# pure push DE: rho ∝ D^2 -> w(a) = -1 - (2/3) f
w_pure = -1 - (2/3)*f

def cpl_fit(w, zmax=1.0):
    sel = a >= 1/(1+zmax)
    X = np.vstack([np.ones(sel.sum()), 1-a[sel]]).T
    c = np.linalg.lstsq(X, w[sel], rcond=None)[0]
    return c[0], c[1]

w0p, wap = cpl_fit(w_pure)
print(f"\nPURE push DE locus: w0 = {w0p:.3f}, wa = {wap:.3f}  (no free parameters)")

# DESI DR2 + CMB + DESY5 Gaussian approximation
W0, SW0 = -0.752, 0.057
WA, SWA = -0.86, 0.22
RHO = -0.85
def mahal(w0, wa):
    z1, z2 = (w0-W0)/SW0, (wa-WA)/SWA
    c2 = (z1**2 + z2**2 - 2*RHO*z1*z2)/(1-RHO**2)
    return c2, np.sqrt(c2)

c2p, sp = mahal(w0p, wap)
c2l, sl = mahal(-1.0, 0.0)
print(f"pure push vs DESI: chi2 = {c2p:.1f}  ({sp:.1f} sigma equivalent)")
print(f"Lambda     vs DESI: chi2 = {c2l:.1f}  ({sl:.1f} sigma equivalent)")

# admixture: rho_DE = (1-x) rho_L + x rho_L (D/D0)^2
print(f"\n{'x_push':>7s} {'w0':>7s} {'wa':>7s} {'sigma':>6s}")
xs = np.linspace(0, 1, 101)
best = None
xmax2 = 0
for x in xs:
    rho = (1-x) + x*D**2
    w = -1 - (1/3)*np.gradient(np.log(rho), np.log(a))
    w0x, wax = cpl_fit(w)
    c2, s = mahal(w0x, wax)
    if s <= 2.0:
        xmax2 = x
    if best is None or c2 < best[3]:
        best = (x, w0x, wax, c2, s)
    if x in (0.0, 0.1, 0.2, 0.3, 0.5, 1.0):
        print(f"{x:7.2f} {w0x:+7.3f} {wax:+7.3f} {s:6.1f}")
print(f"\nmax push fraction allowed at 2 sigma: x = {xmax2:.2f}")
print(f"best-fit x = {best[0]:.2f} (sigma {best[4]:.1f}) — "
      f"data pulls toward {'zero' if best[0] < 0.05 else best[0]}")
np.savez("ch29_result.npz", w0p=w0p, wap=wap, c2p=c2p, c2l=c2l, xmax2=xmax2)
