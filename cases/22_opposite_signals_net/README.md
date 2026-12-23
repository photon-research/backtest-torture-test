# 22 · Opposite signals net

Two strategies want equal and opposite holdings in ABC on one account.

## Rule

At the January 9 open, open a 100-share long for strategy A and a 100-share short for strategy B at the same price. Close both at the January 11 close. Report both strategy trades in `trades`, even if the account matches the orders internally. Report `account_flat` if net shares are zero after the fills on January 9 and again after the fills on January 11. Report `strategy_pnl_reconciled` if the strategy P&Ls sum to the account's change in equity.

## Hand calculation

Both enter at $100 and close at $104. While they are open, net shares are +100 − 100 = **0**. At the close, A earns 100 × ($104 − $100) = **$400** and B earns 100 × ($100 − $104) = **−$400**. Their sum and the account P&L both equal zero. Final equity is **$100,000**.
