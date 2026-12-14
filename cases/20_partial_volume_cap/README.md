# 20 · Partial volume cap

A buy limit reaches its price on a low-volume bar. This case checks whether a volume cap limits the fill.

## Rule

After the January 8 close, submit a one-session limit to buy 100 ABC shares at $100. Cap the total fill at 10% of volume, rounded down. The prior completed bar and the fill bar have the same volume, so either convention gives the same cap. Cancel the unfilled shares at the close. Sell what filled at the January 11 close.

## Hand calculation

January 9 opens at $102, then trades below the limit. January 8 and 9 each have 600 shares of volume, so 600 × 10% gives a fill of **60 shares at $100** under either convention. The other 40 expire even though the next bar also trades below $100. Sell at $110. Final equity is $100,000 + 60 × ($110 − $100) = **$100,600**.
