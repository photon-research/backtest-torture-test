# 25 · Dst intraday session

The bar times are stored in UTC across the March 2024 US daylight-saving change.

## Rule

Use start-labeled hourly bars. For each of the two dates, buy 10 ABC shares at the open of the bar starting at 09:30 in `America/New_York`. Sell at the open of the 10:30 New York bar on the same day. The time rule is known before each open. Some bars occur before or after these times.

## Hand calculation

March 8 uses UTC−05:00. Enter **14:30 UTC** at $100, exit 15:30 UTC at $104. March 11 uses UTC−04:00. Enter **13:30 UTC** at $110, exit 14:30 UTC at $113. Final equity is $100,000 + 10 × ($104 − $100) + 10 × ($113 − $110) = **$100,070**.
