# 28 · Limit in the break

An exchange closes for two hours in the middle of the day. The bar file also has rows from the break, made of trades done elsewhere.

## Rule

Bars are hourly and labeled with their start time in UTC. The exchange is open only during the two sessions in `sessions.csv`, on each of the three dates. Orders can fill only while it is open.

After the January 8 close, submit a $95 buy limit for 100 ABC shares on the exchange. It is good for January 9, in both sessions. Fill at a bar's open if that is below the limit. Sell at the open of the 08:00 bar on January 10.

## Hand calculation

The morning session trades no lower than $98, so nothing fills. The 10:00 row falls to $94, but the exchange is closed. It reopens at 12:00 at $93, below the limit. Buy at **12:00 UTC** at **$93** and sell at $97. Final equity is $100,000 + 100 × ($97 − $93) = **$100,400**.

A fill at $95 during the break gives $100,200. An order cancelled at the end of the morning session gives $100,000.
