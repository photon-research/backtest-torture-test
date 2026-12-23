# Send a new case

Open an issue with the bug you met, or a pull request with the finished case. An issue with a rough story is enough to start.

## What makes a good case

- **One mistake.** A real backtester made it, or easily could.
- **One right answer that follows from the text.** Someone who knows markets but not your software must reach the same number. If practice differs between backtesters, the rule names the convention.
- **Tiny, made-up data.** A handful of bars, whole prices, no data from a vendor.
- **The mistake shows.** The usual wrong answer changes the final equity by more than a few cents. Say in the README what the wrong answer is.
- **No product in it.** The rule names no backtester, setting or function.

## What to add

```text
cases/29_short_name/
  README.md        the scenario, ## Rule, ## Hand calculation
  data/bars.csv    date,symbol,open,high,low,close,volume
  expected.json    the checks, in the format of the other cases
```

Then:

1. Add a function `case_29` to `tools/recompute.py`. It follows the rule from the CSV files with plain Python and does not read `expected.json`.
2. Run `python3 tools/recompute.py example-results` and `python3 check.py example-results`. Every case must pass.
3. Break your function on purpose, the way the mistake would. The checker must now fail the case.
4. Add a row to the table in `README.md`, and change the number of cases there and in `PROMPT_FOR_YOUR_AI.md`.

## Mistakes in a case

If a README allows two answers or a number is wrong, open an issue with your calculation. An expected answer changes only for an error in the case, never because a backtester gets something else. The commit message says why.

## Adapters for other backtesters

An adapter goes in `adapters/<name>/` with a README that says how to run it, which version was used and what the adapter prepares for the engine. It must take fills and balances from the engine and must not read `expected.json`.
