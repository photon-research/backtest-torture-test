# PhotonTest score

This run covers cases 01 to 25. Cases 26, 27 and 28 were added later. Cases 07 and 25 got new prices since, on bars the right answer does not use. In cases 18 and 21 the two symbols swapped names, so the stored results for those two no longer match.

**25/25 PASS** on 2026-12-15 with PhotonTest 0.10.2, the public source release, on the Rust core.
The installed Rust build matched the source. PhotonTest's install check and both shipped reference
checks passed.

An earlier run on 2026-12-14 scored 23/25: cases 06 and 08 failed. PhotonTest then added a delisting
cash value input and drops off-calendar daily rows when an exchange calendar is set.

A pass means PhotonTest produced the answer from the case inputs plus the listed preparation.

| Case | Score | Run path | Adapter does | Failure |
| --- | --- | --- | --- | --- |
| [01 Forward split](cases/01_forward_split/) | PASS | Rust | Attaches split ratios and converts trade units for export | |
| [02 Reverse split](cases/02_reverse_split/) | PASS | Rust | Attaches split ratios and converts trade units for export | |
| [03 Cash dividend](cases/03_cash_dividend/) | PASS | Rust | Attaches dividends to ex-date bars | |
| [04 Short pays dividend](cases/04_short_pays_dividend/) | PASS | Rust | Attaches dividends to ex-date bars | |
| [05 Ticker reuse](cases/05_ticker_reuse/) | PASS | Rust | Keys bars by permanent ID and restores tickers for export | |
| [06 Delisted while held](cases/06_delisted_while_held/) | PASS | Rust | Passes the delisting date and cash value and exports open lots | |
| [07 Survivorship](cases/07_survivorship/) | PASS | Rust | Builds the dated membership column | |
| [08 Stray holiday row](cases/08_stray_holiday_row/) | PASS | Rust | - | |
| [09 Bad OHLC bar](cases/09_bad_ohlc_bar/) | PASS | Input check | - | |
| [10 Same-bar open fill](cases/10_same_bar_open_fill/) | PASS | Rust | - | |
| [11 Weekly on daily](cases/11_weekly_on_daily/) | PASS | Rust | - | |
| [12 Indicator warmup](cases/12_indicator_warmup/) | PASS | Rust | - | |
| [13 Rank with missing bar](cases/13_rank_with_missing_bar/) | PASS | Rust | - | |
| [14 Stop gaps through](cases/14_stop_gap_through/) | PASS | Rust | - | |
| [15 Limit gets better price](cases/15_limit_gap_better/) | PASS | Rust | - | |
| [16 Limit touch only](cases/16_limit_touch_only/) | PASS | Rust | - | |
| [17 Stop and target on the same bar](cases/17_stop_and_target_same_bar/) | PASS | Rust | - | |
| [18 Insufficient cash](cases/18_insufficient_cash/) | PASS | Rust | - | |
| [19 Costs on both sides](cases/19_costs_both_sides/) | PASS | Rust | - | |
| [20 Partial volume cap](cases/20_partial_volume_cap/) | PASS | Rust | - | |
| [21 Two strategies share cash](cases/21_shared_cash_two_strategies/) | PASS | Rust | - | |
| [22 Opposite signals net out](cases/22_opposite_signals_net/) | PASS | Rust | Checks reported exposure and reconciles reported profits | |
| [23 Equity identity](cases/23_equity_identity/) | PASS | Rust | Attaches dividends, converts the interest rate and exports open lots | |
| [24 Short borrow fee](cases/24_short_borrow_fee/) | PASS | Rust | Converts the borrow rate to engine units | |
| [25 DST and intraday sessions](cases/25_dst_intraday_session/) | PASS | Rust | Presents every bar time in New York time and exports in UTC | |

## Earlier failures, now fixed

- **06 · Delisting cash settlement.** The record pays $3 per share on January 11, a day after ABC's last $19 quote. PhotonTest now takes the cash value as instrument metadata (`delist_price` beside `delist_date`). It holds the position at $19 until January 11, then closes it at $3. Final equity is $98,300.
- **08 · Stray holiday row.** With `calendar="NYSE"`, PhotonTest now drops the January 15 rows before the run and warns once: `dropped 2 row(s) outside the NYSE calendar's sessions (AAA: 1 row(s) on 2024-01-15; BBB: 1 row(s) on 2024-01-15)`. `C[2]` then reads January 11, so AAA ranks first. Final equity is $100,020.

## Score notes

- **09 · Bad bar.** PhotonTest rejected the input before simulation. The adapter reports that rejection as the case's bad-data flag.
- **20 · Volume cap.** PhotonTest filled 60 shares and ended at $100,600. Both the prior bar and the fill bar have volume of 600, so either convention caps the order at 60 shares.
- **25 · Daylight saving.** The input conversion applies the UTC offsets to every bar. PhotonTest's `BarTime` rules then selected the fills at 14:30 UTC on March 8 and 13:30 UTC on March 11, both 09:30 in New York.

The [adapter guide](adapters/photontest/README.md) describes the input conversions and trade export.

## Input hashes

SHA-256 of every fixture used in the run.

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
763002e5b7ceb7c729e5bf8fb9a28cc9c644078ada0158121158fd070b3b6f5b  cases/07_survivorship/data/bars.csv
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
10f16427b46b483dd77fc4d5adae33516847d05e1bec1107b15431a676c9ff09  cases/18_insufficient_cash/data/bars.csv
1914a8f5c1057836303a2386c67fb0b1422b7e6b8d643a0d751f8df6adc72153  cases/19_costs_both_sides/data/bars.csv
2c77db5076b47d7576579c31273c6d88ed760339ed5e617e4050be51012f0bae  cases/20_partial_volume_cap/data/bars.csv
872e8b820c0c67b2540b448c90f02eea7e130ff38741c5ae43c9fc22643fba12  cases/21_shared_cash_two_strategies/data/bars.csv
665378503f962f1b581830c118e34df39792fab952b85413fd8d3a1ed8a865da  cases/22_opposite_signals_net/data/bars.csv
83f9de737117f4f1c6a84413ab55f279b2d922082e9a425bfa01ba302d4ecb5a  cases/23_equity_identity/data/bars.csv
c1e61c1106c4c1900813ddad2d285451e1fef142bed58bf3e4fd21c62c68802a  cases/23_equity_identity/data/dividends.csv
9fcbd2720af50f86cbbd49901669e697c0f90f046ce49840fe61cf0fe9bd1cb6  cases/24_short_borrow_fee/data/bars.csv
4458728d51547f5142664c1ca23fc46e686271f26d122fec5e6482d6a390aa24  cases/25_dst_intraday_session/data/bars.csv
```
