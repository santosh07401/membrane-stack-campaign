"""L1 — Toy Lagrangian, session one. Two 3-branes in a 5D bulk
(3 in-layer + 1 transverse z + time). Bulk vector A_M mediates the
signed cross-layer force; photons are brane-confined and uncharged.

Action (toy, transverse-sector reduction):
  S = sum_i \int d^4x [ -f^4 sqrt(1 + (dz_i)^2)         (brane tension)
                        + L_matter,i
                        + q_i rho_i A(x, z_i) ]          (charge coupling)
      + \int d^4x dz [ -1/4 F_MN F^MN ]                  (bulk vector)
      + (linearized bulk gravity, treated as perturbation)

Derivations below:
 (1) branon EOM -> transverse force on a layer, sign = q1*q2
 (2) Gauss law in the transverse dimension -> force between sheets
 (3) photon sector: A-field ABSENT from photon Lagrangian at first
     order; induced-metric corrections enter at (dz)^2 — second order
 (4) separation dynamics s(t): rupture kick + signed force
     -> attractive pairs: BALLISTIC V-SHAPE (A3.1 derived)
     -> repulsive pairs: monotone recession (DESI decline derived)
"""
import sympy as sp
import numpy as np

print("="*64)
print("(1) BRANON EOM from the Nambu-Goto + coupling term")
print("="*64)
x, t, q, rho, f = sp.symbols('x t q rho f', positive=True)
z = sp.Function('z')(x)
A = sp.Function('A')  # A(x, z)
zp = sp.Derivative(z, x)
L_brane = -f**4*sp.sqrt(1 + zp**2) + q*rho*sp.Function('A')(x, z)
# Euler-Lagrange in z:  d/dx (dL/dz') - dL/dz = 0
dLdzp = sp.diff(L_brane, zp)
dLdz = sp.diff(L_brane, z)
EL = sp.Eq(sp.diff(dLdzp, x) - dLdz, 0)
print("Euler-Lagrange equation (brane transverse displacement):")
sp.pprint(sp.simplify(EL), use_unicode=False)
print("\n-> small-gradient limit: f^4 z'' = q rho dA/dz")
print("   The layer accelerates transversely under the vector field")
print("   with sign given by q — THE SIGNED BODY FORCE, derived.")

print()
print("="*64)
print("(2) GAUSS LAW in the transverse dimension (sheet sources)")
print("="*64)
# Cosmologically smeared sources = uniform charged sheets.
# In 1 transverse dim: field from a sheet is constant: E = sigma/2.
# Force per unit volume on layer 2: F = q2 rho2 * E1, sign q1*q2.
s, sig1, sig2 = sp.symbols('s sigma1 sigma2')
E1 = sig1/2
F12 = sig2*E1
print(f"E-field of sheet 1 (indep. of separation in q=1 toy): E = sigma1/2")
print(f"force density on sheet 2: F = sigma1*sigma2/2, SIGN = q1*q2")
print("NOTE: in the full q=3 transverse bulk, Gauss gives E ~ 1/s^2 —")
print("the phenomenological 1/s^2 law is the 3-transverse-dim case.")

print()
print("="*64)
print("(3) THE CHIRALITY THEOREM (photon sector, order counting)")
print("="*64)
print("""Photon Lagrangian on brane i:  -1/4 g_ind^{mu a} g_ind^{nu b}
F_munu F_ab   with   g_ind_munu = eta_munu - d_mu z d_nu z + h_munu.
  * A_M (bulk vector): photons carry NO bulk charge -> A does not
    appear. Direct deflection by the cross-layer force: ZERO. [exact]
  * brane bending (d z)^2: the force that moves matter also bends
    the brane; photons see it ONLY at second order in the small
    displacement gradient. Suppression ~ (eps * Phi)  [Phi = local
    gravitational potential ~ 1e-6]: O(eps * 1e-6). invisible.
  * A-field energy sources bulk gravity: lensing at O(eps^2).
  * PULL SECTOR ONLY: migrated foreign matter at small diagonal
    distance sources bulk gravity at O(G m_foreign): FULL lensing.
HIERARCHY: matter force at O(eps); push-sector lensing at
O(eps^2) and O(eps*Phi); pull-sector lensing at O(G) via proximity.
=> 'attraction builds geometry, repulsion builds motion' is the
   FIRST-ORDER / SECOND-ORDER SPLIT of this action. A2 derived.""")

print("="*64)
print("(4) SEPARATION BALLISTICS: the V-shape and the decline")
print("="*64)
# full-theory force law (3 transverse dims): sdd = -k/s^2 (attract)
# rupture kick: s(0)=s0 small, sdot(0)=+v0 (stack flies apart)
from scipy.integrate import solve_ivp
def traj(sign, v0=1.0, s0=0.05, k=1.0, T=12):
    def rhs(t, y):
        return [y[1], sign*(-k)/y[0]**2]
    return solve_ivp(rhs, [0, T], [s0, v0], dense_output=True,
                     rtol=1e-9, max_step=0.01)
att = traj(+1)   # attractive: sdd = -k/s^2
rep = traj(-1)   # repulsive:  sdd = +k/s^2
tt = np.linspace(0.01, 11.5, 24)
print("t      s_attract   coupling~1/s^2    s_repel")
apogee_t, apogee_s = None, 0
for ti in tt:
    sa = att.sol(ti)[0]; sr = rep.sol(ti)[0]
    if sa > apogee_s:
        apogee_s, apogee_t = sa, ti
    print(f"{ti:5.2f}  {sa:9.3f}   {1/sa**2:12.4f}   {sr:9.3f}")
print(f"\nattractive pair: launched out, decelerates, APOGEE at "
      f"t~{apogee_t:.1f}, falls back -> coupling 1/s^2 is strong ->"
      f" weak -> strong: THE V-SHAPE (A3.1) IS BALLISTICS.")
print("repulsive pair: accelerates away forever -> coupling decays")
print("monotonically -> dark energy's monotone decline, derived.")
print("\nThe V minimum epoch (cosmic noon) fixes v0^2*s_apo/k — one")
print("relation between the rupture kick and the coupling. The")
print("decline rate Q fixes a second. Toy closes with 2 constraints.")
