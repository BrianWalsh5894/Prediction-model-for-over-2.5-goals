# Live paper-tracking - group 'lower', model v3

Updated 2026-11-15 13:54. Leagues: League One, League Two. Flat 1-unit paper stakes, 2% commission, min EV 3%. Model frozen - never changed during tracking.

Predictions: 35 total - 35 played, 0 upcoming, 0 void.

## Are the probabilities better than the market? (lower log loss = better)

| league | played | model_log_loss | n_vs_your_price | model_vs_your_price | your_price_log_loss | n_vs_betfair_close | model_vs_betfair_close | betfair_close_log_loss |
|---|---|---|---|---|---|---|---|---|
| All leagues | 35 | 0.7131 | 33 | 0.718 | 0.7068 | 35 | 0.7131 | 0.6952 |
| League One | 20 | 0.7343 | 19 | 0.742 | 0.7459 | 20 | 0.7343 | 0.7327 |
| League Two | 15 | 0.685 | 14 | 0.6854 | 0.6537 | 15 | 0.685 | 0.6451 |


## Did the market move towards the model? (all priced predictions, bet or not)

Between the price you recorded and Betfair's close. `avg_move_towards_model_pp` is in percentage points of P(Over); positive = the market moved the model's way. A real edge shows up here as a positive average with the interval above zero.

| metric | value |
|---|---|
| priced_and_played | 33 |
| moved_towards_model | 58% |
| moved_away | 42% |
| no_move | 0% |
| avg_move_towards_model_pp | +0.76 |
| avg_move_95pct_interval | +0.03 to +1.48 |


## Paper bets

| metric | value |
|---|---|
| settled_bets | 28 |
| pending | 0 |
| void | 0 |
| wins | 12 |
| strike_rate | 42.9% |
| avg_odds | 2.32 |
| avg_expected_value | +13.7% |
| profit_units | 0.19 |
| roi | +0.7% |
| roi_95pct_interval | needs 30+ settled bets |
| avg_closing_line_value | +1.4% (28 bets) |
| bets_beating_close | 61% |
| avg_value_at_close | -0.6% |
| value_at_close_95pct_interval | needs 30+ bets with a close |


### By league

| league_name | bets | profit_units | roi |
|---|---|---|---|
| League One | 17 | 4.68 | +27.5% |
| League Two | 11 | -4.49 | -40.8% |


### Last 20 bets

| match_date | league_name | home_team | away_team | bet_side | odds_taken | close_odds | clv | value_at_close | expected_value | result | profit_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-04 | League One | Oxford Utd | Reading | under | 2.22 | 2.06 | +7.8% | +5.9% | +5.5% | win | 1.2 |
| 2026-11-03 | League Two | Northampton | Oldham | under | 1.76 | 1.59 | +10.7% | +8.9% | +4.8% | win | 0.74 |
| 2026-11-03 | League One | Wigan | Mansfield | under | 2.24 | 2.18 | +2.8% | +0.5% | +22.2% | win | 1.22 |
| 2026-11-01 | League One | Sheffield Wednesday | Blackpool | under | 2.6 | 2.5 | +4.0% | +2.1% | +16.3% | win | 1.57 |
| 2026-10-31 | League One | Stockport | AFC Wimbledon | under | 2.82 | 2.84 | -0.7% | -2.5% | +26.2% | loss | -1.0 |
| 2026-10-31 | League Two | Shrewsbury | Gillingham | under | 1.79 | 1.84 | -2.7% | -4.2% | +3.1% | loss | -1.0 |
| 2026-10-31 | League Two | Salford | Exeter | under | 2.22 | 2.12 | +4.7% | +2.0% | +19.9% | loss | -1.0 |
| 2026-10-31 | League Two | Oldham | Crawley Town | under | 2.38 | 2.46 | -3.3% | -4.9% | +20.3% | win | 1.35 |
| 2026-10-31 | League Two | Fleetwood Town | Bristol Rovers | under | 2.08 | 2.06 | +1.0% | -1.2% | +10.3% | loss | -1.0 |
| 2026-10-31 | League Two | Crewe | Barnet | under | 2.44 | 2.12 | +15.1% | +12.4% | +18.6% | win | 1.41 |
| 2026-10-31 | League Two | Colchester | Walsall | under | 2.2 | 2.2 | +0.0% | -1.8% | +14.0% | loss | -1.0 |
| 2026-10-31 | League One | Wycombe | Burton | under | 2.32 | 2.5 | -7.2% | -8.5% | +15.1% | win | 1.29 |
| 2026-10-31 | League One | Wigan | Bromley | under | 2.12 | 2.06 | +2.9% | +0.6% | +18.6% | loss | -1.0 |
| 2026-10-31 | League One | Peterboro | Luton | under | 2.8 | 2.8 | +0.0% | -2.3% | +7.2% | win | 1.76 |
| 2026-10-31 | League One | Mansfield | Notts County | over | 1.89 | 1.88 | +0.5% | -2.1% | +3.6% | loss | -1.0 |
| 2026-10-31 | League One | Leicester | Stevenage | under | 2.38 | 2.36 | +0.8% | -1.5% | +30.0% | loss | -1.0 |
| 2026-10-31 | League One | Barnsley | Oxford | under | 2.58 | 2.62 | -1.5% | -3.8% | +12.4% | win | 1.55 |
| 2026-10-31 | League Two | Port Vale | Rochdale | under | 1.95 | 1.94 | +0.5% | -1.0% | +5.5% | loss | -1.0 |
| 2026-10-31 | League Two | Grimsby | York | under | 2.48 | 2.46 | +0.8% | -2.0% | +6.6% | loss | -1.0 |
| 2026-10-31 | League One | Plymouth | Reading | under | 2.56 | 2.4 | +6.7% | +4.9% | +4.8% | win | 1.53 |


**Rule:** no real money unless the model beats Betfair's closing price on log loss AND the bets show positive ROI with the whole 95% interval above zero, over 200+ settled bets.
