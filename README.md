# Over 2.5 Goals Prediction Model

A machine-learning system that predicts the probability of **over 2.5 goals** in football matches, and tests honestly whether those probabilities can beat the betting market.

The benchmark is the **Betfair Exchange closing price**, the sharpest freely available estimate of the true probability. A model that can't beat it has no edge, however good its accuracy looks.

Built with Python, scikit-learn and SQLite. Every result is out-of-sample: models are developed with time-based walk-forward testing, then frozen and tracked live on matches that hadn't been played when they were predicted.

---

## What it does

1. **Collects data:** results, shots and bookmaker/Betfair odds from [football-data.co.uk](https://www.football-data.co.uk), and expected goals (xG) from the Bzzoiro Sports Data API (Understat until Nov 2026).
2. **Builds features:** rolling team form (goals, shots, shots on target, xG), attack/defence strength, home/away splits and league scoring levels. Every feature is shifted so a match only ever sees the past.
3. **Predicts P(Over 2.5)** for upcoming fixtures with frozen models.
4. **Records live paper bets** where the model's expected value (EV) after Betfair commission is at least 3%, then settles them and measures **closing-line value**: did the price we took beat where the market closed?

## Leagues and live models

| Group | Leagues | Model |
|---|---|---|
| `lower` | League One, League Two | v3 |
| `upper` | Premier League, Championship | v3 (same model, separate record) |
| `eu_upper` | La Liga, Serie A, Bundesliga, Ligue 1 | v3-eu-upper |
| `conference` | National League | v3-conf (experiment) |

**v3** is a 50/50 blend of:
- a **Poisson regression** on about 100 features, trained on 2017/18–2025/26, and
- **Dixon-Coles** team ratings, re-fitted every week on the last three seasons.

**v3-eu-upper** uses the same recipe, plus:
- second-division history for promoted teams, and
- 23 xG features.

**v3-conf** is the goals-based recipe plus shots on target and rolling xG. It is trained on League Two and National League matches.

Frozen models are never changed. Each one has a fingerprint of its coefficients, checked on every run. A new idea becomes a new model version with its own record.

## Method and rules

- **Walk-forward testing only:** train on past seasons, test on the next, roll forward. Test seasons are used once.
- **Benchmark:** log loss against the Betfair closing probability (margin removed).
- **Live tracking:** the **first prediction and first price for each match are kept forever**. Prices are entered before kick-off, and re-running never changes them.
- **Bets:** paper bets of 1 unit flat, placed when **3% ≤ EV < 20%** after 2% commission. Very large EVs usually mean bad data or a model blind spot, so they are recorded but not bet.
- **Primary verdict: value at close.** This is EV measured against the de-margined Betfair close, after commission. It needs far fewer bets than profit to give a reliable answer.

## Results so far

**R&D (walk-forward):** no model beats the Betfair close on log loss.
- England's best model was 0.6860 against the market's 0.6825. A betting simulation on that recipe came out about break-even.
- The European and National League models lose to the close by a little more.

**Live paper tracking (from 25 Oct 2026, as of 30 Nov 2026):**
- 238 settled bets, **+5.4 units**.
- Value at close is still slightly below zero overall (about −1%).
- League One / League Two is the closest group: its raw closing-line value is positive.

That is not yet evidence of an edge. On an exchange, random bets lose only about 1–3%, so separating a small edge from luck takes hundreds of bets measured against the close. Tracking continues.

## Repository layout

```
config/        config.py - leagues, groups, EV limits, paths
src/
  Data         download_data.py, import_data.py, update_current_season.py,
               clean_data.py, build_features.py, download_bzzoiro.py,
               import_bzzoiro_xg.py, update_bzzoiro.py
  Models       model_v3.py, model_v3_eu_upper.py, freeze_model_*.py,
               league_groups.py, predict_conference.py
  Live         weekly_predict.py, weekly_bets.py, weekly_settle.py,
               manual_settle.py, live_db.py, export_tracking_xlsx.py
  R&D          rd_*.py, train_models.py, tune_models.py, test_evaluation.py
models/        manifests (fingerprints, training details); .joblib files not in git
reports/       R&D write-ups and live tracking records (live_tracking_<group>.md)
notebooks/     exploration
data/          not in git - raw downloads, SQLite database, live records
```

## Running it

The commands use a conda environment and are run from `src/`:

```
conda activate over25
cd src

python weekly_predict.py --group lower          # predict upcoming fixtures, write an odds sheet
# fill in the Betfair Over/Under back prices on data/live/odds_entry_<group>_<date>.csv
python weekly_bets.py ../data/live/odds_entry_<group>_<date>.csv   # record prices + paper bets
python weekly_settle.py                         # after the matches: settle, closing-line value, reports
```

- Groups are `lower`, `upper` and `eu_upper`. The National League uses `predict_conference.py`.
- `weekly_settle.py` also rebuilds a private tracking spreadsheet.
- xG for the European leagues needs a free [Bzzoiro](https://sports.bzzoiro.com) API token in `config/bzzoiro_token.txt` (gitignored).

To rebuild from scratch:
1. `create_database.py`
2. `download_data.py`
3. `import_data.py`
4. `clean_data.py`
5. `build_features.py`
6. The `freeze_model_*.py` scripts.

## Data sources

- [football-data.co.uk](https://www.football-data.co.uk): results, match statistics, bookmaker and Betfair odds (opening and closing)
- [Bzzoiro Sports Data API](https://sports.bzzoiro.com): xG and shot maps (European top four leagues, National League, League Two). It has been the European xG source since Nov 2026, converted to the Understat scale the model was trained on (match-level correlation 0.93).
- [Understat](https://understat.com): xG for the top European leagues, used for training history up to Oct 2026

## Disclaimer

This is a research and portfolio project. It is not betting advice, and nothing here shows a profitable edge. The live record is paper trading only.
