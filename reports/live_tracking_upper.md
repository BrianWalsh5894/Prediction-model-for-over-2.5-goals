# Live paper-tracking - group 'upper', model v3

Updated 2026-11-30 12:00. Leagues: Premier League, Championship. Flat 1-unit paper stakes, 2% commission, min EV 3%. Model frozen - never changed during tracking.

Predictions: 109 total - 109 played, 0 upcoming, 0 void.

## Are the probabilities better than the market? (lower log loss = better)

| league | played | model_log_loss | n_vs_your_price | model_vs_your_price | your_price_log_loss | n_vs_betfair_close | model_vs_betfair_close | betfair_close_log_loss |
|---|---|---|---|---|---|---|---|---|
| All leagues | 109 | 0.704 | 108 | 0.7044 | 0.7003 | 109 | 0.704 | 0.6937 |
| Premier League | 42 | 0.7147 | 42 | 0.7147 | 0.7292 | 42 | 0.7147 | 0.732 |
| Championship | 67 | 0.6973 | 66 | 0.6978 | 0.6819 | 67 | 0.6973 | 0.6697 |


## Did the market move towards the model? (all priced predictions, bet or not)

Between the price you recorded and Betfair's close. `avg_move_towards_model_pp` is in percentage points of P(Over); positive = the market moved the model's way. A real edge shows up here as a positive average with the interval above zero.

| metric | value |
|---|---|
| priced_and_played | 108 |
| moved_towards_model | 53% |
| moved_away | 44% |
| no_move | 3% |
| avg_move_towards_model_pp | +0.06 |
| avg_move_95pct_interval | -0.38 to +0.51 |


## Paper bets

| metric | value |
|---|---|
| settled_bets | 67 |
| pending | 0 |
| void | 0 |
| wins | 31 |
| strike_rate | 46.3% |
| avg_odds | 2.34 |
| avg_expected_value | +9.6% |
| profit_units | 5.72 |
| roi | +8.5% |
| roi_95pct_interval | -18.6% to +36.2% |
| avg_closing_line_value | +0.3% (67 bets) |
| bets_beating_close | 51% |
| avg_value_at_close | -1.5% |
| value_at_close_95pct_interval | -2.7% to -0.3% |


### By league

| league_name | bets | profit_units | roi |
|---|---|---|---|
| Championship | 45 | -0.48 | -1.1% |
| Premier League | 22 | 6.2 | +28.2% |


### Last 20 bets

| match_date | league_name | home_team | away_team | bet_side | odds_taken | close_odds | clv | value_at_close | expected_value | result | profit_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-29 | Premier League | Everton | Liverpool | under | 2.46 | 2.66 | -7.5% | -9.1% | +16.6% | win | 1.43 |
| 2026-11-29 | Premier League | Brighton | Newcastle | under | 2.68 | 2.76 | -2.9% | -4.4% | +4.1% | win | 1.65 |
| 2026-11-29 | Premier League | Arsenal | Manchester City | under | 2.42 | 2.42 | +0.0% | -1.7% | +19.5% | loss | -1.0 |
| 2026-11-28 | Championship | West Bromwich Albion | Bristol City | under | 2.06 | 2.0 | +3.0% | +1.2% | +12.8% | win | 1.04 |
| 2026-11-28 | Championship | Birmingham | Bolton | under | 2.56 | 2.56 | +0.0% | -2.0% | +11.1% | loss | -1.0 |
| 2026-11-28 | Championship | Blackburn | Charlton | under | 2.0 | 2.02 | -1.0% | -2.5% | +13.6% | win | 0.98 |
| 2026-11-28 | Championship | Lincoln | Wolverhampton Wanderers | over | 1.93 | 1.92 | +0.5% | -0.6% | +5.4% | loss | -1.0 |
| 2026-11-28 | Championship | Preston | Norwich | under | 2.48 | 2.46 | +0.8% | -0.9% | +13.5% | win | 1.45 |
| 2026-11-28 | Championship | West Ham | Stoke | over | 1.87 | 1.76 | +6.2% | +4.6% | +3.6% | loss | -1.0 |
| 2026-11-28 | Championship | Wrexham | Portsmouth | over | 2.48 | 2.4 | +3.3% | +1.6% | +10.1% | loss | -1.0 |
| 2026-11-28 | Premier League | Ipswich | Aston Villa | under | 2.46 | 2.5 | -1.6% | -3.4% | +4.5% | loss | -1.0 |
| 2026-11-28 | Premier League | Leeds | Coventry | under | 2.28 | 2.14 | +6.5% | +4.8% | +3.7% | loss | -1.0 |
| 2026-11-27 | Championship | Southampton | Middlesbrough | under | 2.56 | 2.52 | +1.6% | +0.1% | +4.2% | win | 1.53 |
| 2026-11-24 | Championship | Norwich | Queens Park Rangers | under | 2.4 | 2.38 | +0.8% | -0.8% | +7.8% | win | 1.37 |
| 2026-11-21 | Championship | Middlesbrough | Bristol City | under | 2.62 | 2.78 | -5.8% | -7.8% | +15.6% | win | 1.59 |
| 2026-11-21 | Championship | West Ham | Preston | under | 3.0 | 3.1 | -3.2% | -5.2% | +7.0% | win | 1.96 |
| 2026-11-21 | Championship | Millwall | Queens Park Rangers | under | 2.18 | 2.16 | +0.9% | -0.8% | +16.4% | win | 1.16 |
| 2026-11-21 | Championship | Southampton | Derby | under | 2.78 | 2.38 | +16.8% | +14.0% | +12.7% | win | 1.74 |
| 2026-11-21 | Championship | Swansea | West Bromwich Albion | under | 1.88 | 1.95 | -3.6% | -5.2% | +6.0% | loss | -1.0 |
| 2026-11-21 | Premier League | Newcastle | Arsenal | under | 2.36 | 2.32 | +1.7% | -0.0% | +10.0% | loss | -1.0 |


**Rule:** no real money unless the model beats Betfair's closing price on log loss AND the bets show positive ROI with the whole 95% interval above zero, over 200+ settled bets.
