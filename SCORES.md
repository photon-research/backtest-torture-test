# PhotonTest score

**28/28 PASS** on 2026-12-25 with PhotonTest 0.11.0.post1 from PyPI.

A pass means PhotonTest produced the answer from the case inputs plus the listed preparation. `python3 adapters/photontest/score_release.py 0.11.0.post1` repeats the run.

| Case | Score | Engine | Adapter does | Failure |
| --- | --- | --- | --- | --- |
| [01 Forward split](cases/01_forward_split/) | PASS | Rust | Attaches split ratios and converts trade units for export |  |
| [02 Reverse split](cases/02_reverse_split/) | PASS | Rust | Attaches split ratios and converts trade units for export |  |
| [03 Cash dividend](cases/03_cash_dividend/) | PASS | Rust | Attaches dividends to ex-date bars |  |
| [04 Short pays dividend](cases/04_short_pays_dividend/) | PASS | Rust | Attaches dividends to ex-date bars |  |
| [05 Ticker reuse](cases/05_ticker_reuse/) | PASS | Rust | Keys bars by permanent ID and restores tickers for export |  |
| [06 Delisted while held](cases/06_delisted_while_held/) | PASS | Rust | Passes the delisting date and cash value and exports open lots |  |
| [07 Survivorship](cases/07_survivorship/) | PASS | Rust | Builds the dated membership column |  |
| [08 Stray holiday row](cases/08_stray_holiday_row/) | PASS | Rust | Sets PhotonTest's NYSE calendar in place of calendar.csv |  |
| [09 Bad OHLC bar](cases/09_bad_ohlc_bar/) | PASS | Validation | - |  |
| [10 Same bar open fill](cases/10_same_bar_open_fill/) | PASS | Rust | - |  |
| [11 Weekly on daily](cases/11_weekly_on_daily/) | PASS | Rust | Sets PhotonTest's NYSE calendar |  |
| [12 Indicator warmup](cases/12_indicator_warmup/) | PASS | Rust | - |  |
| [13 Rank with missing bar](cases/13_rank_with_missing_bar/) | PASS | Rust | - |  |
| [14 Stop gap through](cases/14_stop_gap_through/) | PASS | Rust | - |  |
| [15 Limit gap better](cases/15_limit_gap_better/) | PASS | Rust | - |  |
| [16 Limit touch only](cases/16_limit_touch_only/) | PASS | Rust | - |  |
| [17 Stop and target same bar](cases/17_stop_and_target_same_bar/) | PASS | Rust | - |  |
| [18 Insufficient cash](cases/18_insufficient_cash/) | PASS | Rust | - |  |
| [19 Costs both sides](cases/19_costs_both_sides/) | PASS | Rust | - |  |
| [20 Partial volume cap](cases/20_partial_volume_cap/) | PASS | Rust | - |  |
| [21 Shared cash two strategies](cases/21_shared_cash_two_strategies/) | PASS | Rust | - |  |
| [22 Opposite signals net](cases/22_opposite_signals_net/) | PASS | Rust | Checks reported exposure and reconciles reported profits |  |
| [23 Equity identity](cases/23_equity_identity/) | PASS | Rust | Attaches dividends, converts the interest rate and exports open lots |  |
| [24 Short borrow fee](cases/24_short_borrow_fee/) | PASS | Rust | Converts the borrow rate to engine units |  |
| [25 DST intraday session](cases/25_dst_intraday_session/) | PASS | Rust | Sets PhotonTest's NYSE calendar, presents every bar time in New York time and exports in UTC |  |
| [26 Daily on intraday](cases/26_daily_on_intraday/) | PASS | Rust | Sets PhotonTest's NYSE calendar, presents every bar time in New York time and exports in UTC |  |
| [27 Stop before entry](cases/27_stop_before_entry/) | PASS | Rust | - |  |
| [28 Limit in the break](cases/28_limit_in_the_break/) | PASS | Rust | Passes the two sessions |  |

The three intraday cases were also run without telling PhotonTest the bar size:

- 25: PASS
- 26: FAIL (final_equity expected 99980, got 100000.0; trade count expected 1, got 0)
- 28: FAIL (the run stopped with an error)

## Failures of earlier versions

- **06 · Delisted while held** and **08 · Stray holiday row** failed on 2026-12-14. PhotonTest 0.10.2 added a cash value for delistings and drops daily rows outside the exchange calendar.
- **27 · Stop before entry** failed on 0.10.5: it sold at $95 on January 9, by a low from before the purchase, and ended at $99,700.
- **28 · Limit in the break** failed on 0.10.5: it bought at $95 in the 10:00 row, while the exchange was closed, and ended at $100,200.

## Notes

- **09 · Bad OHLC bar.** PhotonTest rejects the input before the run. The adapter reports that rejection as the bad-data flag.
- **20 · Partial volume cap.** The prior bar and the fill bar both have a volume of 600, so either convention caps the order at 60 shares.
- **25, 26 and 28.** The adapter tells PhotonTest that the bars are hourly and labeled with their start.
- **Python 3.10 and 3.11.** The score is for Python 3.12 and newer, where PhotonTest has its Rust engine. On Python 3.11 PhotonTest 0.11.0.post1 passed 3 of 28 on 2026-12-25. Its slower Python engine does not know `Year` and `Month`, which the adapter uses to pick dates, and stops with an error. That engine also ignores the cash paid for a delisted stock (case 06).

The [adapter guide](adapters/photontest/README.md) describes the input conversions and trade export.

## Input hashes

SHA-256 of every input file used in the run.

```text
b4e3222193d1fa41328a4644f0d70e7b4b4c17d1b9206aa1721a21e541e4ce96  cases/01_forward_split/data/bars.csv
04a8af43d3864cef406f28c62adc2a44d99c22b138df379542d2b506fa6bc8b5  cases/01_forward_split/data/splits.csv
fa4e0e39805c370cc9058a46a92f2086794a0722bb3be0aae2f8127386e4e59d  cases/02_reverse_split/data/bars.csv
bedca6871403eadc22ca9190974fc78ddca96d7286bb8faee6e141be283d298c  cases/02_reverse_split/data/splits.csv
09212e19c6cd361b4d59acaff8cd241ef29ff9822d5877db4e87320bcf38493a  cases/03_cash_dividend/data/bars.csv
9653fcdcf64686d7bb817a9e8aa8d360496f24aa99da0c61bd03fe207ea41838  cases/03_cash_dividend/data/dividends.csv
09212e19c6cd361b4d59acaff8cd241ef29ff9822d5877db4e87320bcf38493a  cases/04_short_pays_dividend/data/bars.csv
9653fcdcf64686d7bb817a9e8aa8d360496f24aa99da0c61bd03fe207ea41838  cases/04_short_pays_dividend/data/dividends.csv
e45d1e459ab9b2afefb5f1747045c9dd3b6910ccc30bc254bc6db83fe0c6002f  cases/05_ticker_reuse/data/bars.csv
da4d398ac8102aeeb97eaf8ab6c93c1d577dec5de4faf9853859ce01398af6d7  cases/06_delisted_while_held/data/bars.csv
4dbe0d0e19e3242989bb0c54b704fcfc581dcdf8638ab49101f855b7daf64144  cases/06_delisted_while_held/data/delistings.csv
cbaa95885062a53be6d5d9bf08ea0cd8987b84e383131c988b9bbf130095075d  cases/07_survivorship/data/bars.csv
12f09b86bfc6547b1d96c928cab86be9a2f3ab46b30780a5d79c7873a5189d0c  cases/07_survivorship/data/membership.csv
a41a9c784ffe8a7a23ab715154a2bfe317a44aa5b83ef3c8cae109e52c161b30  cases/08_stray_holiday_row/data/bars.csv
eccea20878998fd0fba36e22f57e93ec2f8f3b9da194f60489e46a38304e8254  cases/08_stray_holiday_row/data/calendar.csv
0896be73d753e22dfc0cc39bd1b3d3a563bfa8b278eb8e57eabd6d6656ec7cd9  cases/09_bad_ohlc_bar/data/bars.csv
47a8d9df989a68fab6381bcb00c8f7140bf87e5e12b61a4c10f9281c7c2fe9fe  cases/10_same_bar_open_fill/data/bars.csv
40c1bfc3a33b38c610e997e4d6987ffa499700202ef20611bc73197bdf81cabe  cases/11_weekly_on_daily/data/bars.csv
1ebcaa4ba8f84a480cfe6fffab0cc1cd18dfc93b9b0982155cde654ecec84378  cases/12_indicator_warmup/data/bars.csv
bb617421592be64959fff6a59a0c3b9aaa91d148f08401d67b054650981932d1  cases/13_rank_with_missing_bar/data/bars.csv
db164f7e1f902967181f78a76dffc1796d959b558de7f96683911ac254c5e131  cases/14_stop_gap_through/data/bars.csv
bedc27efcfbff90584bc49114d76f6476df5be836b78639c04c27cb198b0829a  cases/15_limit_gap_better/data/bars.csv
b8e3a17366c189bdddfcf7d1e9a1598a2c5d930cc3b23549998ccba691237026  cases/16_limit_touch_only/data/bars.csv
6d09094bb5dd6df16bb55e97d8ca65106105d72f6c2566cc9fe217ae14b94c18  cases/17_stop_and_target_same_bar/data/bars.csv
b3b2f0a98f4df0c837778604a6788371fdd00ffb7936ec0420434d3d62682394  cases/18_insufficient_cash/data/bars.csv
1914a8f5c1057836303a2386c67fb0b1422b7e6b8d643a0d751f8df6adc72153  cases/19_costs_both_sides/data/bars.csv
2c77db5076b47d7576579c31273c6d88ed760339ed5e617e4050be51012f0bae  cases/20_partial_volume_cap/data/bars.csv
f8a894967ed36512647aa47792a59721c997335ea8d4c6963a83341214df0304  cases/21_shared_cash_two_strategies/data/bars.csv
665378503f962f1b581830c118e34df39792fab952b85413fd8d3a1ed8a865da  cases/22_opposite_signals_net/data/bars.csv
83f9de737117f4f1c6a84413ab55f279b2d922082e9a425bfa01ba302d4ecb5a  cases/23_equity_identity/data/bars.csv
c1e61c1106c4c1900813ddad2d285451e1fef142bed58bf3e4fd21c62c68802a  cases/23_equity_identity/data/dividends.csv
9fcbd2720af50f86cbbd49901669e697c0f90f046ce49840fe61cf0fe9bd1cb6  cases/24_short_borrow_fee/data/bars.csv
0c1da251f3f10d97838826005b28866cb206c180a75fadadaf567e307f8b04f3  cases/25_dst_intraday_session/data/bars.csv
f5665328238aada84bb0283a8c344363474448d9f323ec9c2e59d729c7ff595e  cases/26_daily_on_intraday/data/bars.csv
423bdff7158b6770fc58a2e161e277008d27925ebfd78f0ccc1ddeee14af8de3  cases/27_stop_before_entry/data/bars.csv
68ac945d632ee5dc5e4673ef089c3d901f56403e5aba6f4e650541fdbce72ec6  cases/28_limit_in_the_break/data/bars.csv
fd233abfb5cde00c3917525607f8589dd8447890fae7d9515b5ba731e682fc09  cases/28_limit_in_the_break/data/sessions.csv
```
