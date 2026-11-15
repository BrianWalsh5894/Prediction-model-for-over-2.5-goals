"""
Per-league level shift (variant C) - full replay, 2020/21 - 2026/27.

Why: the EV bucket test (rd_ev_buckets.py, 1 Nov 2026) showed the frozen
models bet Unders almost every time in 2026/27 (upper 126/136, lower
153/165, eu_upper 161/203) because they predict too low an Over rate while
scoring is up. rd_adapt_2627.py variant C (a per-league shift) helped a
little on 2026/27 but the interval included zero (842 matches). This
replays C over every season we have, out of sample, to see if it holds up.

Variant C, FIXED BEFORE RUNNING (same as rd_adapt_2627.py, nothing tuned):
  Before each week, for each league, find the logit shift a that best fits
  the model's OWN out-of-sample predictions on that league's previous 200
  matches (earlier weeks only) against their results, and add it:
      p_C = sigmoid(logit(p_BASE) + a),  a limited to [-1, 1]
  Fewer than 50 earlier matches in that league -> no shift (p_C = p_BASE).

BASE per group (the walk-forward predictions the R&D rounds made):
  England (lower + upper)  v3 recipe walk-forward, 2020/21 - 2025/26
  eu_upper                 v3-eu-upper variant D (rd_eu_upper2.py)
  conference               rd_conference3.py C+SOT+xG
  eu_second (extra, not judged)  rd_eu_upper_second2.py FINAL
  2026/27 so far: the FROZEN live models (rd_adapt_2627 column BASE) for
  lower / upper / eu_upper; their shift history runs on from the 2025/26
  walk-forward predictions, so every prediction used to fit a shift is out
  of sample.

PASS BAR - agreed with Brian before running (1 Nov 2026):
  1. C beats BASE on log loss vs results, pooled over England + eu_upper +
     National League 2020/21 - 2025/26, with the whole 95% bootstrap
     interval of (C - BASE) below zero, AND
  2. C is better (C - BASE < 0) in at least 2 of the 3 families:
     England, Europe (eu_upper), National League.
  ROI, closing-line value and the Under share are reported, not used to
  decide. 2026/27 is reported as a check. A pass would mean a NEW model
  version with its own record; the frozen models are never changed.

Run from inside src/:
    python rd_shift.py              (first run rebuilds predictions, ~3 min)
    python rd_shift.py --rebuild    (force the rebuild)
Writes reports/rd_shift.md, reports/rd_shift_summary.csv
"""

import os
import sys
import argparse
import warnings

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from rd_ev_buckets import place_bets, demargin, KEEP, SECOND_CSV, CONF_CSV, LIVE_CSV  # noqa: E402

REPORTS = os.path.join("..", "reports")
CACHE_CSV = os.path.join(REPORTS, "rd_shift_predictions.csv")
REPORT_MD = os.path.join(REPORTS, "rd_shift.md")
SUMMARY_CSV = os.path.join(REPORTS, "rd_shift_summary.csv")

BACKTEST = ["2020/21", "2021/22", "2022/23", "2023/24", "2024/25", "2025/26"]
BETFAIR = ["2024/25", "2025/26"]
LIVE_SEASON = "2026/27"
SHIFT_WINDOW, SHIFT_MIN = 200, 50
SEED = 424410
N_BOOT = 2000
FAMILY = {"England lower": "England", "England upper": "England", "eu_upper": "Europe",
          "conference": "National League", "eu_second": "extra (not judged)"}
JUDGED = ["England lower", "England upper", "eu_upper", "conference"]


# ---------------------------------------------------------------------------
# BASE predictions
# ---------------------------------------------------------------------------

def england_all_folds():
    from rd_experiments3 import (rolling_dc, poisson_fit_predict, NON_FEATURE_COLS,
                                 ALL_SEASONS_CHRONOLOGICAL as SEASONS, WALK_FORWARD_MIN_TRAIN_SEASONS)
    df = pd.read_csv(os.path.join("..", "data", "clean", "features.csv"), parse_dates=["match_date"])
    df = df[df["season"].isin(SEASONS)].reset_index(drop=True)
    clean = pd.read_csv(os.path.join("..", "data", "clean", "matches_clean.csv"), parse_dates=["match_date"])
    clean = clean[clean["season"].isin(SEASONS)]
    goals = clean[["match_id", "home_goals", "away_goals"]]
    cols = [c for c in df.columns if c not in NON_FEATURE_COLS]
    print("England: rolling Dixon-Coles (xi=0)...")
    dfx = df.merge(rolling_dc(clean, 0.0), on="match_id", how="left")
    out = []
    for i in range(WALK_FORWARD_MIN_TRAIN_SEASONS, len(SEASONS)):
        season = SEASONS[i]
        train = dfx[dfx["season"].isin(SEASONS[:i])]
        test = dfx[dfx["season"] == season].copy()
        p_pois = poisson_fit_predict(train, test, cols, goals)
        test["p"] = 0.5 * p_pois + 0.5 * test["dc_p_over"].fillna(pd.Series(p_pois, index=test.index)).values
        out.append(test)
        print(f"  England predicted {season}")
    P = pd.concat(out, ignore_index=True)[KEEP]
    P["group"] = np.where(P["league_name"].isin(["League One", "League Two"]), "England lower", "England upper")
    return P


def eu_upper_all_folds():
    import rd_eu_upper2 as r2
    P = r2.build_predictions().rename(columns={r2.D: "p"})
    P = P[P["season"].isin(BACKTEST)][KEEP].copy()
    P["group"] = "eu_upper"
    return P


def load_all(rebuild):
    if os.path.exists(CACHE_CSV) and not rebuild:
        print(f"Using cached England + eu_upper predictions ({CACHE_CSV}); --rebuild to redo them.")
        built = pd.read_csv(CACHE_CSV)
    else:
        built = pd.concat([england_all_folds(), eu_upper_all_folds()], ignore_index=True)
        built.to_csv(CACHE_CSV, index=False)
    parts = [built]
    c = pd.read_csv(CONF_CSV).rename(columns={"C+SOT+xG": "p"})
    c["league_name"] = "National League"
    c = c[c["season"].isin(BACKTEST)][KEEP].copy()
    c["group"] = "conference"
    parts.append(c)
    if os.path.exists(SECOND_CSV):
        s = pd.read_csv(SECOND_CSV).rename(columns={"FINAL": "p"})
        s = s[s["season"].isin(BACKTEST)][KEEP].copy()
        s["group"] = "eu_second"
        parts.append(s)
    if os.path.exists(LIVE_CSV):
        L = pd.read_csv(LIVE_CSV).rename(columns={"BASE": "p"})
        L = L[KEEP + ["group"]].copy()
        L["group"] = L["group"].map({"lower": "England lower", "upper": "England upper", "eu_upper": "eu_upper"})
        parts.append(L)
    P = pd.concat(parts, ignore_index=True)
    P = P[P["season"].isin(BACKTEST + [LIVE_SEASON])].dropna(subset=["p", "over_2_5"])
    P = P.drop_duplicates("match_id", keep="last")
    P["match_date"] = pd.to_datetime(P["match_id"].str[:10])
    return P.rename(columns={"p": "BASE"})


# ---------------------------------------------------------------------------
# Variant C
# ---------------------------------------------------------------------------

def logit(p):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def ll(y, p):
    p = np.clip(np.asarray(p, float), 1e-12, 1 - 1e-12)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def rolling_shift(P):
    P = P.sort_values(["match_date", "match_id"]).reset_index(drop=True)
    P["week"] = (P["match_date"] - pd.to_timedelta(P["match_date"].dt.weekday, unit="D")).dt.normalize()
    P["C"], P["shift"] = P["BASE"], 0.0
    for lg, g in P.groupby("league_name"):
        for week in sorted(g["week"].unique()):
            hist = g[g["week"] < week].tail(SHIFT_WINDOW)
            cur = g.index[g["week"] == week]
            if len(hist) < SHIFT_MIN:
                continue
            x, y = logit(hist["BASE"].values), hist["over_2_5"].values
            a = minimize_scalar(lambda a: ll(y, sigmoid(x + a)).sum(), bounds=(-1, 1), method="bounded").x
            P.loc[cur, "C"] = sigmoid(logit(P.loc[cur, "BASE"].values) + a)
            P.loc[cur, "shift"] = a
    return P


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------

def boot(d, rng):
    b = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(N_BOOT)])
    return np.percentile(b, 2.5), np.percentile(b, 97.5)


def compare(g, rng, label):
    y = g["over_2_5"].values
    d = ll(y, g["C"].values) - ll(y, g["BASE"].values)
    lo, hi = boot(d, rng)
    row = {"slice": label, "matches": len(g), "actual_over": y.mean(),
           "BASE_avg_p": g["BASE"].mean(), "C_avg_p": g["C"].mean(),
           "BASE_ll": ll(y, g["BASE"].values).mean(), "C_ll": ll(y, g["C"].values).mean(),
           "C_minus_BASE": d.mean(), "ci_low": lo, "ci_high": hi}
    bf = g.dropna(subset=["bfe_close_over_2_5", "bfe_close_under_2_5"])
    if len(bf):
        yb = bf["over_2_5"].values
        close = ll(yb, demargin(bf["bfe_close_over_2_5"], bf["bfe_close_under_2_5"]))
        row.update(n_betfair=len(bf), BASE_vs_close=(ll(yb, bf["BASE"].values) - close).mean(),
                   C_vs_close=(ll(yb, bf["C"].values) - close).mean())
    return row


def betting(g, label):
    rows = []
    for name in ["BASE", "C"]:
        for price, oc, uc in [("early", "bfe_over_2_5", "bfe_under_2_5"),
                              ("close", "bfe_close_over_2_5", "bfe_close_under_2_5")]:
            b = place_bets(g.assign(p=g[name]), oc, uc)
            if not len(b):
                continue
            rows.append({"slice": label, "model": name, "price": price, "bets": len(b),
                         "under_share": (b["side"] == "Under").mean(), "avg_claimed_ev": b["ev"].mean(),
                         "roi": b["profit"].mean(), "value_at_close": b["value_at_close"].mean()})
    return rows


def md(df, cols, fmt):
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in df[cols].itertuples(index=False):
        lines.append("| " + " | ".join(fmt.get(c, str)(v) for c, v in zip(cols, r)) + " |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild", action="store_true")
    args = ap.parse_args()
    rng = np.random.default_rng(SEED)

    P = rolling_shift(load_all(args.rebuild))
    P["family"] = P["group"].map(FAMILY)
    bt, live = P[P["season"].isin(BACKTEST)], P[P["season"] == LIVE_SEASON]

    rows, bets = [], []
    judged = bt[bt["group"].isin(JUDGED)]
    rows.append({"part": "backtest", **compare(judged, rng, "POOLED (England + eu_upper + NL)")})
    for fam in ["England", "Europe", "National League", "extra (not judged)"]:
        g = bt[bt["family"] == fam]
        if len(g):
            rows.append({"part": "backtest", **compare(g, rng, f"family: {fam}")})
    for grp in ["England lower", "England upper", "eu_upper", "conference", "eu_second"]:
        g = bt[bt["group"] == grp]
        if not len(g):
            continue
        rows.append({"part": "backtest", **compare(g, rng, grp)})
        for season, s in g.groupby("season"):
            rows.append({"part": "by season", **compare(s, rng, f"{grp} {season}")})
        bets += betting(g[g["season"].isin(BETFAIR)], grp)
    bets += betting(judged[judged["season"].isin(BETFAIR)], "POOLED (England + eu_upper + NL)")
    for grp, g in live.groupby("group"):
        rows.append({"part": "2026/27", **compare(g, rng, f"{grp} 2026/27")})
        bets += betting(g, f"{grp} 2026/27")
    if len(live):
        rows.append({"part": "2026/27", **compare(live, rng, "ALL live groups 2026/27")})
    summary, bets = pd.DataFrame(rows), pd.DataFrame(bets)
    summary.to_csv(SUMMARY_CSV, index=False)

    # --- verdict -------------------------------------------------------------
    pooled = summary.iloc[0]
    fam_rows = summary[summary["slice"].isin(["family: England", "family: Europe", "family: National League"])]
    better = fam_rows.loc[fam_rows["C_minus_BASE"] < 0, "slice"].str.replace("family: ", "").tolist()
    cond1 = pooled["ci_high"] < 0
    cond2 = len(better) >= 2
    verdict = ("PASS" if cond1 and cond2 else "FAIL") + (
        f": pooled C - BASE {pooled['C_minus_BASE']:+.4f} ({pooled['ci_low']:+.4f} to {pooled['ci_high']:+.4f}) "
        f"-> interval below zero: {'yes' if cond1 else 'no'}; better in {len(better)}/3 families "
        f"({', '.join(better) or 'none'}).")

    f4 = lambda v: "" if pd.isna(v) else f"{v:+.4f}"  # noqa: E731
    fp = lambda v: "" if pd.isna(v) else f"{v:.3f}"  # noqa: E731
    fmt = {"C_minus_BASE": f4, "ci_low": f4, "ci_high": f4, "BASE_vs_close": f4, "C_vs_close": f4,
           "actual_over": fp, "BASE_avg_p": fp, "C_avg_p": fp, "BASE_ll": fp, "C_ll": fp,
           "matches": lambda v: str(int(v)), "n_betfair": lambda v: "" if pd.isna(v) else str(int(v))}
    cols = ["slice", "matches", "actual_over", "BASE_avg_p", "C_avg_p", "C_minus_BASE", "ci_low", "ci_high",
            "n_betfair", "BASE_vs_close", "C_vs_close"]
    bfmt = {"bets": str, "under_share": lambda v: f"{v:.0%}", "avg_claimed_ev": lambda v: f"{v:+.1%}",
            "roi": lambda v: f"{v:+.1%}", "value_at_close": lambda v: f"{v:+.1%}"}
    bcols = ["slice", "model", "price", "bets", "under_share", "avg_claimed_ev", "roi", "value_at_close"]
    L = ["# Per-league level shift (variant C) - full replay", "",
         f"Shift refitted every week per league on the model's own previous {SHIFT_WINDOW} out-of-sample "
         f"predictions (none until {SHIFT_MIN}). `C_minus_BASE` < 0 = shift better (log loss vs results). "
         "`*_vs_close` = log loss minus Betfair close (< 0 would beat the close).", "",
         "**Bar (agreed before running):** pooled interval below zero AND better in 2 of 3 families "
         "(England, Europe, National League).", "",
         f"## Verdict: {verdict}", "",
         "## Backtest 2020/21 - 2025/26", "",
         md(summary[summary["part"] == "backtest"], cols, fmt), "",
         "## 2026/27 so far (frozen live models)", "",
         md(summary[summary["part"] == "2026/27"], cols, fmt), "",
         "## Betting (EV >= 3%, 2024/25 + 2025/26 and 2026/27) - reported, not used to decide", "",
         md(bets, bcols, bfmt), "",
         "## By season", "",
         md(summary[summary["part"] == "by season"], cols, fmt), ""]
    with open(REPORT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 20)
    pd.set_option("display.max_rows", 200)
    print("\n" + verdict)
    show = summary[summary["part"] != "by season"][cols]
    print("\nLog loss, C minus BASE (< 0 = shift better):")
    print(show.round(4).to_string(index=False))
    print("\nBetting (reported only):")
    print(bets.round(3).to_string(index=False))
    print(f"\nFull detail incl. every season: {REPORT_MD}")


if __name__ == "__main__":
    main()
