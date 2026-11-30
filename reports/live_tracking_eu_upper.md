# Live paper-tracking - group 'eu_upper', model v3-eu-upper

Updated 2026-11-30 12:00. Leagues: La Liga, Serie A, Bundesliga, Ligue 1. Flat 1-unit paper stakes, 2% commission, min EV 3%. Model frozen - never changed during tracking.

Predictions: 143 total - 143 played, 0 upcoming, 0 void.

## Are the probabilities better than the market? (lower log loss = better)

| league | played | model_log_loss | n_vs_your_price | model_vs_your_price | your_price_log_loss | n_vs_betfair_close | model_vs_betfair_close | betfair_close_log_loss |
|---|---|---|---|---|---|---|---|---|
| All leagues | 143 | 0.6841 | 141 | 0.6817 | 0.6727 | 143 | 0.6841 | 0.6716 |
| La Liga | 35 | 0.6307 | 35 | 0.6307 | 0.6317 | 35 | 0.6307 | 0.6388 |
| Serie A | 42 | 0.6966 | 41 | 0.6925 | 0.671 | 42 | 0.6966 | 0.6857 |
| Bundesliga | 34 | 0.6846 | 34 | 0.6846 | 0.6624 | 34 | 0.6846 | 0.6424 |
| Ligue 1 | 32 | 0.7255 | 31 | 0.722 | 0.7327 | 32 | 0.7255 | 0.7199 |


## Did the market move towards the model? (all priced predictions, bet or not)

Between the price you recorded and Betfair's close. `avg_move_towards_model_pp` is in percentage points of P(Over); positive = the market moved the model's way. A real edge shows up here as a positive average with the interval above zero.

| metric | value |
|---|---|
| priced_and_played | 141 |
| moved_towards_model | 44% |
| moved_away | 52% |
| no_move | 4% |
| avg_move_towards_model_pp | -0.12 |
| avg_move_95pct_interval | -0.56 to +0.35 |


## Paper bets

| metric | value |
|---|---|
| settled_bets | 95 |
| pending | 0 |
| void | 0 |
| wins | 42 |
| strike_rate | 44.2% |
| avg_odds | 2.62 |
| avg_expected_value | +13.5% |
| profit_units | 8.28 |
| roi | +8.7% |
| roi_95pct_interval | -16.3% to +34.4% |
| avg_closing_line_value | +0.4% (95 bets) |
| bets_beating_close | 43% |
| avg_value_at_close | -1.4% |
| value_at_close_95pct_interval | -2.8% to +0.1% |


### By league

| league_name | bets | profit_units | roi |
|---|---|---|---|
| Bundesliga | 20 | 5.43 | +27.1% |
| La Liga | 22 | -5.42 | -24.6% |
| Ligue 1 | 22 | 7.62 | +34.6% |
| Serie A | 31 | 0.65 | +2.1% |


### Last 20 bets

| match_date | league_name | home_team | away_team | bet_side | odds_taken | close_odds | clv | value_at_close | expected_value | result | profit_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-29 | Ligue 1 | Toulouse | Rennes | under | 2.62 | 2.62 | +0.0% | -1.9% | +11.3% | loss | -1.0 |
| 2026-11-29 | Ligue 1 | Lyon | Monaco | over | 1.87 | 1.96 | -4.6% | -6.0% | +5.0% | win | 0.85 |
| 2026-11-29 | Bundesliga | Dortmund | Leverkusen | under | 2.9 | 3.15 | -7.9% | -9.8% | +13.0% | loss | -1.0 |
| 2026-11-29 | Serie A | Sassuolo | Napoli | under | 2.48 | 2.44 | +1.6% | -0.1% | +7.9% | win | 1.45 |
| 2026-11-29 | Serie A | Como | Juventus | under | 2.08 | 2.0 | +4.0% | +2.7% | +11.4% | loss | -1.0 |
| 2026-11-29 | La Liga | Valencia | Osasuna | over | 2.4 | 2.32 | +3.4% | +1.7% | +4.4% | loss | -1.0 |
| 2026-11-29 | La Liga | Sociedad | Sevilla | under | 2.2 | 2.28 | -3.5% | -4.9% | +6.0% | loss | -1.0 |
| 2026-11-29 | La Liga | La Coruna | Barcelona | under | 4.1 | 4.1 | +0.0% | -2.2% | +13.4% | loss | -1.0 |
| 2026-11-28 | La Liga | Elche | Ath Madrid | under | 2.26 | 2.36 | -4.2% | -6.1% | +11.0% | loss | -1.0 |
| 2026-11-28 | Bundesliga | Hamburg | Bayern Munich | over | 1.42 | 1.47 | -3.4% | -4.7% | +17.8% | loss | -1.0 |
| 2026-11-28 | Bundesliga | Paderborn | Schalke 04 | under | 2.36 | 2.54 | -7.1% | -8.8% | +12.1% | loss | -1.0 |
| 2026-11-28 | Bundesliga | Stuttgart | Ein Frankfurt | under | 4.1 | 3.25 | +26.2% | +23.4% | +15.5% | loss | -1.0 |
| 2026-11-28 | Ligue 1 | Angers | Lens | under | 2.26 | 2.22 | +1.8% | +0.1% | +16.1% | loss | -1.0 |
| 2026-11-28 | La Liga | Malaga | Ath Bilbao | under | 2.08 | 2.08 | +0.0% | -1.2% | +11.0% | loss | -1.0 |
| 2026-11-28 | Ligue 1 | Nice | Troyes | under | 2.2 | 2.28 | -3.5% | -4.9% | +8.9% | loss | -1.0 |
| 2026-11-28 | Serie A | Torino | Lazio | under | 2.02 | 2.12 | -4.7% | -6.3% | +8.9% | loss | -1.0 |
| 2026-11-27 | Serie A | Venezia | Bologna | over | 2.22 | 2.36 | -5.9% | -7.4% | +15.6% | loss | -1.0 |
| 2026-11-27 | La Liga | Levante | Santander | under | 3.1 | 2.68 | +15.7% | +13.9% | +14.6% | loss | -1.0 |
| 2026-11-21 | La Liga | Vallecano | Valencia | under | 1.89 | 1.93 | -2.1% | -3.3% | +10.5% | win | 0.87 |
| 2026-11-21 | Bundesliga | Leverkusen | Paderborn | under | 3.5 | 3.8 | -7.9% | -10.1% | +7.3% | loss | -1.0 |


**Rule:** no real money unless the model beats Betfair's closing price on log loss AND the bets show positive ROI with the whole 95% interval above zero, over 200+ settled bets.
