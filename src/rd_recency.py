"""
Recency R&D: does a model that keeps learning during the season (and weights
recent games more) catch up with the market?

Why (1 Nov 2026): in 2026/27 the frozen models predict about 52% Over while
the actual rate is about 56% and the Betfair close about 55%. Earlier
recency tests only touched the Dixon-Coles half (time decay, 1-year window)
or bolted a shift on top (rd_shift.py - failed). The POISSON half - 50% of
every prediction - is trained once per season and never sees a single match
of the season it predicts. It also gets no direct league scoring-level input.
This tests exactly that. NOTHING here touches the frozen models or the live
pipeline; a pass would become a NEW model version with its own record.

Every family uses its own recipe unchanged except for the variant:
  England  (lower, upper)  v3: 103 features, Poisson on all 4 English
                           leagues, 50/50 with Dixon-Coles (3-yr, no decay)
  Europe   (eu_upper)      v3-eu-upper D: + 2nd-division history + xG,
                           Poisson on the top 4, DC per country
  National League          v3-conf C+SOT+xG: Poisson + DC on League Two + NL
Poisson alpha 1.3335 everywhere, as in all three models.

VARIANTS (fixed before running):
  BASE   Poisson retrained once per season on earlier seasons (= the
         walk-forward recipe and what the frozen model does in 2026/27)
  W(h)   Poisson retrained EVERY WEEK on every match played before that
         week (including this season's), each match weighted
         0.5 ** (days ago / h), half-life h in {none, 3y, 2y, 1y, 6m}
  L      BASE + two league scoring-level features: the league's Over rate
         and goals per match over its previous 200 matches (strictly before
         the match date). (The existing league_*_avg_to_date columns are an
         all-history average and are excluded from the features.)
  WL(h)  W(h) + the two league features
Dixon-Coles is unchanged in every variant (already refitted weekly).

PROTOCOL (agreed with Brian, 1 Nov 2026):
  - SELECTION on 2020/21 - 2023/24 only: the variant with the lowest log
    loss pooled over England + eu_upper + National League is the candidate
    (if BASE wins, nothing is taken forward).
  - JUDGED once on 2024/25 + 2025/26 + 2026/27 so far, which were never
    used to choose anything here.
  - PASS = candidate minus BASE log loss, pooled over the 3 families on the
    judged seasons, has its whole 95% bootstrap interval below zero AND is
    below zero in at least 2 of 3 families (England, Europe, National
    League). Vs Betfair close, ROI and the Under share are reported only.

Run from inside src/ (about 20-30 minutes - hundreds of weekly refits):
    python rd_recency.py
    python rd_recency.py --family england      (one family only, for testing)
Writes reports/rd_recency.md, reports/rd_recency_summary.csv and caches the
predictions in reports/rd_recency_predictions.csv (--rebuild to redo them).
"""

import os
import sys
import time
import argparse
import sqlite3
import warnings

import numpy as np
import pandas as pd
from scipy.stats import poisson as poisson_dist
from sklearn.linear_model import PoissonRegressor
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from rd_experiments3 import rolling_dc, NON_FEATURE_COLS  # noqa: E402
from build_features import build_feature_table  # noqa: E402
from rd_ev_buckets import place_bets, demargin  # noqa: E402

REPORTS = os.path.join("..", "reports")
CACHE_CSV = os.path.join(REPORTS, "rd_recency_predictions.csv")
REPORT_MD = os.path.join(REPORTS, "rd_recency.md")
SUMMARY_CSV = os.path.join(REPORTS, "rd_recency_summary.csv")
DB_PATH = os.path.join("..", "data", "over25.db")

ALL_SEASONS = ["2017/18", "2018/19", "2019/20", "2020/21", "2021/22", "2022/23",
               "2023/24", "2024/25", "2025/26", "2026/27"]
TEST_SEASONS = ALL_SEASONS[3:]                      # 2020/21 .. 2026/27
SELECT = ["2020/21", "2021/22", "2022/23", "2023/24"]
JUDGE = ["2024/25", "2025/26", "2026/27"]
ALPHA = 1.3335
HALF_LIVES = {"none": None, "3y": 3 * 365, "2y": 2 * 365, "1y": 365, "6m": 182}
LEAGUE_WINDOW = 200
LEAGUE_COLS = ["lg_over_rate_200", "lg_goals_200"]
SEED = 424410
N_BOOT = 2000
FAMILY_OF = {"England lower": "England", "England upper": "England",
             "eu_upper": "Europe", "conference": "National League"}
PRICE_COLS = ["bfe_over_2_5", "bfe_under_2_5", "bfe_close_over_2_5", "bfe_close_under_2_5"]


# ---------------------------------------------------------------------------
# Feature tables per family (same recipes as the frozen / R&D models)
# ---------------------------------------------------------------------------

def league_level(matches):
    """Over rate and goals per match of the league's previous LEAGUE_WINDOW
    matches played strictly before the match date (same-day games excluded)."""
    m = matches[["match_id", "league_name", "match_date", "over_2_5", "home_goals", "away_goals"]].copy()
    m["goals"] = m["home_goals"] + m["away_goals"]
    out = []
    for lg, g in m.sort_values(["match_date", "match_id"]).groupby("league_name"):
        g = g.reset_index(drop=True)
        cs_o = np.concatenate([[0], np.cumsum(g["over_2_5"].values)])
        cs_g = np.concatenate([[0], np.cumsum(g["goals"].values)])
        n_before = np.searchsorted(g["match_date"].values, g["match_date"].values, side="left")
        start = np.maximum(0, n_before - LEAGUE_WINDOW)
        cnt = n_before - start
        with np.errstate(invalid="ignore", divide="ignore"):
            rate = np.where(cnt > 0, (cs_o[n_before] - cs_o[start]) / cnt, np.nan)
            goals = np.where(cnt > 0, (cs_g[n_before] - cs_g[start]) / cnt, np.nan)
        out.append(pd.DataFrame({"match_id": g["match_id"], LEAGUE_COLS[0]: rate, LEAGUE_COLS[1]: goals}))
    return pd.concat(out)


def finish(F, matches, cols, train_leagues, test_leagues, group_fn):
    goals = matches[["match_id", "home_goals", "away_goals"]]
    F = F.merge(goals, on="match_id", how="left").merge(league_level(matches), on="match_id", how="left")
    F["match_date"] = pd.to_datetime(F["match_date"])
    F = F[F["season"].isin(ALL_SEASONS) & F["home_goals"].notna()].reset_index(drop=True)
    F["is_train"] = F["league_name"].isin(train_leagues)
    F["is_test"] = F["league_name"].isin(test_leagues) & F["season"].isin(TEST_SEASONS)
    F["group"] = F["league_name"].map(group_fn)
    return F, cols


def england():
    clean = pd.read_csv(os.path.join("..", "data", "clean", "matches_clean.csv"), parse_dates=["match_date"])
    clean = clean[clean["season"].isin(ALL_SEASONS)]
    print(f"England: building features ({len(clean)} matches)...")
    feats = build_feature_table(clean)
    print("England: rolling Dixon-Coles...")
    dc = rolling_dc(clean, 0.0)[["match_id", "dc_p_over"]]
    F = feats.merge(dc, on="match_id", how="left")
    cols = [c for c in feats.columns if c not in NON_FEATURE_COLS]
    eng = ["Premier League", "Championship", "League One", "League Two"]
    return finish(F, clean, cols, eng, eng,
                  lambda lg: "England lower" if lg in ("League One", "League Two") else "England upper")


def europe():
    import rd_eu_upper2 as r2
    from rd_xg_upper import build_xg_features
    clean = pd.read_csv(r2.CLEAN_CSV, parse_dates=["match_date"])
    clean = clean[clean["season"].isin(ALL_SEASONS)]
    print(f"Europe: building features ({len(clean)} matches, 8 divisions)...")
    feats = build_feature_table(clean)
    with sqlite3.connect(DB_PATH) as conn:
        xg = pd.read_sql_query("SELECT match_id, home_xg, away_xg FROM match_xg", conn)
    top = clean[clean["league_name"].isin(r2.TOP)].merge(xg, on="match_id", how="left")
    xgf = build_xg_features(top.sort_values(["match_date", "match_id"]))
    xg_cols = [c for c in xgf.columns if c != "match_id"]
    print("Europe: Dixon-Coles per country...")
    dc = pd.concat([rolling_dc(clean[clean["league_name"].isin([lg, r2.COUNTRIES[lg]])], 0.0)
                    for lg in r2.TOP])[["match_id", "dc_p_over"]]
    F = feats.merge(dc, on="match_id", how="left").merge(xgf, on="match_id", how="left")
    cols = [c for c in feats.columns if c not in NON_FEATURE_COLS] + xg_cols
    return finish(F, clean, cols, r2.TOP, r2.TOP, lambda lg: "eu_upper")


def national_league():
    import rd_conference as r1
    import rd_conference3 as r3
    r1.ALL_SEASONS = ALL_SEASONS                      # include 2026/27 (EC_2627.csv)
    eng = pd.read_csv(r1.CLEAN_CSV, parse_dates=["match_date"])
    eng = eng[eng["season"].isin(ALL_SEASONS)]
    nl = r1.load_national_league()
    combined = pd.concat([eng[[c for c in nl.columns if c in eng.columns]], nl], ignore_index=True)
    bz = pd.read_csv(r3.BZ_CSV)
    combined = combined.merge(bz[["match_id", "home_xg", "away_xg", "home_sot", "away_sot"]], on="match_id", how="left")
    is_nl = combined["league_name"] == r1.NL
    combined.loc[is_nl, "home_shots_on_target"] = combined.loc[is_nl, "home_sot"]
    combined.loc[is_nl, "away_shots_on_target"] = combined.loc[is_nl, "away_sot"]
    print(f"National League: building features ({len(combined)} matches)...")
    feats = build_feature_table(combined.drop(columns=["home_xg", "away_xg", "home_sot", "away_sot"]))
    xgf = r3.xg_features(combined)
    feats = feats.merge(xgf, on="match_id", how="left")
    base = [c for c in feats.columns if c not in NON_FEATURE_COLS and "shots" not in c and "sot_" not in c
            and not c.startswith("league_") and "xg" not in c] + ["league_National League"]
    cols = base + [c for c in feats.columns if "sot_" in c] + [c for c in xgf.columns if c != "match_id"]
    print("National League: Dixon-Coles (League Two + NL)...")
    dc = rolling_dc(combined[combined["league_name"].isin([r1.L2, r1.NL])], 0.0)[["match_id", "dc_p_over"]]
    F = feats.merge(dc, on="match_id", how="left")
    return finish(F, combined, cols, [r1.L2, r1.NL], [r1.NL], lambda lg: "conference")


FAMILIES = {"england": england, "europe": europe, "national_league": national_league}


# ---------------------------------------------------------------------------
# Poisson fits
# ---------------------------------------------------------------------------

def fit_predict(train, test, cols, weights):
    cols = [c for c in cols if train[c].notna().any()]
    med = train[cols].median(numeric_only=True)
    sc = StandardScaler()
    Xtr = sc.fit_transform(train[cols].fillna(med))
    Xte = sc.transform(test[cols].fillna(med))
    lam = 0
    for side in ["home_goals", "away_goals"]:
        m = PoissonRegressor(alpha=ALPHA, max_iter=1000).fit(Xtr, train[side].values, sample_weight=weights)
        lam = lam + m.predict(Xte)
    return 1 - poisson_dist.cdf(2, lam)


def seasonal(F, cols):
    p = pd.Series(np.nan, index=F.index)
    for s in TEST_SEASONS:
        te = F["is_test"] & (F["season"] == s)
        if not te.any():
            continue
        tr = F["is_train"] & F["season"].isin(ALL_SEASONS[:ALL_SEASONS.index(s)])
        p[te] = fit_predict(F[tr], F[te], cols, None)
    return p


def weekly(F, cols, half_lives):
    """One refit per week per half-life; returns {name: Series}."""
    out = {h: pd.Series(np.nan, index=F.index) for h in half_lives}
    week = (F["match_date"] - pd.to_timedelta(F["match_date"].dt.weekday, unit="D")).dt.normalize()
    weeks = sorted(week[F["is_test"]].unique())
    t0 = time.time()
    for i, w in enumerate(weeks):
        te = F["is_test"] & (week == w)
        tr_mask = F["is_train"] & (F["match_date"] < w)
        tr = F[tr_mask]
        days = (pd.Timestamp(w) - tr["match_date"]).dt.days.values.astype(float)
        for h, hl in half_lives.items():
            wts = None if hl is None else 0.5 ** (days / hl)
            out[h][te] = fit_predict(tr, F[te], cols, wts)
        if (i + 1) % 50 == 0:
            print(f"    week {i + 1}/{len(weeks)} ({time.time() - t0:.0f}s)")
    return out


def run_family(name):
    F, cols = FAMILIES[name]()
    print(f"{name}: {int(F['is_test'].sum())} test matches, {len(cols)} features")
    dc = F["dc_p_over"]
    P = F.loc[F["is_test"], ["match_id", "season", "league_name", "group", "over_2_5"] + PRICE_COLS].copy()

    def blend(p):
        return (0.5 * p + 0.5 * dc.fillna(p))[F["is_test"]].values

    print(f"{name}: BASE and L (once per season)...")
    P["BASE"] = blend(seasonal(F, cols))
    P["L"] = blend(seasonal(F, cols + LEAGUE_COLS))
    print(f"{name}: W(h) - weekly refits x {len(HALF_LIVES)} half-lives...")
    for h, p in weekly(F, cols, HALF_LIVES).items():
        P[f"W({h})"] = blend(p)
    print(f"{name}: WL(h) - weekly refits + league features...")
    for h, p in weekly(F, cols + LEAGUE_COLS, HALF_LIVES).items():
        P[f"WL({h})"] = blend(p)
    return P


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------

def ll(y, p):
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def boot_ci(d, rng):
    b = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(N_BOOT)])
    return np.percentile(b, 2.5), np.percentile(b, 97.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--family", choices=list(FAMILIES))
    args = ap.parse_args()
    rng = np.random.default_rng(SEED)

    if os.path.exists(CACHE_CSV) and not args.rebuild and not args.family:
        print(f"Using cached predictions ({CACHE_CSV}); --rebuild to redo them.")
        P = pd.read_csv(CACHE_CSV)
    else:
        names = [args.family] if args.family else list(FAMILIES)
        P = pd.concat([run_family(n) for n in names], ignore_index=True)
        if not args.family:
            P.to_csv(CACHE_CSV, index=False)
    P["family"] = P["group"].map(FAMILY_OF)
    variants = ["BASE", "L"] + [f"W({h})" for h in HALF_LIVES] + [f"WL({h})" for h in HALF_LIVES]
    y_all = P["over_2_5"].values

    # --- selection (2020/21-2023/24, pooled) ---------------------------------
    sel = P["season"].isin(SELECT)
    sel_ll = {v: ll(y_all[sel], P.loc[sel, v]).mean() for v in variants}
    sel_tab = pd.DataFrame({"variant": variants, "select_ll": [sel_ll[v] for v in variants]})
    sel_tab["minus_BASE"] = sel_tab["select_ll"] - sel_ll["BASE"]
    for fam in ["England", "Europe", "National League"]:
        m = sel & (P["family"] == fam)
        if m.any():
            b = ll(y_all[m], P.loc[m, "BASE"]).mean()
            sel_tab[f"{fam} minus BASE"] = [ll(y_all[m], P.loc[m, v]).mean() - b for v in variants]
    cand = min(variants, key=lambda v: sel_ll[v])

    # --- judged (2024/25, 2025/26, 2026/27) -----------------------------------
    rows = []
    jud = P["season"].isin(JUDGE)

    def judge(mask, label, part):
        g = P[mask]
        if not len(g):
            return
        y = g["over_2_5"].values
        r = {"part": part, "slice": label, "matches": len(g), "actual_over": y.mean(), "BASE_avg_p": g["BASE"].mean()}
        for v in [cand] if cand != "BASE" else []:
            d = ll(y, g[v]) - ll(y, g["BASE"])
            lo, hi = boot_ci(d, rng)
            r.update(cand_avg_p=g[v].mean(), cand_minus_BASE=d.mean(), ci_low=lo, ci_high=hi)
        bf = g.dropna(subset=["bfe_close_over_2_5", "bfe_close_under_2_5"])
        if len(bf):
            yb = bf["over_2_5"].values
            close = ll(yb, demargin(bf["bfe_close_over_2_5"], bf["bfe_close_under_2_5"]))
            r["n_close"] = len(bf)
            r["BASE_vs_close"] = (ll(yb, bf["BASE"]) - close).mean()
            if cand != "BASE":
                r["cand_vs_close"] = (ll(yb, bf[cand]) - close).mean()
        rows.append(r)

    judge(jud, "POOLED judged seasons", "judged")
    for fam in ["England", "Europe", "National League"]:
        judge(jud & (P["family"] == fam), f"family: {fam}", "judged")
    for grp in ["England lower", "England upper", "eu_upper", "conference"]:
        for s in JUDGE:
            judge((P["group"] == grp) & (P["season"] == s), f"{grp} {s}", "by season")
    for s in SELECT:
        judge(P["season"] == s, f"ALL {s} (selection season)", "selection seasons")
    res = pd.DataFrame(rows)

    # --- verdict ---------------------------------------------------------------
    if cand == "BASE":
        verdict = "FAIL: no variant beat BASE on the selection seasons - nothing to take forward."
    else:
        pooled = res.iloc[0]
        fam = res[res["slice"].str.startswith("family:")]
        better = fam.loc[fam["cand_minus_BASE"] < 0, "slice"].str.replace("family: ", "").tolist()
        ok = pooled["ci_high"] < 0 and len(better) >= 2
        verdict = (f"{'PASS' if ok else 'FAIL'}: candidate {cand} - pooled minus BASE {pooled['cand_minus_BASE']:+.4f} "
                   f"({pooled['ci_low']:+.4f} to {pooled['ci_high']:+.4f}); interval below zero: "
                   f"{'yes' if pooled['ci_high'] < 0 else 'no'}; better in {len(better)}/3 families "
                   f"({', '.join(better) or 'none'}).")

    # --- betting (reported only) -----------------------------------------------
    bets = []
    for label, mask in [("judged 2024/25-2025/26", P["season"].isin(["2024/25", "2025/26"])),
                        ("2026/27 so far", P["season"] == "2026/27")]:
        for fam in ["England", "Europe", "National League"]:
            g = P[mask & (P["family"] == fam)]
            for v in dict.fromkeys(["BASE", cand]):
                b = place_bets(g.assign(p=g[v]), "bfe_over_2_5", "bfe_under_2_5")
                if len(b):
                    bets.append({"seasons": label, "family": fam, "model": v, "bets": len(b),
                                 "under_share": (b["side"] == "Under").mean(), "roi": b["profit"].mean(),
                                 "value_at_close": b["value_at_close"].mean()})
    bets = pd.DataFrame(bets)
    res.to_csv(SUMMARY_CSV, index=False)

    # --- report ----------------------------------------------------------------
    def md(df, f4=()):
        d = df.copy()
        for c in d.columns:
            if c in f4:
                d[c] = d[c].map(lambda v: "" if pd.isna(v) else f"{v:+.4f}")
            elif pd.api.types.is_float_dtype(d[c]):
                d[c] = d[c].map(lambda v: "" if pd.isna(v) else f"{v:.3f}")
        d = d.astype(str)
        return "\n".join(["| " + " | ".join(d.columns) + " |", "|" + "---|" * len(d.columns)]
                         + ["| " + " | ".join(r) + " |" for r in d.itertuples(index=False, name=None)])

    f4 = [c for c in sel_tab.columns if "minus" in c] + ["cand_minus_BASE", "ci_low", "ci_high",
                                                          "BASE_vs_close", "cand_vs_close"]
    bfmt = bets.copy()
    if len(bfmt):
        for c in ["under_share"]:
            bfmt[c] = bfmt[c].map(lambda v: f"{v:.0%}")
        for c in ["roi", "value_at_close"]:
            bfmt[c] = bfmt[c].map(lambda v: f"{v:+.1%}")
    L = ["# Recency R&D: weekly retraining, recency weights, league scoring level", "",
         "Selection on 2020/21-2023/24, judged once on 2024/25 + 2025/26 + 2026/27 so far. "
         "Log loss vs results; `minus BASE` < 0 = better than the once-a-season model. "
         "`*_vs_close` = log loss minus Betfair close (< 0 would beat the close).", "",
         "**Bar (agreed before running):** pooled interval below zero AND better in 2 of 3 families.", "",
         f"## Verdict: {verdict}", "",
         "## Selection seasons 2020/21-2023/24 (pooled log loss)", "",
         md(sel_tab, f4), "",
         f"Candidate: **{cand}**", "",
         "## Judged seasons", "",
         md(res[res["part"] == "judged"].drop(columns="part"), f4), "",
         "## By group and season", "",
         md(res[res["part"] == "by season"].drop(columns="part"), f4), "",
         "## Betting at the early price, EV >= 3% (reported only)", "",
         md(bfmt) if len(bfmt) else "(no bets)", ""]
    with open(REPORT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print("\nSelection seasons 2020/21-2023/24 (pooled log loss, minus BASE < 0 = better):")
    print(sel_tab.round(4).to_string(index=False))
    print(f"\nCandidate: {cand}")
    print("\nJudged seasons:")
    print(res[res["part"] == "judged"].drop(columns="part").round(4).to_string(index=False))
    if len(bets):
        print("\nBetting (reported only):")
        print(bets.round(3).to_string(index=False))
    print("\n" + verdict)
    print(f"\nFull detail: {REPORT_MD}")


if __name__ == "__main__":
    main()
