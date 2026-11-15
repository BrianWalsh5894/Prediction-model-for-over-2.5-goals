# Live paper-tracking - group 'upper', model v3

Updated 2026-11-15 13:54. Leagues: Premier League, Championship. Flat 1-unit paper stakes, 2% commission, min EV 3%. Model frozen - never changed during tracking.

Predictions: 61 total - 61 played, 0 upcoming, 0 void.

## Are the probabilities better than the market? (lower log loss = better)

| league | played | model_log_loss | n_vs_your_price | model_vs_your_price | your_price_log_loss | n_vs_betfair_close | model_vs_betfair_close | betfair_close_log_loss |
|---|---|---|---|---|---|---|---|---|
| All leagues | 61 | 0.7118 | 60 | 0.7127 | 0.6997 | 61 | 0.7118 | 0.6888 |
| Premier League | 25 | 0.7366 | 25 | 0.7366 | 0.7483 | 25 | 0.7366 | 0.7509 |
| Championship | 36 | 0.6946 | 35 | 0.6955 | 0.6649 | 36 | 0.6946 | 0.6457 |


## Did the market move towards the model? (all priced predictions, bet or not)

Between the price you recorded and Betfair's close. `avg_move_towards_model_pp` is in percentage points of P(Over); positive = the market moved the model's way. A real edge shows up here as a positive average with the interval above zero.

| metric | value |
|---|---|
| priced_and_played | 60 |
| moved_towards_model | 50% |
| moved_away | 48% |
| no_move | 2% |
| avg_move_towards_model_pp | +0.04 |
| avg_move_95pct_interval | -0.59 to +0.65 |


## Paper bets

| metric | value |
|---|---|
| settled_bets | 45 |
| pending | 0 |
| void | 0 |
| wins | 19 |
| strike_rate | 42.2% |
| avg_odds | 2.32 |
| avg_expected_value | +9.3% |
| profit_units | -1.39 |
| roi | -3.1% |
| roi_95pct_interval | -35.8% to +30.4% |
| avg_closing_line_value | +0.2% (45 bets) |
| bets_beating_close | 51% |
| avg_value_at_close | -1.6% |
| value_at_close_95pct_interval | -3.2% to +0.0% |


### By league

| league_name | bets | profit_units | roi |
|---|---|---|---|
| Championship | 30 | -7.3 | -24.3% |
| Premier League | 15 | 5.91 | +39.4% |


### Last 20 bets

| match_date | league_name | home_team | away_team | bet_side | odds_taken | close_odds | clv | value_at_close | expected_value | result | profit_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-08 | Premier League | Sunderland | Chelsea | under | 2.14 | 2.08 | +2.9% | +1.3% | +6.2% | win | 1.12 |
| 2026-11-08 | Premier League | Manchester United | Aston Villa | under | 2.56 | 3.0 | -14.7% | -16.5% | +5.2% | loss | -1.0 |
| 2026-11-08 | Premier League | Crystal Palace | Liverpool | under | 2.58 | 2.86 | -9.8% | -11.2% | +10.1% | loss | -1.0 |
| 2026-11-08 | Premier League | Brighton | Brentford | under | 2.52 | 2.32 | +8.6% | +6.7% | +3.4% | win | 1.49 |
| 2026-11-07 | Championship | Blackburn | West Ham | under | 2.48 | 2.56 | -3.1% | -5.0% | +9.4% | loss | -1.0 |
| 2026-11-07 | Championship | Preston | Southampton | under | 2.48 | 2.42 | +2.5% | +0.1% | +10.3% | win | 1.45 |
| 2026-11-07 | Championship | Birmingham | Swansea | under | 2.08 | 2.08 | +0.0% | -1.7% | +9.5% | loss | -1.0 |
| 2026-11-07 | Championship | Bristol City | Norwich | under | 2.18 | 2.14 | +1.9% | +0.3% | +5.9% | loss | -1.0 |
| 2026-11-07 | Championship | Cardiff | Burnley | under | 2.68 | 2.98 | -10.1% | -11.8% | +17.5% | loss | -1.0 |
| 2026-11-07 | Championship | Charlton | Sheffield United | under | 1.96 | 2.0 | -2.0% | -3.7% | +5.6% | loss | -1.0 |
| 2026-11-07 | Championship | Portsmouth | Stoke | over | 2.32 | 2.46 | -5.7% | -7.3% | +4.9% | win | 1.29 |
| 2026-11-07 | Championship | Queens Park Rangers | Lincoln | under | 2.12 | 2.18 | -2.8% | -4.3% | +3.5% | loss | -1.0 |
| 2026-11-07 | Championship | Watford | Middlesbrough | under | 2.7 | 2.66 | +1.5% | -0.3% | +17.4% | win | 1.67 |
| 2026-11-07 | Championship | West Bromwich Albion | Millwall | under | 2.06 | 2.02 | +2.0% | +0.1% | +17.6% | loss | -1.0 |
| 2026-11-07 | Premier League | Arsenal | Hull | under | 2.66 | 2.96 | -10.1% | -11.7% | +3.2% | win | 1.63 |
| 2026-11-07 | Premier League | Leeds | Tottenham Hotspur | over | 2.06 | 2.02 | +2.0% | +0.4% | +5.3% | loss | -1.0 |
| 2026-11-07 | Premier League | Nottingham Forest | Manchester City | under | 2.36 | 2.46 | -4.1% | -5.7% | +8.3% | loss | -1.0 |
| 2026-11-06 | Premier League | Everton | Coventry | under | 2.22 | 2.32 | -4.3% | -5.6% | +12.8% | loss | -1.0 |
| 2026-11-06 | Championship | Derby | Bolton | under | 2.22 | 2.08 | +6.7% | +5.1% | +3.4% | loss | -1.0 |
| 2026-11-04 | Championship | Cardiff | West Ham | under | 3.2 | 3.2 | +0.0% | -2.5% | +16.9% | loss | -1.0 |


**Rule:** no real money unless the model beats Betfair's closing price on log loss AND the bets show positive ROI with the whole 95% interval above zero, over 200+ settled bets.
