"""Distributions and tests used by analyze.py, in the standard library (no scipy needed).

Incomplete beta and gamma follow Numerical Recipes (continued fractions); p-values are two-sided.
"""
from __future__ import annotations

import math
from statistics import NormalDist

_N = NormalDist()


def _betacf(a, b, x):
    tiny, qab, qap, qam = 1e-300, a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c if abs(1 + aa / c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c if abs(1 + aa / c) > tiny else tiny
        de = d * c
        h *= de
        if abs(de - 1) < 3e-14:
            break
    return h


def betainc(a, b, x):
    """Regularised incomplete beta I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def gammainc_upper(a, x):
    """Regularised upper incomplete gamma Q(a, x)."""
    if x <= 0:
        return 1.0
    if x < a + 1:
        s, term, n = 1 / a, 1 / a, a
        for _ in range(1000):
            n += 1
            term *= x / n
            s += term
            if abs(term) < abs(s) * 1e-15:
                break
        return 1 - s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    tiny = 1e-300
    b = x + 1 - a
    c, d = 1 / tiny, 1 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1 / (d if abs(d) > tiny else tiny)
        c = b + an / c
        c = c if abs(c) > tiny else tiny
        de = d * c
        h *= de
        if abs(de - 1) < 1e-15:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def t_sf2(t, df):
    """Two-sided p for Student's t."""
    return betainc(df / 2, 0.5, df / (df + t * t))


def t_ppf(q, df):
    """Quantile of Student's t (bisection on the CDF)."""
    lo, hi = -1e3, 1e3
    for _ in range(200):
        mid = (lo + hi) / 2
        cdf = 1 - t_sf2(mid, df) / 2 if mid > 0 else t_sf2(mid, df) / 2
        if cdf < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def chi2_sf(x, df):
    return gammainc_upper(df / 2, x / 2)


def f_sf(f, d1, d2):
    if f <= 0:
        return 1.0
    return betainc(d2 / 2, d1 / 2, d2 / (d2 + d1 * f))


def norm_sf2(z):
    return 2 * (1 - _N.cdf(abs(z)))


# ---------------------------------------------------------------- descriptive

def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    if len(xs) < 2:
        return float("nan")
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def quantile(xs, q):
    """Type 7 (Excel, R default)."""
    s = sorted(xs)
    if not s:
        return float("nan")
    h = (len(s) - 1) * q
    lo = math.floor(h)
    return s[lo] + (h - lo) * (s[min(lo + 1, len(s) - 1)] - s[lo])


def skewness(xs):
    n = len(xs)
    if n < 3:
        return 0.0
    m, s = mean(xs), sd(xs)
    if s == 0:
        return 0.0
    return n / ((n - 1) * (n - 2)) * sum(((x - m) / s) ** 3 for x in xs)


# ---------------------------------------------------------------- tests

def welch(a, b):
    """Welch's t-test: (t, df, p, difference a−b, 95% CI)."""
    ma, mb, va, vb, na, nb = mean(a), mean(b), sd(a) ** 2, sd(b) ** 2, len(a), len(b)
    se = math.sqrt(va / na + vb / nb)
    if se == 0:
        return 0.0, na + nb - 2, 1.0, ma - mb, (ma - mb, ma - mb)
    t = (ma - mb) / se
    df = (va / na + vb / nb) ** 2 / ((va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1))
    q = t_ppf(0.975, df)
    return t, df, t_sf2(t, df), ma - mb, (ma - mb - q * se, ma - mb + q * se)


def anova(groups):
    allx = [x for g in groups for x in g]
    gm = mean(allx)
    ssb = sum(len(g) * (mean(g) - gm) ** 2 for g in groups)
    ssw = sum((x - mean(g)) ** 2 for g in groups for x in g)
    d1, d2 = len(groups) - 1, len(allx) - len(groups)
    if ssw == 0 or d2 <= 0:
        return float("nan"), d1, d2, float("nan")
    f = (ssb / d1) / (ssw / d2)
    return f, d1, d2, f_sf(f, d1, d2)


def _ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    ties = []
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        r = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[order[k]] = r
        if j > i:
            ties.append(j - i + 1)
        i = j + 1
    return ranks, ties


def mann_whitney(a, b):
    """(U, z, p) with tie correction and continuity correction (normal approximation)."""
    na, nb = len(a), len(b)
    ranks, ties = _ranks(list(a) + list(b))
    ra = sum(ranks[:na])
    u = ra - na * (na + 1) / 2
    mu = na * nb / 2
    n = na + nb
    tie = sum(t ** 3 - t for t in ties)
    var = na * nb / 12 * ((n + 1) - tie / (n * (n - 1)))
    if var <= 0:
        return u, 0.0, 1.0
    z = (abs(u - mu) - 0.5) / math.sqrt(var)
    return u, z, norm_sf2(max(z, 0))


def kruskal(groups):
    allx = [x for g in groups for x in g]
    ranks, ties = _ranks(allx)
    n = len(allx)
    h, i = 0.0, 0
    for g in groups:
        r = ranks[i:i + len(g)]
        i += len(g)
        h += sum(r) ** 2 / len(g)
    h = 12 / (n * (n + 1)) * h - 3 * (n + 1)
    c = 1 - sum(t ** 3 - t for t in ties) / (n ** 3 - n) if n > 1 else 1
    h = h / c if c else h
    df = len(groups) - 1
    return h, df, chi2_sf(h, df)


def chi_square(table):
    """Pearson chi-square without continuity correction: (chi2, df, p, smallest expected)."""
    rows = [sum(r) for r in table]
    cols = [sum(c) for c in zip(*table)]
    n = sum(rows)
    chi, emin = 0.0, float("inf")
    for i, r in enumerate(table):
        for j, o in enumerate(r):
            e = rows[i] * cols[j] / n if n else 0
            emin = min(emin, e)
            if e > 0:
                chi += (o - e) ** 2 / e
    df = (len([r for r in rows if r]) - 1) * (len([c for c in cols if c]) - 1)
    return chi, df, chi2_sf(chi, df) if df > 0 else 1.0, emin


def fisher_2x2(a, b, c, d):
    """Two-sided Fisher exact p (sum of tables no more likely than the observed one)."""
    r1, r2, c1 = a + b, c + d, a + c
    n = r1 + r2

    def logp(x):
        return (math.lgamma(r1 + 1) + math.lgamma(r2 + 1) + math.lgamma(c1 + 1) + math.lgamma(n - c1 + 1)
                - math.lgamma(n + 1) - math.lgamma(x + 1) - math.lgamma(r1 - x + 1)
                - math.lgamma(c1 - x + 1) - math.lgamma(r2 - c1 + x + 1))
    lo, hi = max(0, c1 - r2), min(r1, c1)
    obs = logp(a)
    p = sum(math.exp(logp(x)) for x in range(lo, hi + 1) if logp(x) <= obs + 1e-7)
    return min(1.0, p)


def risk_measures(a, b, c, d):
    """Exposed: a events, b none; unexposed: c events, d none. RR, OR and risk difference with 95% CI
    (log method for RR and OR, Wald for the difference; 0.5 added to every cell when one is zero)."""
    z = _N.inv_cdf(0.975)
    out = {}
    if 0 in (a, b, c, d):
        a, b, c, d = a + 0.5, b + 0.5, c + 0.5, d + 0.5
        out["corrected"] = True
    r1, r0 = a / (a + b), c / (c + d)
    rr = r1 / r0
    se = math.sqrt(1 / a - 1 / (a + b) + 1 / c - 1 / (c + d))
    out["rr"] = (rr, rr * math.exp(-z * se), rr * math.exp(z * se))
    orr = (a * d) / (b * c)
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    out["or"] = (orr, orr * math.exp(-z * se), orr * math.exp(z * se))
    rd = r1 - r0
    se = math.sqrt(r1 * (1 - r1) / (a + b) + r0 * (1 - r0) / (c + d))
    out["rd"] = (rd, rd - z * se, rd + z * se)
    out["risk_exposed"], out["risk_unexposed"] = r1, r0
    return out
