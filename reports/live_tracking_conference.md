# Live paper-tracking - group 'conference', model v3-conf

Updated 2026-11-30 12:00. Leagues: National League. Flat 1-unit paper stakes, 2% commission, min EV 3%. Model frozen - never changed during tracking.

Predictions: 26 total - 26 played, 0 upcoming, 0 void.

## Are the probabilities better than the market? (lower log loss = better)

| league | played | model_log_loss | n_vs_your_price | model_vs_your_price | your_price_log_loss | n_vs_betfair_close | model_vs_betfair_close | betfair_close_log_loss |
|---|---|---|---|---|---|---|---|---|
| All leagues | 26 | 0.6824 | 25 | 0.6895 | 0.6475 | 26 | 0.6824 | 0.6541 |
| National League | 26 | 0.6824 | 25 | 0.6895 | 0.6475 | 26 | 0.6824 | 0.6541 |


## Did the market move towards the model? (all priced predictions, bet or not)

Between the price you recorded and Betfair's close. `avg_move_towards_model_pp` is in percentage points of P(Over); positive = the market moved the model's way. A real edge shows up here as a positive average with the interval above zero.

| metric | value |
|---|---|
| priced_and_played | 25 |
| moved_towards_model | 52% |
| moved_away | 48% |
| no_move | 0% |
| avg_move_towards_model_pp | +0.05 |
| avg_move_95pct_interval | needs 30+ matches |


## Paper bets

| metric | value |
|---|---|
| settled_bets | 13 |
| pending | 0 |
| void | 0 |
| wins | 3 |
| strike_rate | 23.1% |
| avg_odds | 2.39 |
| avg_expected_value | +9.9% |
| profit_units | -5.51 |
| roi | -42.4% |
| roi_95pct_interval | needs 30+ settled bets |
| avg_closing_line_value | -1.6% (13 bets) |
| bets_beating_close | 23% |
| avg_value_at_close | -3.8% |
| value_at_close_95pct_interval | needs 30+ bets with a close |


### By league

| league_name | bets | profit_units | roi |
|---|---|---|---|
| National League | 13 | -5.51 | -42.4% |


### Last 20 bets

| match_date | league_name | home_team | away_team | bet_side | odds_taken | close_odds | clv | value_at_close | expected_value | result | profit_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-21 | National League | Worthing | Harrogate | under | 2.62 | 2.72 | -3.7% | -6.1% | +5.9% | loss | -1.0 |
| 2026-11-21 | National League | Yeovil | Forest Green | under | 2.52 | 2.56 | -1.6% | -3.9% | +15.1% | loss | -1.0 |
| 2026-10-31 | National League | Aldershot | Gateshead | over | 1.67 | 1.71 | -2.3% | -4.6% | +8.7% | loss | -1.0 |
| 2026-10-31 | National League | Altrincham | Carlisle | under | 2.48 | 2.46 | +0.8% | -1.6% | +12.9% | loss | -1.0 |
| 2026-10-31 | National League | Solihull | Kidderminster | under | 1.98 | 2.02 | -2.0% | -4.0% | +4.4% | loss | -1.0 |
| 2026-10-31 | National League | Tamworth | Woking | under | 2.62 | 2.58 | +1.6% | -0.2% | +13.1% | win | 1.59 |
| 2026-10-31 | National League | Wealdstone | Southend | under | 2.82 | 2.74 | +2.9% | +0.6% | +8.9% | loss | -1.0 |
| 2026-10-31 | National League | Forest Green | Harrogate | under | 2.32 | 2.34 | -0.9% | -3.2% | +7.2% | loss | -1.0 |
| 2026-10-31 | National League | Halifax | Yeovil | under | 2.24 | 2.42 | -7.4% | -9.6% | +4.2% | win | 1.22 |
| 2026-10-30 | National League | Fylde | Hornchurch | under | 2.86 | 2.92 | -2.1% | -4.2% | +27.1% | loss | -1.0 |
| 2026-10-28 | National League | Carlisle | Harrogate | under | 2.42 | 2.48 | -2.4% | -4.8% | +8.8% | loss | -1.0 |
| 2026-10-28 | National League | Forest Green | Eastleigh | under | 2.72 | 2.8 | -2.9% | -4.3% | +8.7% | win | 1.69 |
| 2026-10-28 | National League | Sutton | Aldershot | over | 1.77 | 1.78 | -0.6% | -3.0% | +3.3% | loss | -1.0 |


**Rule:** no real money unless the model beats Betfair's closing price on log loss AND the bets show positive ROI with the whole 95% interval above zero, over 200+ settled bets.
