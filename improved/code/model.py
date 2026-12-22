"""The multi-sector model of the paper (equations 3 to 6, PDF pages 26 and 27), solved in prices. Imported by step 4.

Sector i makes output from one factor (share alpha_i) and a bundle of intermediates (mix Omega_i.); final demand is a CES
aggregate with shares beta. Shares are those of the initial equilibrium, where every price is 1 and GDP is 1.
theta: factor against bundle; eps: across intermediates; sigma: across final goods. A: productivity after over before.
"""
import numpy as np
from scipy.optimize import root

def ces(shares, p, e):
    """Unit cost of a CES bundle with elasticity e (Cobb-Douglas at e = 1); shares may be a matrix (one bundle a row)."""
    if abs(e - 1) < 1e-12:
        return np.exp(shares @ np.log(p))
    return (shares @ p ** (1 - e)) ** (1 / (1 - e))

class Economy:
    def __init__(s, alpha, Omega, beta, theta=0.5, eps=0.0008, sigma=0.72):
        s.al, s.Om, s.be, s.th, s.ep, s.si = map(np.asarray, (alpha, Omega, beta, theta, eps, sigma))
        n = len(alpha)
        assert np.allclose(s.Om.sum(1), 1) and np.isclose(s.be.sum(), 1)
        s.lam = np.linalg.solve(np.eye(n) - ((1 - s.al)[:, None] * s.Om).T, s.be)      # Domar weights, output over GDP
        s.va = s.lam * s.al                                                            # value-added shares
        assert np.isclose(s.va.sum(), 1)

    def prices(s, w, A, B):
        """Unit costs given factor prices w; A scales output, B scales the factor only (footnote 47)."""
        p = np.ones(len(s.al))
        for _ in range(5000):
            q = ces(s.Om, p, s.ep)
            new = (s.al * (w / B) ** (1 - s.th) + (1 - s.al) * q ** (1 - s.th)) ** (1 / (1 - s.th)) / A if s.th != 1 \
                else (w / B) ** s.al * q ** (1 - s.al) / A
            if np.max(abs(new / p - 1)) < 1e-14:
                return new, ces(s.Om, new, s.ep)
            p = new
        raise RuntimeError('prices did not settle')

    def quantities(s, w, A, B, E):
        """Final demand, output, intermediate use and factor demand when nominal GDP is E."""
        p, q = s.prices(w, A, B)
        P = ces(s.be, p, s.si)
        c = s.be * (p / P) ** (-s.si) * E / P
        cost = p * A                                                                   # cost of the input bundle at A = 1
        a = ((1 - s.al) * (cost / q) ** s.th)[:, None] * s.Om * (q[:, None] / p[None, :]) ** s.ep / A[:, None]
        y = np.linalg.solve(np.eye(len(p)) - a.T, c)
        L = s.al * (cost / (w / B)) ** s.th / (A * B) * y
        return p, P, c, y, a * y[:, None], L

    def solve(s, A, mobile=True, B=None):
        """Real output after over before, with the full equilibrium. Factor supply is fixed: in total, or by sector."""
        A = np.asarray(A, float); B = np.ones_like(A) if B is None else np.asarray(B, float)
        if mobile:
            w = np.ones_like(A)
        else:                                                                          # walk the shock up in ten steps
            x = np.zeros(len(A))
            for t in np.linspace(.1, 1, 10):
                At, Bt = A ** t, B ** t
                def gap(x):
                    w = np.exp(x); E = w @ s.va
                    g = np.log(s.quantities(w, At, Bt, E)[5] / s.va)
                    g[0] = np.log(E)                                                   # numeraire: nominal GDP stays 1
                    return g
                r = root(gap, x, method='hybr', options={'xtol': 1e-13})
                x = r.x
                assert np.max(abs(gap(x))) < 1e-9, np.max(abs(gap(x)))
            w = np.exp(x)
        p, P, c, y, X, L = s.quantities(w, A, B, w @ s.va)
        return (w @ s.va) / P, dict(p=p, w=w, c=c, y=y, X=X, L=L)

    def parts(s, gA, total):
        """Equation 6: direct, input-output multiplier, Baumol."""
        d = float(s.va @ gA); h = float(s.lam @ gA)
        return d, h - d, total - h
