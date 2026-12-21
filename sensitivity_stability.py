"""
Stability of the 1 °C inlet-air cooling response (Delta T_LIMIT) across data subsets.

Part 1  (--part dataset2) : chronological halves of Dataset 2 (2.csv) + seed noise floor (Section 7.5)
                            -> 5 inputs, as in Table 9. The 'strict filter' pool (N = 1238) is the one reported in the paper.
Part 2  (--part diurnal ) : day (08-18 h) vs night (22-04 h), main dataset  -> 6 inputs, as in Sections 5-7
Part 3  (--part table9  ) : reproduces the chronological 80/20 test of Table 9
Part 4  (--part life    ) : Monte Carlo propagation and break-even analysis of the creep-life scenarios (Section 8, Table 16);
                            needs no data files

Run:  python sensitivity_stability.py --part all --data_dir .  [--seeds 11 22 33 44 55]
Files needed in data_dir: 1_final.csv, 2.csv
"""
import argparse, itertools, warnings
import numpy as np, pandas as pd
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
warnings.filterwarnings("ignore")

K = 1.182                                   # Eq. (4): T_LIMIT = T_INTERDUCT + K (T_EXIT - T_INLET)
VX5 = ['INLET TEMP', 'PT 132', 'TT29', 'PT 131', 'TT34']              # inputs used for Dataset 2 (Table 9)
VX6 = ['INLET TEMP', 'FLOW', 'PT 132', 'TT29', 'PT 131', 'TT34']      # inputs used for the main dataset
VY = ['INTERDUCT TEMP AVR', 'EXIT TEMP']

def make_mlp(seed, shuffle):
    return MLPRegressor(hidden_layer_sizes=(200, 100, 50, 20), activation='relu', solver='adam',
                        alpha=1e-4, batch_size=100, learning_rate='adaptive', learning_rate_init=1e-4,
                        early_stopping=True, validation_fraction=0.15, max_iter=10000,
                        random_state=seed, shuffle=shuffle)

def mad_filter(d, cols, th=3.5):
    for c in cols:
        med = d[c].median(); m = (d[c] - med).abs().median()
        if m != 0:
            d = d[0.6745 * (d[c] - med).abs() <= th * m]
    return d

def fit(train, inputs, seeds, shuffle):
    sc = StandardScaler().fit(train[inputs]); ms = []
    for s in seeds:
        m = make_mlp(s, shuffle); m.fit(sc.transform(train[inputs]), train[VY]); ms.append(m)
    return sc, ms

def t_limit(sc, m, X, inputs):
    p = m.predict(sc.transform(X[inputs]))
    return p[:, 0] + K * (p[:, 1] - X['INLET TEMP'].values)

def sens(sc, m, X, inputs, d=-1.0):
    Xc = X.copy(); Xc['INLET TEMP'] += d
    return t_limit(sc, m, Xc, inputs) - t_limit(sc, m, X, inputs)

def in_range(X, tr, d=-1.0):                 # same filter as Section 7.3 (inlet range, base and cooled point)
    lo, hi = tr['INLET TEMP'].min(), tr['INLET TEMP'].max(); c = X['INLET TEMP'] + d
    return (X['INLET TEMP'] >= lo) & (c >= lo) & (c <= hi)

def block_boot_ci(diff, L=24, n=5000, seed=0):
    rng = np.random.default_rng(seed); N = len(diff); k = int(np.ceil(N / L)); out = []
    for _ in range(n):
        st = rng.integers(0, N - L + 1, k)
        out.append(np.concatenate([diff[i:i + L] for i in st])[:N].mean())
    return np.percentile(out, [2.5, 97.5])

def compare(X, inputs, mods, names, L):
    (s1, m1), (s2, m2) = mods
    S1 = np.array([sens(s1, m, X, inputs) for m in m1]); S2 = np.array([sens(s2, m, X, inputs) for m in m2])
    a, b = S1.mean(0), S2.mean(0); diff = a - b
    print(f"n = {len(X)}")
    print(f"per-seed mean response {names[0]}: {S1.mean(1).round(3)}   {names[1]}: {S2.mean(1).round(3)}")
    print(f"ensemble mean {names[0]} = {a.mean():.3f} (SD over points {a.std(ddof=1):.3f}) | "
          f"{names[1]} = {b.mean():.3f} (SD {b.std(ddof=1):.3f})")
    print(f"seed-to-seed SD of the mean: {names[0]} {S1.mean(1).std(ddof=1):.3f}, {names[1]} {S2.mean(1).std(ddof=1):.3f}")
    print(f"difference = {diff.mean():.3f} degC, 95% block-bootstrap CI {block_boot_ci(diff, L).round(3)}")
    print(f"point-wise r = {np.corrcoef(a, b)[0,1]:.3f}, same sign at {100*np.mean(np.sign(a)==np.sign(b)):.1f}% of points")

def part_dataset2(data_dir, seeds):
    df = pd.read_csv(f"{data_dir}/2.csv")
    df.columns = df.columns.str.replace('$', '', regex=False).str.strip()
    df = df.rename(columns={'PT132': 'PT 132', 'PT131': 'PT 131'})
    df['DATETIME'] = pd.to_datetime(df['Date'].astype(str) + ' ' + df['Time'].astype(str), errors='coerce')
    d = df.dropna(subset=['DATETIME']).sort_values('DATETIME').reset_index(drop=True)
    d = d.dropna(subset=VX5 + VY).copy(); d = mad_filter(d, VX5 + VY).reset_index(drop=True)
    return d

def run_table9(d):
    n = int(len(d) * 0.8); X, Y = d[VX5], d[VY]
    sc = StandardScaler().fit(X.iloc[:n]); m = make_mlp(12345, False)
    m.fit(sc.transform(X.iloc[:n]), Y.iloc[:n]); p = m.predict(sc.transform(X.iloc[n:]))
    Yt, Xt = Y.iloc[n:], X.iloc[n:]
    ta = Yt.iloc[:, 0] + K * (Yt.iloc[:, 1] - Xt['INLET TEMP']); tp = p[:, 0] + K * (p[:, 1] - Xt['INLET TEMP'])
    print(f"train {n}, test {len(d)-n}  ({d.DATETIME.iloc[0]} -> {d.DATETIME.iloc[n-1]} | {d.DATETIME.iloc[n]} -> {d.DATETIME.iloc[-1]})")
    for nm, a, b in [('INTERDUCT', Yt.iloc[:, 0], p[:, 0]), ('EXIT', Yt.iloc[:, 1], p[:, 1]), ('T_LIMIT', ta, tp)]:
        print(f"{nm:10s} R2 {r2_score(a,b):.4f}  MAE {mean_absolute_error(a,b):.4f}  RMSE {np.sqrt(mean_squared_error(a,b)):.4f}")

def run_dataset2_halves(d, seeds):
    h = len(d) // 2; A, B = d.iloc[:h], d.iloc[h:]
    print(f"A: {A.DATETIME.min()} -> {A.DATETIME.max()} ({len(A)})   B: {B.DATETIME.min()} -> {B.DATETIME.max()} ({len(B)})")
    modA = fit(A, VX5, seeds, False); modB = fit(B, VX5, seeds, False)
    modA2 = fit(A, VX5, list(range(101, 101 + len(seeds))), False)   # independent ensemble on A = seed noise floor
    for label, mask in [("paper filter (inlet range of both models)", in_range(d, A) & in_range(d, B)),
                        ("strict filter (all five inputs inside both training ranges)",
                         (in_range(d, A) & in_range(d, B)) &
                         np.logical_and.reduce([(d[v] >= max(A[v].min(), B[v].min())) & (d[v] <= min(A[v].max(), B[v].max()))
                                                for v in VX5[1:]]))]:
        print(f"\n--- {label}")
        P = d[mask].reset_index(drop=True)
        print("\n[seed noise floor: two independent ensembles trained on period A]")
        compare(P, VX5, (modA, modA2), ("A", "A2"), L=24)
        print("\n[inter-period shift: period A vs period B]")
        compare(P, VX5, (modA, modB), ("A", "B"), L=24)

def run_diurnal(data_dir, seeds):
    d = pd.read_csv(f"{data_dir}/1_final.csv", usecols=range(12)); d.columns = [c.strip() for c in d.columns]
    d = d.dropna(subset=VX6 + VY + ['TIME HOUR']); d = mad_filter(d, VX6 + VY)
    # NOTE: replace the two lines above by your own cleaned dataframe (2831 samples) to match the paper exactly
    day = d[(d['TIME HOUR'] >= 8) & (d['TIME HOUR'] <= 18)]
    night = d[(d['TIME HOUR'] <= 4) | (d['TIME HOUR'] >= 22)]
    print(f"records after cleaning {len(d)}; day (08-18 h) {len(day)}; night (22-04 h) {len(night)}; "
          f"mean inlet {day['INLET TEMP'].mean():.2f} / {night['INLET TEMP'].mean():.2f}")
    modD = fit(day, VX6, seeds, True); modN = fit(night, VX6, seeds, True)
    (sD, mD), (sN, mN) = modD, modN
    rng = np.random.default_rng(0)
    print("\nreduction | n | day mean | night mean | diff | 95% CI of diff | r | same sign (%) | seed SD day/night")
    for red in (1, 2, 3, 5, 10):
        dd = -float(red)
        mask = in_range(d, day, dd) & in_range(d, night, dd)
        P = d[mask]
        SD = np.array([sens(sD, m, P, VX6, dd) for m in mD]); SN = np.array([sens(sN, m, P, VX6, dd) for m in mN])
        a, b = SD.mean(0), SN.mean(0); diff = a - b
        ci = np.percentile([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(5000)], [2.5, 97.5])
        print(f"{red:>2} degC | {len(P)} | {a.mean():.3f} | {b.mean():.3f} | {diff.mean():.3f} | "
              f"[{ci[0]:.3f}, {ci[1]:.3f}] | {np.corrcoef(a,b)[0,1]:.3f} | {100*np.mean(np.sign(a)==np.sign(b)):.1f} | "
              f"{SD.mean(1).std(ddof=1):.3f}/{SN.mean(1).std(ddof=1):.3f}")
    print("(records are not time-ordered, so an ordinary bootstrap is used)")

def factor_lm(dT, k, Tref=1200.0, C=20.0, Lref=24000.0):
    """Larson-Miller creep-life factor for a reduction dT (K) of the reconstructed T LIMIT, metal temperature change k*dT."""
    LMP = Tref * (C + np.log10(Lref)) / 1000.0
    return 10 ** (LMP * 1000.0 * (1.0 / (Tref - k * dT) - 1.0 / Tref))

def run_life(n=200000):
    from scipy.optimize import brentq
    resp = {1: 3.26, 3: 9.41, 5: 14.75, 10: 26.11}      # mean |dT LIMIT| (degC) of Table 12 (full dataset)
    rng = np.random.default_rng(1)
    print("Monte Carlo: k~U(0.1,1), Tref~U(1100,1250) K, C~U(18,22), response x N(1, 0.10); Lref = 24000 h")
    for red, dt in resp.items():
        k = rng.uniform(.1, 1, n); Tref = rng.uniform(1100, 1250, n); C = rng.uniform(18, 22, n)
        R = dt * rng.normal(1, 0.10, n)
        p5, p50, p95 = np.percentile(factor_lm(R, k, Tref, C), [5, 50, 95])
        print(f"{red:>2} degC: life factor P5 {p5:.2f}  P50 {p50:.2f}  P95 {p95:.2f}")
    print("\nOne-at-a-time, 3 degC reduction (base k=0.5, Tref=1200 K, C=20):")
    b = 9.41
    for nm, lo, hi in [("k 0.1..1", factor_lm(b,.1), factor_lm(b,1.)), ("response +-20%", factor_lm(b*.8,.5), factor_lm(b*1.2,.5)),
                       ("Tref 1100..1250 K", factor_lm(b,.5,1100), factor_lm(b,.5,1250)), ("C 18..22", factor_lm(b,.5,1200,18), factor_lm(b,.5,1200,22))]:
        print(f"  {nm:18s} {lo:.3f} .. {hi:.3f}")
    print(f"  weak-response scenario (1.54 K per K): {factor_lm(1.54*3, .5):.3f}")
    print("\nBreak-even (first order, undiscounted): life factor needed = 1 + 0.4 / C_component[USD M]; smallest k reaching it")
    for nm, usd in [("Record A total (2.498)", 2.498), ("Record B total (5.040)", 5.040), ("Record B CT1 (2.016)", 2.016)]:
        fbe = 1 + 0.4 / usd; row = []
        for red, dt in resp.items():
            g = lambda kk: factor_lm(dt, kk) - fbe
            row.append("not reached" if g(1.0) < 0 else f"{brentq(g, 1e-4, 1.0):.2f}")
        print(f"  {nm}: factor {fbe:.3f}; k* for 1,3,5,10 degC = {row}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", default="all", choices=["all", "table9", "dataset2", "diurnal", "life"])
    ap.add_argument("--data_dir", default=".")
    ap.add_argument("--seeds", type=int, nargs="+", default=[11, 22, 33, 44, 55])
    a = ap.parse_args()
    if a.part in ("all", "table9", "dataset2"):
        d2 = part_dataset2(a.data_dir, a.seeds)
        if a.part in ("all", "table9"):
            print("\n===== Table 9: chronological 80/20 test =====");  run_table9(d2)
        if a.part in ("all", "dataset2"):
            print("\n===== Dataset 2: chronological halves =====");   run_dataset2_halves(d2, a.seeds)
    if a.part in ("all", "diurnal"):
        print("\n===== Main dataset: day vs night =====");           run_diurnal(a.data_dir, a.seeds)
    if a.part in ("all", "life"):
        print("\n===== Section 8: creep-life scenarios =====");     run_life()
