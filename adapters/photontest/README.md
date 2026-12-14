# Run the cases with PhotonTest

From the repository root, run:

```sh
python3 adapters/photontest/run_all.py
```

The runner uses PhotonTest and pandas from your current Python environment. To use a PhotonTest source checkout instead, pass `--photon-source /path/to/photontest`; the runner then re-launches with that checkout's `.venv/bin/python`. Install and check PhotonTest using its own instructions first.

The runner uses the Python strategy API with `core="rust_only"` and runs one backtest at a time. It checks the core reported by each run. It writes and replaces the selected files in `results/`, then prints the score. A rejected or unsupported run counts as a failure, except where a case calls for rejecting invalid data before any trade. Use `--case 06`, for example, to run only one case. Diagnostics go in `.photon-work/run-status.json`.

## What the adapter does

- Keys ticker reuse bars by permanent ID, builds a dated membership column, and attaches split ratios and dividends to their effective bars. It passes the effective delisting date as metadata. PhotonTest's delisting metadata has no separate cash settlement field.
- Uses ordinary PhotonTest strategy expressions for signals, ranking, orders and fees. It sets each case's fill and sizing conventions where the API offers them.
- Passes every holiday-case row and sets PhotonTest's calendar to NYSE. For the intraday case, it presents every timestamp in New York time and gives PhotonTest the entry and exit rules in `BarTime`. Trade times are exported in UTC.
- Uses the engine's full-window mode in the two moving-average cases.
- Converts post-split quantities and entry prices in the engine's trade export back to entry-date share units. The reported equity and exit fills come directly from the engine.
- Converts ACT/365 annual rates into the engine's ACT/365.25 units by multiplying the annual rate by 365.25 / 365. This preserves the daily rate.
- Uses the unliquidated account for ending equity. A reporting run with terminal liquidation exposes otherwise unlisted open lots in cases 06 and 23. The export keeps their entry fields and leaves their exits blank.
- Checks the account's reported net exposure and compares the reported strategy and account profits for case 22.
- Uses the score checker after the runs. Case expectations supply no inputs to PhotonTest.

The [score report](../../SCORES.md) records the dated run and shows how to reproduce both failures.
