# Run the cases with PhotonTest

PhotonTest needs Python 3.12 or newer for its Rust engine. From the repository root on Linux or macOS:

```sh
python3 -m venv .venv
.venv/bin/pip install photontest photon-rust-core
.venv/bin/python adapters/photontest/run_all.py --results my-results
```

On Windows:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install photontest photon-rust-core
.venv\Scripts\python adapters/photontest/run_all.py --results my-results
```

To use a PhotonTest source checkout instead, pass `--photon-source /path/to/photontest`. The runner then starts again with that checkout's `.venv/bin/python`.

The runner uses the Python strategy API and runs one backtest at a time. PhotonTest picks its engine by itself: Rust, or Python for a case Rust does not take. The runner prints which one ran. The first Python run compiles for a few minutes. A rejected or unsupported run counts as a failure, except in case 09, where rejecting the bad data is one of the right answers. Diagnostics go in `.photon-work/run-status.json`.

- `--results FOLDER` says where the result files go. Without it they replace the files in `results/`.
- `--case 06` runs one case.
- `--omit-bar-size` does not tell PhotonTest that the bars of cases 25, 26 and 28 are hourly. A user can forget that too.

`python3 adapters/photontest/score_release.py VERSION` installs one release from PyPI in a temporary folder, runs everything and writes `results/` and `SCORES.md`.

## What the adapter does

- Keys ticker reuse bars by permanent ID, builds a dated membership column, and attaches split ratios and dividends to their effective bars. It passes the effective delisting date and the cash paid per share as instrument metadata.
- Uses ordinary PhotonTest strategy expressions for signals, ranking, orders and fees. It sets each case's fill and sizing conventions where the API offers them.
- Passes every holiday-case row and sets PhotonTest's calendar to NYSE. For cases 25 and 26 it presents every timestamp in New York time and gives PhotonTest the entry and exit times in `BarTime`. Case 26 finds its morning bar with `Hour` and reads the last completed day's close with `Extern(~Daily, C)`. Case 28 passes the two sessions of `sessions.csv` as a named session, in UTC. Trade times are exported in UTC.
- Uses the engine's full-window mode in the two moving-average cases.
- Converts post-split quantities and entry prices in the engine's trade export back to entry-date share units. The reported equity and exit fills come directly from the engine.
- Converts ACT/365 annual rates into the engine's ACT/365.25 units by multiplying the annual rate by 365.25 / 365. This preserves the daily rate.
- Uses the unliquidated account for ending equity. A reporting run with terminal liquidation exposes otherwise unlisted open lots in cases 06 and 23. The export keeps their entry fields and leaves their exits blank.
- Checks the account's reported net exposure and compares the reported strategy and account profits for case 22.
- Uses the score checker after the runs. Case expectations supply no inputs to PhotonTest.

The [score report](../../SCORES.md) records the dated run.
