"""Work out every answer from the CSV files and each case's written rule, with no backtester.

Each function below is one case. It follows the Rule section of that case's README and never opens
expected.json. Use it to check the expected answers, or to see what a complete results folder looks like:

    python tools/recompute.py example-results
    python check.py example-results
"""

import csv
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import sys

CASES = Path(__file__).resolve().parents[1] / "cases"
START = 100_000.0


def table(case, name):
    with open(CASES / case / "data" / f"{name}.csv", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def bars(case, key="symbol"):
    """{symbol: {date: {open, high, low, close, volume}}} in file order."""
    out = {}
    for row in table(case, "bars"):
        prices = {field: float(row[field]) for field in ("open", "high", "low", "close", "volume")}
        out.setdefault(row[key], {})[row["date"]] = prices
    return out


def trade(symbol, side, qty, entry, exit=(None, None)):
    return {"symbol": symbol, "side": side, "qty": qty, "entry_date": entry[0], "entry_price": entry[1],
            "exit_date": exit[0], "exit_price": exit[1]}


def result(trades, equity=None, flags=()):
    if equity is None:  # closed trades with no other cash flows
        equity = START + sum((1 if t["side"] == "long" else -1) * t["qty"] * (t["exit_price"] - t["entry_price"])
                             for t in trades)
    return {"trades": trades, "final_equity": equity, "flags": list(flags)}


def following(series, day):
    days = list(series)
    return days[days.index(day) + 1]


def one_trade(series, symbol, qty, entry_day, exit_day):
    """Buy at one day's open and sell at another day's close."""
    return trade(symbol, "long", qty, (entry_day, series[entry_day]["open"]), (exit_day, series[exit_day]["close"]))


def split_case(case):
    abc = bars(case)["ABC"]
    split = table(case, "splits")[0]
    entry, exit = "2024-01-08", "2024-01-12"
    assert entry < split["date"] <= exit
    shares = 100 * float(split["new_shares_per_old_share"])
    cash = START - 100 * abc[entry]["open"] + shares * abc[exit]["close"]
    return result([one_trade(abc, "ABC", 100, entry, exit)], cash)


def dividend_case(case, side):
    abc = bars(case)["ABC"]
    dividend = table(case, "dividends")[0]
    entry, exit = "2024-01-08", "2024-01-12"
    assert entry < dividend["ex_date"] <= exit
    sign = 1 if side == "long" else -1
    cash = START + sign * 100 * (abc[exit]["close"] - abc[entry]["open"] + float(dividend["cash_per_share"]))
    return result([trade("ABC", side, 100, (entry, abc[entry]["open"]), (exit, abc[exit]["close"]))], cash)


def average_case(case, key="symbol"):
    """First close above a full five-close average in 2024; buy at the next open; sell January 17."""
    for series in bars(case, key).values():
        days = list(series)
        for i in range(4, len(days)):
            closes = [series[day]["close"] for day in days[i - 4:i + 1]]
            if days[i] >= "2024" and closes[-1] > sum(closes) / 5:
                symbol = table(case, "bars")[0]["symbol"]
                return result([one_trade(series, symbol, 10, days[i + 1], "2024-01-17")])


def case_01(c): return split_case(c)
def case_02(c): return split_case(c)
def case_03(c): return dividend_case(c, "long")
def case_04(c): return dividend_case(c, "short")
def case_05(c): return average_case(c, "permanent_id")


def case_06(c):
    abc, payout = bars(c)["ABC"], table(c, "delistings")[0]
    assert payout["date"] not in abc
    return result([trade("ABC", "long", 100, ("2024-01-08", abc["2024-01-08"]["open"]),
                         (payout["date"], float(payout["cash_per_share"])))])


def case_07(c):
    data, day = bars(c), "2024-01-09"
    members = [m["symbol"] for m in table(c, "membership")
               if m["member_from"] <= day and (not m["member_until"] or day < m["member_until"])]
    best = max(members, key=lambda s: data[s][day]["close"] / data[s]["2024-01-08"]["close"])
    return result([one_trade(data[best], best, 10, "2024-01-10", "2024-01-11")])


def case_08(c):
    sessions = {row["session_date"] for row in table(c, "calendar")}
    data = {s: {day: bar for day, bar in series.items() if day in sessions} for s, series in bars(c).items()}

    def score(symbol):
        last_three = [day for day in data[symbol] if day <= "2024-01-16"][-3:]
        return data[symbol]["2024-01-16"]["close"] / data[symbol][last_three[0]]["close"]

    best = max(data, key=score)
    return result([one_trade(data[best], best, 10, "2024-01-17", "2024-01-18")])


def case_09(c):
    bar = bars(c)["ABC"]["2024-01-09"]
    valid = bar["low"] <= min(bar["open"], bar["close"]) and bar["high"] >= max(bar["open"], bar["close"])
    assert not valid
    return result([], START, ["bad_data_detected"])


def case_10(c):
    abc = bars(c)["ABC"]
    signal = next(day for day, bar in abc.items() if bar["close"] > bar["open"])
    return result([one_trade(abc, "ABC", 10, following(abc, signal), "2024-01-12")])


def case_11(c):
    abc = bars(c)["ABC"]
    fridays = [day for day in abc if date.fromisoformat(day).weekday() == 4]
    signal = next(day for day in fridays if abc[day]["close"] > 105)
    return result([one_trade(abc, "ABC", 10, following(abc, signal), "2024-01-17")])


def case_12(c): return average_case(c)


def case_13(c):
    data, day = bars(c), "2024-01-10"
    best = max((s for s in data if day in data[s]), key=lambda s: data[s][day]["close"])
    return result([one_trade(data[best], best, 10, "2024-01-11", "2024-01-12")])


def protected_case(case, stop, target=float("inf")):
    """100 shares from the January 9 open, with a stop (taken first) and a target from January 10."""
    abc = bars(case)["ABC"]
    for day in [day for day in abc if day >= "2024-01-10"]:
        bar = abc[day]
        if bar["open"] <= stop or bar["open"] >= target:
            price = bar["open"]
        elif bar["low"] <= stop:
            price = stop
        elif bar["high"] >= target:
            price = target
        else:
            continue
        return result([trade("ABC", "long", 100, ("2024-01-09", abc["2024-01-09"]["open"]), (day, price))])


def case_14(c): return protected_case(c, 95)


def case_15(c):
    abc = bars(c)["ABC"]
    bar = abc["2024-01-09"]
    assert bar["low"] < 100
    return result([trade("ABC", "long", 100, ("2024-01-09", min(bar["open"], 100)),
                         ("2024-01-10", abc["2024-01-10"]["close"]))])


def case_16(c):
    bar = bars(c)["ABC"]["2024-01-09"]
    assert not min(bar["open"], bar["low"]) < 100
    return result([])


def case_17(c): return protected_case(c, 95, 105)


def buy_in_turn(case, wanted):
    """Whole-share buys at the January 9 open while cash lasts, sold at the January 11 close."""
    data, cash, trades = bars(case), START, []
    for symbol, shares in wanted(data).items():
        price = data[symbol]["2024-01-09"]["open"]
        shares = int(min(shares, cash // price))
        cash -= shares * price
        trades.append(one_trade(data[symbol], symbol, shares, "2024-01-09", "2024-01-11"))
    return result(trades)


def case_18(c): return buy_in_turn(c, lambda data: {"BBB": 700, "AAA": 700})


def case_19(c):
    abc = bars(c)["ABC"]
    buy, sell = abc["2024-01-09"]["open"] * 1.01, abc["2024-01-11"]["close"] * 0.99
    commission = max(1, 0.02 * 30)
    return result([trade("ABC", "long", 30, ("2024-01-09", buy), ("2024-01-11", sell))],
                  START + 30 * (sell - buy) - 2 * commission)


def case_20(c):
    abc = bars(c)["ABC"]
    bar = abc["2024-01-09"]
    assert bar["low"] < 100 < bar["open"] and bar["volume"] == abc["2024-01-08"]["volume"]
    filled = min(100, int(bar["volume"] // 10))
    return result([trade("ABC", "long", filled, ("2024-01-09", 100.0), ("2024-01-11", abc["2024-01-11"]["close"]))])


def case_21(c):
    return buy_in_turn(c, lambda data: {s: 0.6 * START // data[s]["2024-01-08"]["close"] for s in ("BBB", "AAA")})


def case_22(c):
    abc = bars(c)["ABC"]
    entry, exit = ("2024-01-09", abc["2024-01-09"]["open"]), ("2024-01-11", abc["2024-01-11"]["close"])
    return result([trade("ABC", side, 100, entry, exit) for side in ("long", "short")],
                  flags=["account_flat", "strategy_pnl_reconciled"])


def case_23(c):
    data, dividend = bars(c), table(c, "dividends")[0]
    aaa, bbb, cash = data["AAA"], data["BBB"], START
    for day in [day for day in aaa if day > "2024-01-08"]:
        cash += cash * 0.0365 / 365
        if day == "2024-01-09":
            cash -= 100 * aaa[day]["open"] + 50 * bbb[day]["open"] + 2 * 2
        if day == dividend["ex_date"]:
            cash += 100 * float(dividend["cash_per_share"])
        if day == "2024-01-11":
            cash += 100 * aaa[day]["close"] - 2
    return result([one_trade(aaa, "AAA", 100, "2024-01-09", "2024-01-11"),
                   trade("BBB", "long", 50, ("2024-01-09", bbb["2024-01-09"]["open"]))],
                  round(cash + 50 * bbb["2024-01-12"]["close"], 2))


def case_24(c):
    abc = bars(c)["ABC"]
    entry, exit = "2024-01-09", "2024-02-08"
    nights = (date.fromisoformat(exit) - date.fromisoformat(entry)).days
    sold, bought = abc[entry]["open"], abc[exit]["open"]
    return result([trade("ABC", "short", 100, (entry, sold), (exit, bought))],
                  round(START + 100 * (sold - bought) - 100 * sold * 0.05 * nights / 365, 2))


def new_york(stamp):
    """New York (date, HH:MM) of a UTC stamp. Daylight saving began on 2024-03-10 at 07:00 UTC."""
    behind = 4 if stamp >= "2024-03-10T07:00:00Z" else 5
    local = datetime.fromisoformat(stamp[:-1]) - timedelta(hours=behind)
    return tuple(local.strftime("%Y-%m-%d %H:%M").split())


def case_25(c):
    abc, trades = bars(c)["ABC"], []
    at = {new_york(stamp): stamp for stamp in abc}
    for day in sorted({day for day, _ in at}):
        buy, sell = at[day, "09:30"], at[day, "10:30"]
        trades.append(trade("ABC", "long", 10, (buy, abc[buy]["open"]), (sell, abc[sell]["open"])))
    return result(trades)


def case_26(c):
    abc, trades = bars(c)["ABC"], []
    days = sorted({stamp[:10] for stamp in abc})
    for before, day in zip(days, days[1:]):
        if abc[f"{day}T14:30:00Z"]["close"] < abc[f"{before}T20:30:00Z"]["close"]:
            buy, sell = f"{day}T15:30:00Z", f"{day}T20:30:00Z"
            trades.append(trade("ABC", "long", 10, (buy, abc[buy]["open"]), (sell, abc[sell]["open"])))
    return result(trades)


def case_27(c):
    abc, stop = bars(c)["ABC"], 95
    days = [day for day in abc if "2024-01-09" < day <= "2024-01-11"]  # the entry day is over once the shares are bought
    assert all(abc[day]["low"] > stop for day in days)
    return result([trade("ABC", "long", 100, ("2024-01-09", abc["2024-01-09"]["close"]),
                         ("2024-01-11", abc["2024-01-11"]["close"]))])


def case_28(c):
    abc, sessions, limit = bars(c)["ABC"], table(c, "sessions"), 95
    for stamp in [stamp for stamp in abc if stamp.startswith("2024-01-09")]:
        if not any(s["open_utc"] <= stamp[11:16] < s["close_utc"] for s in sessions):
            continue
        if min(abc[stamp]["open"], abc[stamp]["low"]) < limit:
            exit = "2024-01-10T08:00:00Z"
            return result([trade("ABC", "long", 100, (stamp, min(limit, abc[stamp]["open"])), (exit, abc[exit]["open"]))])


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python tools/recompute.py FOLDER")
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    folders = sorted(path.parent for path in CASES.glob("*/data"))
    for path in folders:
        answer = globals()[f"case_{path.name[:2]}"](path.name)
        (folder / f"{path.name}.json").write_text(json.dumps(answer, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(folders)} results to {folder}")


if __name__ == "__main__":
    main()
