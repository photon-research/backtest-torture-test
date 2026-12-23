# 26 · Daily on intraday

An hourly strategy reads a daily close. In the morning, today's close is still unknown.

## Rule

Bars are labeled with their start time in UTC. Each day has seven, from 14:30 to 20:30, and the last one ends at 21:00. A day's close is the close of its 20:30 bar.

When the 14:30 bar completes, compare its close with the close of the previous day in the file. If it is lower, buy 10 ABC shares at the open of the 15:30 bar. Sell them at the open of the 20:30 bar on the same day. The first day has no previous day, so it cannot give a signal.

## Hand calculation

January 9: the 14:30 bar closes at $98, below January 8's $100. Buy at **15:30 UTC** at $98 and sell at 20:30 UTC at $96.

January 10: the 14:30 bar closes at $97, above January 9's $95. No trade.

Final equity is $100,000 + 10 × ($96 − $98) = **$99,980**.

A backtester that already reads today's own close in the morning does the opposite. It skips January 9 ($98 is above that day's $95 close), buys January 10 at $97 ($103 is still to come), sells at $102 and reports $100,050.
