# 26 · Daily on intraday

An hourly strategy reads a daily close. In the morning, today's close is still unknown.

## Rule

Bars are labeled with their start time in UTC. Each day has seven, from 14:30 to 20:30, and the last one ends at 21:00. A day's close is the close of its 20:30 bar.

When the 14:30 bar completes, compare its close with the close of the previous day in the file. If it is lower, buy 10 ABC shares at the open of the 15:30 bar. Sell them at the open of the 20:30 bar on the same day. The first day has no previous day, so it cannot give a signal.

## Hand calculation

January 9: the 14:30 bar closes at $98, below January 8's $100. Buy at **15:30 UTC** at $98 and sell at 20:30 UTC at $96.

January 10: the 14:30 bar closes at $97, above January 9's $95. No trade.

January 11: the 14:30 bar closes at $104, above January 10's $103. No trade.

Final equity is $100,000 + 10 × ($96 − $98) = **$99,980**.

Two ways to see the future here give other answers:

- Today's final close stands in for yesterday's. January 9 is skipped and January 10 is bought at $97, because its $103 close is already known. Final equity is $100,050.
- Today's final close stands in for the 14:30 close. January 11 is bought at $104, because its $99 close is already known. Final equity is $99,940.
