# Backtester torture test

<p align="center"><img src="assets/card.png" alt="Case 10 of 28: buy 10 shares at the next open. Right answer $100,040, one bar too early $100,140." width="760"></p>

28 tiny backtests with the right answer worked out by hand. Run them on your backtester and see which ones it gets wrong. They cover splits, dividends, look-ahead, stops, limits, cash and costs.

Most cases have fewer than 20 rows of made-up prices, one exact rule and one right answer. On a real strategy these mistakes hide inside a nice equity curve. Here a mistake changes the trade or the final equity.

Also as one table on [Hugging Face](https://huggingface.co/datasets/photon-research/backtester-torture-test), handy for testing AI assistants.

## Try one in two minutes

[Case 10](cases/10_same_bar_open_fill/) has five daily bars and one rule: after the first bar that closes above its open, buy 10 shares at the next open and sell at the January 12 close.

Load [its bars](cases/10_same_bar_open_fill/data/bars.csv) into your backtester with $100,000 and no costs. The right final equity is **$100,040**. An engine that buys at the open of the signal bar itself reports $100,140.

## Run all 28

You need Python 3.9 or newer for the checker. It has no other dependencies.

**Linux and macOS**

```sh
git clone https://github.com/photon-research/backtest-torture-test.git
cd backtest-torture-test
python3 tools/recompute.py example-results
python3 check.py example-results
```

**Windows** (PowerShell)

```powershell
git clone https://github.com/photon-research/backtest-torture-test.git
cd backtest-torture-test
py tools/recompute.py example-results
py check.py example-results
```

This ends with `Total 28/28 PASS`. `tools/recompute.py` is no backtester: it works out each answer from the CSV files with a few lines of arithmetic per case, so `example-results/` shows what a complete set of results looks like. Without git, use Code > Download ZIP on the GitHub page.

Then run your own backtester:

1. Follow the rule in each case's `README.md`, using only the CSV files in its `data/` folder. An AI agent can do this part with [this prompt](PROMPT_FOR_YOUR_AI.md).
2. Save one JSON file per case in `my-results/`, named after the case folder, for example `my-results/01_forward_split.json`. The format is [below](#result-format).
3. Run `python3 check.py my-results` (on Windows `py check.py my-results`).

The checker prints one line per case, what was expected and what it got, and the total. Each case is one point. A missing file is a failed case. The exit status is 1 when any case fails, so it can run in CI.

## The cases

| Case | The mistake it catches |
| --- | --- |
| [01](cases/01_forward_split/) | A split is ignored, or its shares are not doubled |
| [02](cases/02_reverse_split/) | The same for a 1-for-10 reverse split |
| [03](cases/03_cash_dividend/) | Dividends never reach cash |
| [04](cases/04_short_pays_dividend/) | A short is not charged the dividend |
| [05](cases/05_ticker_reuse/) | An old company's prices leak into a new one with the same ticker |
| [06](cases/06_delisted_while_held/) | A delisted stock is sold at its last quote |
| [07](cases/07_survivorship/) | Stocks that later died, or joined later, are ranked wrongly |
| [08](cases/08_stray_holiday_row/) | A holiday row shifts a lookback |
| [09](cases/09_bad_ohlc_bar/) | An impossible bar fills an order |
| [10](cases/10_same_bar_open_fill/) | A signal from the close is filled at the same day's open |
| [11](cases/11_weekly_on_daily/) | A weekly close is known on Wednesday |
| [12](cases/12_indicator_warmup/) | A moving average trades before it has enough bars |
| [13](cases/13_rank_with_missing_bar/) | A stale price wins a ranking |
| [14](cases/14_stop_gap_through/) | A stop fills at its price though the market opened below it |
| [15](cases/15_limit_gap_better/) | A buy limit misses the better opening price |
| [16](cases/16_limit_touch_only/) | A touched limit counts as filled (stated convention) |
| [17](cases/17_stop_and_target_same_bar/) | Stop and target in one bar, and the target wins (stated convention) |
| [18](cases/18_insufficient_cash/) | Two orders spend the same cash |
| [19](cases/19_costs_both_sides/) | Costs are charged on one side only |
| [20](cases/20_partial_volume_cap/) | A large order fills on tiny volume |
| [21](cases/21_shared_cash_two_strategies/) | Two strategies each spend the whole account |
| [22](cases/22_opposite_signals_net/) | Two strategies hold opposite sides of one stock, and one of the trades is lost |
| [23](cases/23_equity_identity/) | Cash, dividends, costs and interest do not add up |
| [24](cases/24_short_borrow_fee/) | Borrow is not charged on weekends |
| [25](cases/25_dst_intraday_session/) | The open moves by an hour when the clocks change |
| [26](cases/26_daily_on_intraday/) | A morning bar already knows the day's close |
| [27](cases/27_stop_before_entry/) | A stop is hit by a low from before the purchase |
| [28](cases/28_limit_in_the_break/) | An order fills while the exchange is closed |

## Shared rules

- Start with $100,000 and no positions.
- Use daily bars and long positions unless the case says otherwise.
- Pay no fees, slippage or financing costs unless the case says otherwise.
- Follow the case's order timing. Market orders fill at the stated open or close.
- Use whole shares. Round down when sizing or reducing an order.
- Use the case's last bar to value any position the rule leaves open. Follow case-specific rules for all other events and fill conventions.
- All daily dates are ISO `YYYY-MM-DD`. Intraday timestamps use UTC `YYYY-MM-DDTHH:MM:SSZ` and mark the start of the bar.

## Result format

This is an example of a single closed trade. Write actual engine results for each case.

```json
{
  "trades": [
    {
      "symbol": "ABC",
      "side": "long",
      "qty": 10,
      "entry_date": "2024-01-08",
      "entry_price": 100.0,
      "exit_date": "2024-01-09",
      "exit_price": 105.0
    }
  ],
  "final_equity": 100050.0,
  "flags": []
}
```

- A trade row describes a position from entry through exit. Use `long` or `short` and a positive entry share count. If a split changes the count, report the original entry count and the actual fill prices.
- For an open position include its entry and set both exit fields to `null`. If there are no trades or open positions, use `"trades": []`.
- `final_equity` is ending cash plus the marked value of open positions, after any applicable costs and cash flows. `flags` is optional. A case may require a flag based on run evidence.
- Give intraday fills their UTC time. In cases 25, 26 and 28 every fill is at a bar's open.
- `expected.json` lists the checks. The `trades` check requires the stated number of trades and checks only the fields listed in each row. The checker sorts your trades by entry date, symbol, side and exit date. Prices and equity use the stated absolute tolerance. Quantities, dates and text match exactly.

## What the score covers

28/28 means these 28 rules hold on very small inputs. Live trading adds traps that no CSV file can test:

- Restarting without sending an order twice.
- Broker disconnects and partial fills.
- Stale data at the open.
- A broker position that differs from the model.

## More

- [PhotonTest's score](SCORES.md) and [its adapter](adapters/photontest/README.md) are a worked example. Its result files are in `results/`.
- [How to send a new case](CONTRIBUTING.md). A bug that cost you money makes a good one.
- Ran it on another backtester? Open an issue with its name, its version and the checker's output.
- Data, checker and adapter use the [MIT license](LICENSE).

By [Photon Research](https://photonresearch.dev), the maker of [PhotonTest](https://photonresearch.dev/photontest), a free and open-source backtester for whole portfolios.
