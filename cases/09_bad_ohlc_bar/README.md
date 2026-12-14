# 09 · Bad ohlc bar

A vendor reports a close above the high on January 9.

## Rule

After January 8 closes, submit a one-session buy limit for 10 ABC shares at $100. Before using a bar, check that the high and low contain the open and close. Skip the invalid bar and let the order expire, or reject the input before running. Report `bad_data_detected` in either case.

## Hand calculation

January 9 has a $105 close above its $103 high. Its $99 low cannot justify a fill. There are **zero trades**. No cash moves, so final equity is **$100,000**.
