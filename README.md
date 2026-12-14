# Backtester torture test

Tiny data sets can expose big backtest errors. These 25 cases cover bad market data, look-ahead, order fills, cash and accounting. Each case comes with synthetic data, an exact rule and a hand calculation.

## Run it

1. Give [the prompt](PROMPT_FOR_YOUR_AI.md) and this folder to your AI agent, or run the cases yourself.
2. Run your own backtester on the CSVs in each case. Save one JSON result per case in `results/`. Use the case folder name as the filename, such as `results/01_forward_split.json`.
3. From this folder, run `python check.py results/`. The checker uses only the Python standard library. On systems with `python3` as the command name, use that instead.

Each case counts for one point. Missing or invalid results and mismatched checks fail that case. The checker prints one line per case and the total. It exits with status 1 when any case fails.

This repository includes PhotonTest's measured files in `results/`. To keep those files, use a different folder such as `my-results/` for your run and pass that name to the checker.

## Shared rules

- Start with $100,000 and no positions.
- Use daily bars and long positions unless the case says otherwise.
- Pay no fees, slippage or financing costs unless the case says otherwise.
- Follow the case's order timing. Market orders fill at the stated open or close.
- Use whole shares. Round down when sizing or reducing an order.
- Use the case's last bar to value any position the rule leaves open. Follow case-specific rules for all other events and fill conventions.
- All daily dates are ISO `YYYY-MM-DD`. Intraday timestamps use UTC `YYYY-MM-DDTHH:MM:SSZ`.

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
- `expected.json` lists the checks. The `trades` check requires the stated number of trades and checks only the fields listed in each row. The checker sorts your trades by entry date, symbol, side and exit date. Prices and equity use the stated absolute tolerance. Quantities, dates and text match exactly.

## What the score covers

Passing 25/25 does not make a backtester right. These cases cover 25 specific rules on very small inputs. Live trading has a larger set of traps, including:

- Restarting without sending duplicate orders.
- Handling broker disconnects.
- Tracking partial fills.
- Spotting stale data at the open.
- Spotting differences between broker positions and the model.

See [PhotonTest's score](SCORES.md) and [the adapter](adapters/photontest/README.md) for a worked run. The data, checker and adapter in this repository use the [MIT license](LICENSE).
