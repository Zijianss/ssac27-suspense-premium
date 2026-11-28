"""Additional robustness checks for the SSAC27 full manuscript.
Run from the repo's scripts/ folder:  python3 robustness_extra.py
Requires: scipy, numpy
Outputs: bootstrap 95% CIs for percent changes, Mann-Whitney tests, leave-one-out pooled tests,
and the Messi / Haliburton Game 7 contrast cases and Silver-card extension.
"""
import csv, os, random
import numpy as np
from scipy import stats

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
def load(f, col_prefix="Days Relative"):
    rows = list(csv.DictReader(open(os.path.join(DATA, f), encoding="utf-8")))
    dc = [k for k in rows[0] if k.startswith(col_prefix)][0]
    out = []
    for r in rows:
        try: out.append((int(r[dc]), float(r["Price (USD)"])))
        except (KeyError, ValueError): pass
    return out
CASES = {"Tatum": "tatum_2024_base_prizm.csv", "SGA": "sga_2025_silver_prizm.csv",
         "Brown": "brown_2024_base_prizm.csv", "Haliburton ECF": "haliburton_2025_ecf_clinch.csv"}
D = {k: load(v) for k, v in CASES.items()}
split = lambda d: (np.array([p for t, p in d if t < 0]), np.array([p for t, p in d if t > 0]))
rng = np.random.default_rng(1)
B = 10000

def boot_pct(pre, post):
    out = np.empty(B)
    for i in range(B):
        a = rng.choice(pre, len(pre)); b = rng.choice(post, len(post))
        out[i] = (b.mean() / a.mean() - 1) * 100
    return np.percentile(out, [2.5, 97.5])

print("Per-case % change, bootstrap 95% CI (10,000 resamples), Mann-Whitney U (two-sided)")
for k, d in D.items():
    pre, post = split(d)
    ch = (post.mean() / pre.mean() - 1) * 100
    lo, hi = boot_pct(pre, post)
    u = stats.mannwhitneyu(post, pre, alternative="two-sided")
    print(f"{k:15s} chg={ch:+.1f}%  CI=[{lo:+.1f}, {hi:+.1f}]  MWU p={u.pvalue:.4f}")

norm = lambda d: [(t, (p - split(d)[0].mean()) / split(d)[0].mean() * 100) for t, p in d]
pool = norm(D["Tatum"]) + norm(D["SGA"])
pre = np.array([x for t, x in pool if t < 0]); post = np.array([x for t, x in pool if t > 0])
bs = np.array([rng.choice(post, len(post)).mean() - rng.choice(pre, len(pre)).mean() for _ in range(B)])
print(f"\nPooled titles: mean diff={post.mean()-pre.mean():+.2f} pp, bootstrap 95% CI=[{np.percentile(bs,2.5):+.2f}, {np.percentile(bs,97.5):+.2f}]")
u = stats.mannwhitneyu(post, pre, alternative="less"); print(f"Pooled Mann-Whitney (one-sided) p={u.pvalue:.5f}")

print("\nLeave-one-case-out (Welch, one-sided, normalized): only Tatum alone / SGA alone")
for k in ("Tatum", "SGA"):
    n = norm(D[k]); a = [x for t, x in n if t < 0]; b = [x for t, x in n if t > 0]
    t, p = stats.ttest_ind(b, a, equal_var=False, alternative="less"); print(f"  {k}: t={t:.2f} one-sided p={p:.4f}")

print("\nBrown vs Tatum post-decline, Mann-Whitney (one-sided)")
bt = [x for t, x in norm(D["Brown"]) if t > 0]; tt = [x for t, x in norm(D["Tatum"]) if t > 0]
print(f"  p={stats.mannwhitneyu(bt, tt, alternative='less').pvalue:.4f}  mean Brown={np.mean(bt):+.1f}%  mean Tatum={np.mean(tt):+.1f}%")

print("\nContrast cases (two-sided Welch)")
for name, f in [("Messi WC final", None), ("Haliburton G7", None)]:
    pass
def contrast(name, rows):
    pre = np.array([p for t, p in rows if t < 0]); post = np.array([p for t, p in rows if t > 0])
    t, p = stats.ttest_ind(post, pre, equal_var=False)
    print(f"  {name}: n={len(pre)}/{len(post)} chg={(post.mean()/pre.mean()-1)*100:+.1f}% t={t:.2f} p={p:.4f}")
for name, f in [("Messi 2018 Prizm WC #1 (PSA 10), 2022 final", "messi_2022_wc_final_contrast.csv"),
                ("Haliburton Silver, Finals G7 (injury confound)", "haliburton_2025_finals_g7_confounded.csv")]:
    contrast(name, load(f))
print("\nSilver-card extension (two-sided Welch)")
for f, nm in [("tatum_2024_silver_extended.csv", "Tatum Silver"), ("sga_2025_silver_extended.csv", "SGA Silver")]:
    contrast(nm, load(f))
