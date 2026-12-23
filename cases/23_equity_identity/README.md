# 23 · Equity identity

One position is sold, one stays open, and cash moves through three other channels.

## Rule

At the January 9 open buy 100 AAA shares and 50 BBB shares. Credit AAA's dividend to cash on January 10, its ex-date. Sell AAA at the January 11 close. Keep BBB open and mark it at the January 12 close. Each filled order costs $2. Each morning after January 8, credit interest on prior-close cash at 3.65% per year divided by 365. Reinvest the cash interest and keep full precision until the final cent. Report BBB with null exit fields.

## Hand calculation

January 9: $100,000 × 0.0001 = $10 interest. Cash becomes $100,000 + $10 − $20,000 − $4 = $80,006.

January 10: interest is $8.0006. Add the $200 dividend. Cash is $80,214.0006.

January 11: interest is $8.02140006. Add $10,500 sale proceeds and subtract $2 cost. Cash is $90,720.02200006.

January 12: interest is $9.072002200006. Cash is $90,729.09400226. Add 50 × $204 = $10,200 of BBB to get **$100,929.09** after rounding.

The same total is $100,000 + 100 × ($105 − $100) realized + 50 × ($204 − $200) open + $200 dividends − $6 costs + $35.094002260006 interest = **$100,929.09** after rounding.
