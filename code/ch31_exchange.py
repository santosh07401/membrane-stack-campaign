"""CH31: one exchange rate Q for two sectors (registered 2026-12-29).
rho_de(a) = rho_de0 [1 + Q (1 - D^2/D0^2)]; Q>0 = push->pull, DE declining; CPL-project -> Q_DESI.
Q_fDM from CH28's excess late DM assembly. Corollary lives iff both
signs positive and 1-sigma intervals overlap."""
import numpy as np

Om0, Ode0, Odm0 = 0.315, 0.685, 0.265
a = np.linspace(0.02, 1.0, 4000)
E = np.sqrt(Om0*a**-3 + 1-Om0)
integ = np.cumsum(1.0/(a*E)**3)*(a[1]-a[0])
D = 2.5*Om0*E*integ; D /= D[-1]

W0, SW0, WA, SWA, RHO = -0.752, 0.057, -0.86, 0.22, -0.85
def mahal(w0, wa):
    z1, z2 = (w0-W0)/SW0, (wa-WA)/SWA
    return (z1**2 + z2**2 - 2*RHO*z1*z2)/(1-RHO**2)

def cpl(w):
    sel = a >= 0.5
    X = np.vstack([np.ones(sel.sum()), 1-a[sel]]).T
    return np.linalg.lstsq(X, w[sel], rcond=None)[0]

Qs = np.linspace(-0.95, 0.95, 381)
chi2 = []
for Q in Qs:
    rho = 1 + Q*(1 - D**2)
    if rho.min() <= 0.02:
        chi2.append(np.inf); continue
    w = -1 - (1/3)*np.gradient(np.log(rho), np.log(a))
    w0, wa = cpl(w)
    chi2.append(mahal(w0, wa))
chi2 = np.array(chi2)
ib = np.argmin(chi2)
Qb = Qs[ib]
in1 = Qs[chi2 <= chi2[ib]+1]
in2 = Qs[chi2 <= chi2[ib]+4]
rho = 1 + Qb*(1 - D**2)
w = -1 - (1/3)*np.gradient(np.log(rho), np.log(a))
w0b, wab = cpl(w)
print(f"Q_DESI = {Qb:+.3f}  (1 sig [{in1.min():+.3f}, {in1.max():+.3f}], "
      f"2 sig [{in2.min():+.3f}, {in2.max():+.3f}])")
print(f"  at best Q: (w0, wa) = ({w0b:+.3f}, {wab:+.3f}), "
      f"chi2 = {chi2[ib]:.1f} ({np.sqrt(chi2[ib]):.1f} sig from DESI)")
print(f"  Lambda (Q=0): chi2 = {mahal(-1,0):.1f} (4.4 sig)")
print(f"  delta chi2 vs Lambda: {mahal(-1,0)-chi2[ib]:+.1f}")

# Q from CH28
R_obs, R_err = 0.614, 0.105
R_tng, R_tng_hw = 0.80, 0.10
X = (R_tng - R_obs)/R_tng
Xe = np.sqrt(R_err**2 + R_tng_hw**2)/R_tng
a2 = 1/3.0
D2 = np.interp(a2, a, D)**2
fac = (Ode0/Odm0)*(1 - D2)
Qf = X/fac; Qfe = Xe/fac
print(f"\nX_obs (excess late DM assembly, z~2) = {X:.3f} +/- {Xe:.3f}")
print(f"Q_fDM = {Qf:+.3f} +/- {Qfe:.3f}   (D^2(z=2)/D0^2 = {D2:.3f}, factor {fac:.2f})")

lo1, hi1 = in1.min(), in1.max()
overlap = (Qf - Qfe <= hi1) and (Qf + Qfe >= lo1)
same_sign = (Qb > 0) == (Qf > 0) and Qb != 0
print(f"\nsign(Q_DESI) = {'+' if Qb>0 else '-'}, sign(Q_fDM) = {'+' if Qf>0 else '-'}")
print(f"1-sigma overlap: {overlap}")
print(f"VERDICT: {'COROLLARY LIVES' if (same_sign and overlap and Qb>0) else 'EXCHANGE COROLLARY DIES (registered rule)'}")
np.savez("ch31_result.npz", Qs=Qs, chi2=chi2, Qb=Qb, Qf=Qf, Qfe=Qfe)
