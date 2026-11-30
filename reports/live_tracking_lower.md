# Live paper-tracking - group 'lower', model v3

Updated 2026-11-30 12:00. Leagues: League One, League Two. Flat 1-unit paper stakes, 2% commission, min EV 3%. Model frozen - never changed during tracking.

Predictions: 89 total - 89 played, 0 upcoming, 0 void.

## Are the probabilities better than the market? (lower log loss = better)

| league | played | model_log_loss | n_vs_your_price | model_vs_your_price | your_price_log_loss | n_vs_betfair_close | model_vs_betfair_close | betfair_close_log_loss |
|---|---|---|---|---|---|---|---|---|
| All leagues | 89 | 0.7152 | 87 | 0.7171 | 0.7055 | 89 | 0.7152 | 0.701 |
| League One | 48 | 0.7201 | 47 | 0.7229 | 0.7265 | 48 | 0.7201 | 0.7195 |
| League Two | 41 | 0.7094 | 40 | 0.7101 | 0.6809 | 41 | 0.7094 | 0.6794 |


## Did the market move towards the model? (all priced predictions, bet or not)

Between the price you recorded and Betfair's close. `avg_move_towards_model_pp` is in percentage points of P(Over); positive = the market moved the model's way. A real edge shows up here as a positive average with the interval above zero.

| metric | value |
|---|---|
| priced_and_played | 87 |
| moved_towards_model | 61% |
| moved_away | 38% |
| no_move | 1% |
| avg_move_towards_model_pp | +0.78 |
| avg_move_95pct_interval | +0.37 to +1.20 |


## Paper bets

| metric | value |
|---|---|
| settled_bets | 63 |
| pending | 0 |
| void | 0 |
| wins | 26 |
| strike_rate | 41.3% |
| avg_odds | 2.26 |
| avg_expected_value | +11.7% |
| profit_units | -3.06 |
| roi | -4.9% |
| roi_95pct_interval | -32.7% to +23.4% |
| avg_closing_line_value | +1.4% (63 bets) |
| bets_beating_close | 52% |
| avg_value_at_close | -0.6% |
| value_at_close_95pct_interval | -1.8% to +0.5% |


### By league

| league_name | bets | profit_units | roi |
|---|---|---|---|
| League One | 34 | 1.77 | +5.2% |
| League Two | 29 | -4.83 | -16.7% |


### Last 20 bets

| match_date | league_name | home_team | away_team | bet_side | odds_taken | close_odds | clv | value_at_close | expected_value | result | profit_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-28 | League Two | Walsall | Northampton | under | 2.06 | 2.06 | +0.0% | -1.6% | +6.7% | loss | -1.0 |
| 2026-11-28 | League Two | Swindon | Chesterfield | under | 2.48 | 2.48 | +0.0% | -1.7% | +6.1% | win | 1.45 |
| 2026-11-28 | League Two | Rotherham | Oldham | under | 2.04 | 1.89 | +7.9% | +5.8% | +19.7% | loss | -1.0 |
| 2026-11-28 | League Two | Crewe | Grimsby | under | 2.26 | 2.24 | +0.9% | -1.0% | +10.0% | loss | -1.0 |
| 2026-11-28 | League Two | Colchester | York | under | 2.2 | 2.22 | -0.9% | -3.2% | +13.6% | loss | -1.0 |
| 2026-11-28 | League Two | Bristol Rovers | Tranmere | under | 2.04 | 2.06 | -1.0% | -2.6% | +3.4% | loss | -1.0 |
| 2026-11-28 | League One | Wycombe | Bradford | under | 1.98 | 2.0 | -1.0% | -3.0% | +5.7% | loss | -1.0 |
| 2026-11-28 | League One | Wigan | Plymouth | under | 2.2 | 2.26 | -2.7% | -4.7% | +18.1% | win | 1.18 |
| 2026-11-28 | League One | Stevenage | Blackpool | under | 2.08 | 2.12 | -1.9% | -3.8% | +19.3% | win | 1.06 |
| 2026-11-28 | League One | Sheffield Wednesday | Reading | under | 2.28 | 2.36 | -3.4% | -5.6% | +7.1% | loss | -1.0 |
| 2026-11-28 | League One | MK Dons | Notts County | over | 1.83 | 1.83 | +0.0% | -1.4% | +4.2% | loss | -1.0 |
| 2026-11-28 | League One | Bromley | Burton | under | 2.12 | 2.16 | -1.9% | -3.5% | +7.5% | loss | -1.0 |
| 2026-11-24 | League Two | Crawley Town | Barnet | under | 2.48 | 2.32 | +6.9% | +4.7% | +10.2% | win | 1.45 |
| 2026-11-24 | League Two | Port Vale | Northampton | under | 1.74 | 1.59 | +9.4% | +7.4% | +4.3% | win | 0.73 |
| 2026-11-24 | League One | Stevenage | Sheffield Wednesday | under | 1.91 | 1.88 | +1.6% | -0.6% | +10.5% | win | 0.89 |
| 2026-11-21 | League One | Cambridge | Stockport | under | 2.32 | 2.12 | +9.4% | +7.2% | +16.4% | loss | -1.0 |
| 2026-11-21 | League Two | York | Walsall | under | 2.6 | 2.7 | -3.7% | -6.0% | +5.7% | win | 1.57 |
| 2026-11-21 | League Two | Tranmere | Colchester | under | 2.0 | 2.02 | -1.0% | -2.7% | +6.8% | loss | -1.0 |
| 2026-11-21 | League Two | Oldham | Exeter | under | 1.74 | 1.79 | -2.8% | -4.9% | +6.0% | win | 0.73 |
| 2026-11-21 | League Two | Northampton | Rochdale | over | 2.16 | 2.14 | +0.9% | -0.6% | +5.6% | win | 1.14 |


**Rule:** no real money unless the model beats Betfair's closing price on log loss AND the bets show positive ROI with the whole 95% interval above zero, over 200+ settled bets.
