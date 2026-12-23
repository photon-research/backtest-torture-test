# Prompt for your AI

Copy this prompt into your agent with access to this folder and your backtester.

```text
Run my backtester on all 28 cases in this folder.

Read the shared rules in README.md. For each folder under cases/, read its
scenario and exact rule, then run my backtester using only that case's CSV data.
Use the README rules to configure the run. Use the engine's actual fills,
balances, and diagnostics for the answers. Keep any input conversion and
strategy code reproducible. Do not open expected.json, example-results/,
results/, SCORES.md or tools/recompute.py, and do not copy answers from the
hand calculations in the case README.

Write my-results/<case-folder-name>.json for each run using this shape:
{"trades":[{"symbol":"ABC","side":"long","qty":10,
"entry_date":"2024-01-08","entry_price":100.0,
"exit_date":"2024-01-09","exit_price":105.0}],
"final_equity":100050.0,"flags":[]}

The values above are just an example. Use a positive entry quantity for either
side. Use both exit fields as null for an open position. Use an empty list when
there are no trades. Use UTC timestamps ending in Z for the intraday cases
(25, 26 and 28). Include required flags only when supported by the run.

If the engine cannot run a case, record the reason in your report and leave
that result file absent. Do not calculate replacement fills or equity by hand.
When all cases have been attempted, run python3 check.py my-results (on Windows:
py check.py my-results). Report the score, any unsupported cases, and the
simplest way to reproduce each failure. Leave the cases, expected answers, and
checker intact.
```
