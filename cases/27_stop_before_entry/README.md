# 27 · Stop before entry

A stock is bought at the close. Its low for that day came before the purchase.

## Rule

Buy 100 ABC shares at the January 9 close. The date is chosen in advance. Once the shares are bought, protect them with a $95 sell stop. If the stop has not been hit, sell at the January 11 close.

## Hand calculation

Buy at **$98**. January 9 fell to $90, but at the close that price is already in the past, so it cannot trigger the stop. From then on the lowest price is $97. The stop is never hit. Sell at $102 on **January 11**. Final equity is $100,000 + 100 × ($102 − $98) = **$100,400**.

A backtester that checks the stop against the whole January 9 bar sells at $95, before it bought, and reports $99,700.
