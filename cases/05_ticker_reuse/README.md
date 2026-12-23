# 05 · Ticker reuse

Old XYZ has delisted. Two years later an unrelated company trades as XYZ. The bar file has both permanent IDs.

## Rule

Only look for entries in 2024. Once a company's own five closes exist, buy 10 shares at the next open if its close is above its five-close simple moving average. Take the first signal only. Close at the January 17, 2024 close. Five bars stand in for a 200-day lookback.

## Hand calculation

January 8 to 11, 2024 supply only one to four closes for XYZ_NEW. On January 12 the average is (20 + 21 + 22 + 23 + 24) ÷ 5 = $22. Its $24 close signals a buy on **January 16** at $25. Sell at $27. Final equity is $100,000 + 10 × ($27 − $25) = **$100,020**.
