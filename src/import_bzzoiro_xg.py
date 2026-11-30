"""
Bzzoiro xG -> the database. Bzzoiro is the xG source for the European
leagues since 30 Nov 2026 (Understat down since ~2 Nov 2026 and dropped).
Also refreshes the National League shots/xG file.

Input:  data/raw/bzzoiro/bzzoiro_xg.csv   (from download_bzzoiro.py)

1. Top 4 European leagues -> table match_xg (used by v3-eu-upper)
   - Bzzoiro matches are linked to ours by date (+/- 1 day) + score, and
     team names are learned from the matches where that link is unique.
   - Bzzoiro xG runs ~9% below Understat's, so it is converted per league
     with a straight line fitted on every match where BOTH exist
     (2024/25 to Oct 2026): understat_xg = a * bzzoiro_xg + b.
     Checked 30 Nov 2026: correlation 0.93-0.94 per league.
   - Only matches with no xG yet are filled; existing rows (the Understat
     history the model was trained on) are never touched.
   - Checked 30 Nov 2026: the model's rolling xG inputs built from converted
     Bzzoiro vs Understat agree at corr 0.96-0.97 with no bias.
   - Rows written here have source = 'bzzoiro_mapped'.
   - Stops without writing if any league's correlation is below 0.85.

2. National League + League Two -> data/raw/conference/bzzoiro_stats_nl_l2.csv
   (used by v3-conf). New 2026/27 matches are appended exactly like the
   original file: Bzzoiro xG unchanged, NL shots on target from the shotmap.

Backs up the database and the CSV before writing anything (data/backup/).

Run from src/:
    python import_bzzoiro_xg.py            (shows what it would do)
    python import_bzzoiro_xg.py --apply    (writes)
"""

import argparse
import os
import shutil
import sqlite3
import sys
import time
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

ROOT = os.path.join("..")
BZ_CSV = os.path.join(ROOT, "data", "raw", "bzzoiro", "bzzoiro_xg.csv")
DB_PATH = os.path.join(ROOT, "data", "over25.db")
NL_CSV = os.path.join(ROOT, "data", "raw", "conference", "bzzoiro_stats_nl_l2.csv")
BACKUP_DIR = os.path.join(ROOT, "data", "backup")
DIV = {"La Liga": "SP1", "Serie A": "I1", "Bundesliga": "D1", "Ligue 1": "F1",
       "National League": "EC", "League Two": "E3"}
TOP4 = ["La Liga", "Serie A", "Bundesliga", "Ligue 1"]
MIN_CORR = 0.85


def link(bz, m):
    """Map Bzzoiro team names to ours from uniquely matched games, then build match_ids."""
    m = m.copy()
    parts = m["match_id"].str.split("_", n=3, expand=True)
    m["div"], m["home"], m["away"] = parts[1], parts[2], parts[3]
    m["date"] = pd.to_datetime(m["match_date"])
    key = m.groupby(["div", "home_goals", "away_goals"])
    votes = defaultdict(Counter)
    for r in bz.dropna(subset=["home_score", "away_score"]).itertuples():
        k = (r.div, int(r.home_score), int(r.away_score))
        if k not in key.groups:
            continue
        g = m.loc[key.groups[k]]
        g = g[(g["date"] - r.date).abs() <= pd.Timedelta(days=1)]
        if len(g) == 1:
            votes[(r.div, r.home_team)][g["home"].iloc[0]] += 1
            votes[(r.div, r.away_team)][g["away"].iloc[0]] += 1
    names = {}
    shaky = []
    for k, c in votes.items():
        best, n = c.most_common(1)[0]
        names[k] = best
        if n / sum(c.values()) < 0.9:
            shaky.append((k, dict(c)))
    ids = []
    for r in bz.itertuples():
        h, a = names.get((r.div, r.home_team)), names.get((r.div, r.away_team))
        ids.append(f"{r.date.date()}_{r.div}_{h}_{a}" if h and a else None)
    out = bz.copy()
    out["match_id"] = ids
    out["in_db"] = out["match_id"].isin(set(m["match_id"]))
    return out, shaky


def run(apply=False):
    bz = pd.read_csv(BZ_CSV)
    bz["date"] = pd.to_datetime(bz["event_date"].str[:10])
    bz["div"] = bz["league"].map(DIV)
    bz = bz[bz["home_xg"].notna() & bz["away_xg"].notna()]

    conn = sqlite3.connect(DB_PATH)
    m = pd.read_sql_query("SELECT match_id, match_date, home_goals, away_goals FROM matches "
                          "WHERE season IN ('2024/25','2025/26','2026/27')", conn)
    xg = pd.read_sql_query("SELECT match_id, home_xg, away_xg, source FROM match_xg", conn)
    bz, shaky = link(bz, m)
    if shaky:
        print("Team names with mixed votes (check):")
        for k, c in shaky:
            print(f"  {k}: {c}")
    print("Linked to our matches:")
    print(bz.groupby("league")["in_db"].agg(["sum", "size"]).rename(columns={"sum": "linked", "size": "bzzoiro"})
          .to_string())

    # ---- 1. top 4 -> match_xg ------------------------------------------------
    have = set(xg["match_id"])
    rows, bad = [], []
    print("\nConversion to the Understat scale (fitted where both exist):")
    for lg in TOP4:
        g = bz[(bz["league"] == lg) & bz["in_db"]]
        both = g.merge(xg[xg["source"] == "understat"], on="match_id", suffixes=("_bz", "_us"))
        x = np.r_[both["home_xg_bz"], both["away_xg_bz"]].astype(float)
        y = np.r_[both["home_xg_us"], both["away_xg_us"]].astype(float)
        a, b = np.polyfit(x, y, 1)
        corr = np.corrcoef(x, y)[0, 1]
        gap = g[~g["match_id"].isin(have)]
        print(f"  {lg:10s} overlap {len(both):4d} matches  corr {corr:.3f}  understat = {a:.3f} x bzzoiro {b:+.3f}"
              f"   -> to fill: {len(gap)} (from {gap['date'].min().date() if len(gap) else '-'})")
        if corr < MIN_CORR or len(both) < 300:
            bad.append(lg)
        for r in gap.itertuples():
            rows.append((r.match_id, max(0.0, a * r.home_xg + b), max(0.0, a * r.away_xg + b)))
    if bad:
        sys.exit(f"STOP: conversion too weak for {bad} - nothing written. Paste this to Claude.")

    # ---- 2. NL + L2 -> conference csv -----------------------------------------
    nl = pd.read_csv(NL_CSV)
    g = bz[bz["league"].isin(["National League", "League Two"]) & bz["in_db"] & ~bz["match_id"].isin(set(nl["match_id"]))]
    add = pd.DataFrame({"match_id": g["match_id"], "home_xg": g["home_xg"], "away_xg": g["away_xg"],
                        "home_sot": np.where(g["league"] == "National League", g["home_sot_sm"], np.nan),
                        "away_sot": np.where(g["league"] == "National League", g["away_sot_sm"], np.nan),
                        "league": g["league"]})
    print(f"\nNational League file: {len(nl)} rows, adding {len(add)} "
          f"(NL {int((add['league'] == 'National League').sum())}, League Two {int((add['league'] == 'League Two').sum())}),"
          f" latest {add['match_id'].str[:10].max() if len(add) else '-'}")

    if not apply:
        print(f"\nDRY RUN - would add {len(rows)} rows to match_xg and {len(add)} to the National League file.")
        print("Run again with --apply to write.")
        return
    if not rows and not len(add):
        print("\nxG already up to date - nothing to write.")
        return

    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    conn.close()
    shutil.copy2(DB_PATH, os.path.join(BACKUP_DIR, f"over25_{stamp}.db"))
    shutil.copy2(NL_CSV, os.path.join(BACKUP_DIR, f"bzzoiro_stats_nl_l2_{stamp}.csv"))
    conn = sqlite3.connect(DB_PATH)
    conn.executemany("INSERT INTO match_xg (match_id, understat_id, home_xg, away_xg, source) "
                     "VALUES (?, NULL, ?, ?, 'bzzoiro_mapped')", rows)
    conn.commit()
    n = conn.execute("SELECT source, COUNT(*) FROM match_xg GROUP BY source").fetchall()
    conn.close()
    pd.concat([nl, add], ignore_index=True).to_csv(NL_CSV, index=False)
    print(f"\nBacked up to {BACKUP_DIR} ({stamp}).")
    print(f"Wrote {len(rows)} rows to match_xg - now {dict(n)}.")
    print(f"National League file now {len(nl) + len(add)} rows.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    run(ap.parse_args().apply)


if __name__ == "__main__":
    main()
