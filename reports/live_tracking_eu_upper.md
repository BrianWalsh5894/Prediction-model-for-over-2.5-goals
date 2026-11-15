# Live paper-tracking - group 'eu_upper', model v3-eu-upper

Updated 2026-11-15 13:54. Leagues: La Liga, Serie A, Bundesliga, Ligue 1. Flat 1-unit paper stakes, 2% commission, min EV 3%. Model frozen - never changed during tracking.

Predictions: 86 total - 86 played, 0 upcoming, 0 void.

## Are the probabilities better than the market? (lower log loss = better)

| league | played | model_log_loss | n_vs_your_price | model_vs_your_price | your_price_log_loss | n_vs_betfair_close | model_vs_betfair_close | betfair_close_log_loss |
|---|---|---|---|---|---|---|---|---|
| All leagues | 86 | 0.6689 | 85 | 0.6666 | 0.6776 | 86 | 0.6689 | 0.6865 |
| La Liga | 21 | 0.652 | 21 | 0.652 | 0.6583 | 21 | 0.652 | 0.668 |
| Serie A | 30 | 0.7045 | 29 | 0.699 | 0.6927 | 30 | 0.7045 | 0.7182 |
| Bundesliga | 18 | 0.5803 | 18 | 0.5803 | 0.6076 | 18 | 0.5803 | 0.5818 |
| Ligue 1 | 17 | 0.7205 | 17 | 0.7205 | 0.7498 | 17 | 0.7205 | 0.764 |


## Did the market move towards the model? (all priced predictions, bet or not)

Between the price you recorded and Betfair's close. `avg_move_towards_model_pp` is in percentage points of P(Over); positive = the market moved the model's way. A real edge shows up here as a positive average with the interval above zero.

| metric | value |
|---|---|
| priced_and_played | 85 |
| moved_towards_model | 49% |
| moved_away | 48% |
| no_move | 2% |
| avg_move_towards_model_pp | +0.20 |
| avg_move_95pct_interval | -0.37 to +0.76 |


## Paper bets

| metric | value |
|---|---|
| settled_bets | 68 |
| pending | 0 |
| void | 0 |
| wins | 34 |
| strike_rate | 50.0% |
| avg_odds | 2.64 |
| avg_expected_value | +14.1% |
| profit_units | 16.22 |
| roi | +23.9% |
| roi_95pct_interval | -6.1% to +54.9% |
| avg_closing_line_value | +0.6% (68 bets) |
| bets_beating_close | 46% |
| avg_value_at_close | -1.2% |
| value_at_close_95pct_interval | -2.8% to +0.4% |


### By league

| league_name | bets | profit_units | roi |
|---|---|---|---|
| Bundesliga | 13 | 6.9 | +53.1% |
| La Liga | 14 | 0.71 | +5.1% |
| Ligue 1 | 15 | 7.67 | +51.1% |
| Serie A | 26 | 0.94 | +3.6% |


### Last 20 bets

| match_date | league_name | home_team | away_team | bet_side | odds_taken | close_odds | clv | value_at_close | expected_value | result | profit_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-08 | Serie A | Napoli | Lazio | under | 2.34 | 2.48 | -5.6% | -7.2% | +23.5% | win | 1.31 |
| 2026-11-08 | Serie A | Fiorentina | Juventus | under | 2.14 | 2.06 | +3.9% | +2.4% | +13.5% | loss | -1.0 |
| 2026-11-08 | La Liga | Ath Madrid | Barcelona | under | 3.7 | 3.7 | +0.0% | -2.0% | +19.3% | loss | -1.0 |
| 2026-11-08 | La Liga | Elche | Betis | under | 2.36 | 2.96 | -20.3% | -21.5% | +16.9% | win | 1.33 |
| 2026-11-08 | La Liga | Sociedad | Vallecano | under | 2.52 | 2.34 | +7.7% | +5.8% | +30.0% | win | 1.49 |
| 2026-11-08 | Serie A | Inter | Como | under | 2.92 | 2.8 | +4.3% | +2.3% | +7.3% | win | 1.88 |
| 2026-11-08 | Serie A | Monza | Atalanta | under | 2.84 | 2.78 | +2.2% | -0.1% | +21.0% | win | 1.8 |
| 2026-11-08 | Ligue 1 | Lens | Marseille | under | 2.88 | 2.46 | +17.1% | +14.9% | +14.3% | loss | -1.0 |
| 2026-11-08 | Ligue 1 | Le Mans | Monaco | under | 2.36 | 2.12 | +11.3% | +9.3% | +7.8% | win | 1.33 |
| 2026-11-08 | Ligue 1 | Brest | Lyon | over | 1.97 | 1.92 | +2.6% | +1.0% | +10.6% | loss | -1.0 |
| 2026-11-08 | Ligue 1 | Angers | Nice | under | 2.14 | 2.18 | -1.8% | -4.0% | +15.7% | win | 1.12 |
| 2026-11-08 | Bundesliga | Freiburg | Union Berlin | under | 2.4 | 2.38 | +0.8% | -0.8% | +4.2% | win | 1.37 |
| 2026-11-08 | Bundesliga | FC Koln | Leverkusen | under | 3.05 | 2.74 | +11.3% | +9.2% | +20.3% | loss | -1.0 |
| 2026-11-07 | Ligue 1 | Paris SG | Troyes | under | 3.85 | 4.1 | -6.1% | -8.2% | +18.2% | win | 2.79 |
| 2026-11-07 | Bundesliga | RB Leipzig | Augsburg | under | 4.1 | 4.7 | -12.8% | -15.2% | +24.1% | loss | -1.0 |
| 2026-11-07 | Bundesliga | Stuttgart | Werder Bremen | under | 3.55 | 3.45 | +2.9% | +1.0% | +15.2% | win | 2.5 |
| 2026-11-07 | Ligue 1 | Auxerre | Paris FC | under | 2.22 | 2.26 | -1.8% | -3.9% | +14.9% | win | 1.2 |
| 2026-11-07 | La Liga | Valencia | Real Madrid | under | 3.0 | 3.15 | -4.8% | -6.7% | +32.5% | loss | -1.0 |
| 2026-11-07 | Serie A | Parma | Bologna | under | 1.84 | 1.71 | +7.6% | +6.1% | +5.9% | loss | -1.0 |
| 2026-11-07 | Serie A | Cagliari | Frosinone | under | 2.84 | 3.1 | -8.4% | -10.2% | +23.0% | win | 1.8 |


**Rule:** no real money unless the model beats Betfair's closing price on log loss AND the bets show positive ROI with the whole 95% interval above zero, over 200+ settled bets.
