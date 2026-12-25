"""Run the synthetic cases with PhotonTest, one at a time."""

import argparse
import json
import math
import os
from pathlib import Path
import sys
import warnings

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / ".photon-work"

# Keep caches inside this repository.
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from check import print_scores, score_directory, trade_order

INITIAL_CAPITAL = 100_000
ACTIONS = {"corporate_action_policy": "raw_with_separate_actions", "adjustment_policy": "raw"}
FULL_WINDOW = {"use_available_bars": False}
INTRADAY = {"bar_label": "start", "calendar": "NYSE"}
INTRADAY_CASES = {"dst_intraday_session", "daily_on_intraday", "limit_in_the_break"}
BAR_SIZE = "1h"


def setup_for(date):
    return f"Year == 2024 and Month == {int(date[:2])} and Day == {int(date[3:])}"


JAN_5 = setup_for("01-05")
JAN_8 = setup_for("01-08")
JAN_9 = setup_for("01-09")
JAN_10 = setup_for("01-10")
JAN_11 = setup_for("01-11")
JAN_12 = setup_for("01-12")
JAN_17 = setup_for("01-17")


def strategy(*, entry=JAN_8, exit=JAN_11, qty=100, **fields):
    defaults = {
        "name": "Case", "side": "long", "qty_type": "shares", "quantity": qty,
        "max_positions": 1, "entry_setup": entry, "exit_rule": exit,
        "exit_time": "this_close", "entry_time": "next_open",
    }
    return pt.AdvancedStrategy(**(defaults | fields))


def config(name, files):
    frame = pd.read_csv(files / "bars.csv").rename(columns={
        "open": "O", "high": "H", "low": "L", "close": "C", "volume": "V",
    })
    intraday = name in INTRADAY_CASES
    frame["date"] = pd.to_datetime(frame["date"], utc=intraday)
    aliases = {}
    instruments = {}
    if name == "ticker_reuse":
        aliases = dict(zip(frame["permanent_id"], frame["symbol"]))
        frame["symbol"] = frame.pop("permanent_id")
    elif name == "survivorship":
        membership = pd.read_csv(files / "membership.csv", parse_dates=["member_from", "member_until"])
        frame = frame.merge(membership, on="symbol", how="left", validate="many_to_one")
        active = (frame["date"] >= frame["member_from"]) & (
            frame["member_until"].isna() | (frame["date"] < frame["member_until"]))
        frame["MemberToday"] = active.astype(int)
        frame = frame.drop(columns=["member_from", "member_until"])
    elif name == "delisted_while_held":
        delistings = pd.read_csv(files / "delistings.csv")
        # PhotonTest takes a delisting date and its cash settlement per share as instrument
        # metadata. The settlement file is not a bar.
        instruments = {
            row.symbol: {"delist_date": row.date, "delist_price": row.cash_per_share,
                         "delisting_source": "delistings.csv"}
            for row in delistings.itertuples(index=False)
        }

    if intraday and name != "limit_in_the_break":
        # BarTime reads the index's wall clock. Keep all bars and their original instants.
        frame["date"] = frame["date"].dt.tz_convert("America/New_York")
    frame = frame.set_index(["date", "symbol"]).sort_index()
    if name in {"forward_split", "reverse_split"}:
        splits = pd.read_csv(files / "splits.csv", parse_dates=["date"]).set_index(["date", "symbol"])
        frame["split_ratio"] = splits["new_shares_per_old_share"].reindex(frame.index, fill_value=1)
    if name in {"cash_dividend", "short_pays_dividend", "equity_identity"}:
        dividends = pd.read_csv(files / "dividends.csv", parse_dates=["ex_date"]).set_index(["ex_date", "symbol"])
        frame["dividend"] = dividends["cash_per_share"].reindex(frame.index, fill_value=0)
    return frame, aliases, instruments


def case_strategy(name, instruments, sessions=None):
    if name in {"forward_split", "reverse_split", "cash_dividend", "short_pays_dividend"}:
        side = "short" if name == "short_pays_dividend" else "long"
        return strategy(entry=JAN_5, exit=JAN_12, side=side), ACTIONS
    if name == "ticker_reuse":
        return strategy(entry="Year == 2024 and C > MA(C, 5)", exit=JAN_17, qty=10), FULL_WINDOW
    if name == "delisted_while_held":
        return strategy(entry=JAN_5, exit="0", symbols=["ABC"]), {
            "instrument_metadata_by_symbol": instruments}
    if name == "survivorship":
        return strategy(entry=f"({JAN_9}) and MemberToday == 1",
                        setup_score="C / C[1] - 1", qty=10), {}
    if name == "stray_holiday_row":
        return strategy(entry=setup_for("01-16"), exit=setup_for("01-18"),
                        setup_score="C / C[2] - 1", qty=10), {"calendar": "NYSE"}
    if name == "bad_ohlc_bar":
        return strategy(qty=10, entry_time="intraday", entry_limit="100"), {}
    if name == "same_bar_open_fill":
        return strategy(entry="C > O", exit=JAN_12, qty=10), {}
    if name == "weekly_on_daily":
        return strategy(entry="Extern(~Weekly, C) > 105", exit=JAN_17, qty=10), {"calendar": "NYSE"}
    if name == "indicator_warmup":
        return strategy(entry="C > MA(C, 5)", exit=JAN_17, qty=10), FULL_WINDOW
    if name == "rank_with_missing_bar":
        return strategy(entry=f"({JAN_10}) and C > 0", exit=JAN_12, setup_score="C", qty=10), {}
    if name == "stop_gap_through":
        return strategy(exit="0", exit_stop="95"), {}
    if name == "limit_gap_better":
        return strategy(exit=JAN_10, entry_time="intraday", entry_limit="100"), {}
    if name == "limit_touch_only":
        return strategy(entry_time="intraday", entry_limit="100", limit_extra="0.01"), {}
    if name == "stop_and_target_same_bar":
        return strategy(exit="0", exit_stop="95", exit_limit="105"), {"ambiguity_mode": "stop"}
    if name == "insufficient_cash":
        return strategy(qty=700, setup_score="If(Symbol == BBB, 2, 1)", max_positions=2, reduce=True), {
            "selector_mode": "realtest"}
    if name == "costs_both_sides":
        return strategy(qty=30, commission="Max(1, 0.02 * Shares)"), {
            "fee_model": "commission", "open_slip_bps": 100, "close_slip_bps": 100}
    if name == "partial_volume_cap":
        return strategy(entry_time="intraday", entry_limit="100"), {
            "max_volume_participation": 0.10, "volume_overflow": "truncate"}
    if name == "shared_cash_two_strategies":
        return [
            strategy(name="First", symbols=["BBB"], qty_type="percent", qty=0.60, reduce=True),
            strategy(name="Second", symbols=["AAA"], qty_type="percent", qty=0.60, reduce=True),
        ], {"selector_mode": "realtest", "shared_cash": True}
    if name == "opposite_signals_net":
        return [strategy(name="A"), strategy(name="B", side="short")], {
            "allow_multi_strategy_same_symbol": True, "allow_opposite_same_sym": True}
    if name == "equity_identity":
        return [
            strategy(name="A", symbols=["AAA"], commission_fixed=2.0),
            strategy(name="B", symbols=["BBB"], qty=50, exit="0", commission_fixed=2.0),
        ], {**ACTIONS, "fee_model": "commission", "account_interest_model": "balances_v1",
            "cash_interest_rate_annual": act_365(0.0365)}
    if name == "short_borrow_fee":
        return strategy(side="short", exit=setup_for("02-07"), exit_time="next_open"), {
            "account_interest_model": "balances_v1", "short_borrow_interest_rate_annual": act_365(0.05)}
    if name == "dst_intraday_session":
        # A start-labeled hour completes at the next hour's open.
        # From PhotonTest 0.11.0 on, BarTime is the end of the bar: 930 is the bar that opens at 08:30.
        return strategy(entry="BarTime == 930", exit="BarTime == 1030", exit_time="next_open", qty=10), INTRADAY
    if name == "daily_on_intraday":
        # Hour is the hour the bar ends in: 10 for the 09:30 bar, 15 for the 14:30 bar.
        return strategy(entry="Hour == 10 and C < Extern(~Daily, C)", exit="Hour == 15",
                        exit_time="next_open", qty=10), INTRADAY
    if name == "stop_before_entry":
        return strategy(entry=JAN_9, entry_time="this_close", exit_stop="95"), {}
    if name == "limit_in_the_break":
        # With a named session, BarTime is the bar's end. The order rests from the last bar of January 8
        # and the sale is decided at the last bar of January 9.
        hours = ", ".join(f"{row.open_utc} - {row.close_utc}" for row in sessions.itertuples(index=False))
        return strategy(entry=f"({JAN_8}) and BarTime == 1400", entry_time="intraday", entry_limit="95",
                        entry_order_tif="day", session="split", exit=f"({JAN_9}) and BarTime == 1400",
                        exit_time="next_open"), {"bar_label": "start", "sessions": {"split": hours}}
    raise ValueError(f"Unknown case {name}")


def act_365(rate):
    # Express the same daily rate in the engine's ACT/365.25 units.
    return rate * 365.25 / 365


def run_photon(strategies, frame, options):
    run = pt.run_backtest_advanced_fast(strategies, frame, initial_capital=INITIAL_CAPITAL, options=options)
    rows = run if isinstance(run, list) else [run]
    return rows[:-1] if len(rows) > 1 else rows, rows[-1]


def trade_date(value, intraday):
    stamp = pd.Timestamp(value)
    if intraday:
        stamp = stamp.tz_localize("UTC") if stamp.tzinfo is None else stamp.tz_convert("UTC")
        return stamp.strftime("%Y-%m-%dT%H:%M:%SZ")
    return stamp.date().isoformat()


def export_trade(trade, dates, aliases, intraday, *, split_ratios=None, open_lot=False):
    entry, exit = dates[trade["entry_date"]], dates[trade["exit_date"]]
    quantity = trade.get("qty_in", trade["shares"])
    entry_price = trade["entry_price"]
    if split_ratios is not None:
        # The trade record expresses the entry in exit-date share units.
        ratios = split_ratios.xs(trade["symbol"], level="symbol")
        factor = float(ratios[(ratios.index > entry) & (ratios.index <= exit)].prod())
        quantity /= factor
        entry_price *= factor
        if math.isclose(quantity, round(quantity), rel_tol=0, abs_tol=0.00001):
            quantity = round(quantity)
    return {
        "symbol": aliases.get(trade["symbol"], trade["symbol"]),
        "side": trade["side"],
        "qty": quantity,
        "entry_date": trade_date(entry, intraday),
        "entry_price": entry_price,
        "exit_date": None if open_lot else trade_date(exit, intraday),
        "exit_price": None if open_lot else trade["exit_price"],
    }


def netting_flags(rows, account):
    flags = []
    # This case has one symbol with positive prices. The account's reported net
    # exposure therefore shows whether it held net shares. The checker verifies
    # the quantities and timing of both strategy trades separately.
    exposure = account["net_exposure_frac"]
    if exposure and all(x == 0 for x in exposure):
        flags.append("account_flat")
    attributed = sum(row["equity_curve_alloc_net"][-1] - row["initial_capital"] for row in rows)
    if math.isclose(attributed, account["final_equity"] - account["initial_capital"], rel_tol=0, abs_tol=0.005):
        flags.append("strategy_pnl_reconciled")
    return flags


def run_case(case, omit_bar_size=False):
    name = case.name.split("_", 1)[1]
    frame, aliases, instruments = config(name, case / "data")
    sessions = pd.read_csv(case / "data/sessions.csv") if name == "limit_in_the_break" else None
    strategies, extra = case_strategy(name, instruments, sessions)
    options = {"qty_round_step": 1.0, "data_validation_mode": "strict", **extra}
    intraday = name in INTRADAY_CASES
    if intraday and not omit_bar_size:
        # The option names the test's bar size. Daily formulas read it from the frame.
        options["timeframe"] = frame.attrs["timeframe"] = BAR_SIZE
    flags = []
    try:
        rows, account = run_photon(strategies, frame, options)
    except ValueError as error:
        if name != "bad_ohlc_bar" or "violates OHLC invariants" not in str(error):
            raise
        # The engine's input check stopped the run before any activity.
        return {"trades": [], "final_equity": INITIAL_CAPITAL, "flags": ["bad_data_detected"]}, "validation"

    closed = [(row, trade) for row in rows for trade in row["trades"]]
    trades = [export_trade(trade, row["bar_dates"], aliases, intraday, split_ratios=frame.get("split_ratio"))
              for row, trade in closed]
    if name in {"equity_identity", "delisted_while_held"}:
        # The API lists closed trades. A reporting-only rerun with liquidation exposes
        # still-open entries. Its terminal exits and equity are not part of this score.
        report, _ = run_photon(strategies, frame, {**options, "liquidate_on_end": True})
        for row in report:
            for trade in row["trades"]:
                if trade.get("exit_kind") == "eod":
                    trades.append(export_trade(trade, row["bar_dates"], aliases, intraday, open_lot=True))
    if name == "opposite_signals_net":
        flags = netting_flags(rows, account)
    trades.sort(key=trade_order)
    return {"trades": trades, "final_equity": account["final_equity"], "flags": flags}, account["core_path"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", help="run just this case number or its full folder name")
    parser.add_argument("--results", type=Path, default=ROOT / "results", help="directory for the result files")
    parser.add_argument("--omit-bar-size", action="store_true",
                        help="do not tell PhotonTest the bar size in the intraday cases")
    parser.add_argument("--photon-source", type=Path, help="PhotonTest source checkout")
    args = parser.parse_args()
    cases = sorted(path.parent for path in (ROOT / "cases").glob("*/expected.json"))
    if args.case is not None:
        cases = [case for case in cases if args.case in {case.name, case.name.split("_", 1)[0]}]
        if not cases:
            parser.error(f"unknown case {args.case!r}")

    if args.photon_source is not None:
        python = args.photon_source.expanduser().resolve() / ".venv/bin/python"
        if not python.is_file():
            parser.error(f"no PhotonTest virtual environment at {python}")
        if Path(sys.executable).absolute() != python.absolute():
            os.execv(python, [str(python), str(Path(__file__).resolve()), *sys.argv[1:]])
    WORK.mkdir(exist_ok=True)
    cache = WORK / "numba"
    cache.mkdir(exist_ok=True)
    os.environ.update(RAYON_NUM_THREADS="1", NUMBA_NUM_THREADS="1", NUMBA_CACHE_DIR=str(cache))

    global pd, pt
    try:
        import pandas as pd
        import photontest as pt
    except ImportError as error:
        parser.error(f"PhotonTest and its dependencies are required ({error})")

    results = args.results.resolve()
    results.mkdir(parents=True, exist_ok=True)
    outcomes = {}
    for case in cases:
        target = results / f"{case.name}.json"
        target.unlink(missing_ok=True)
        try:
            with warnings.catch_warnings(record=True) as messages:
                outcome, core = run_case(case, args.omit_bar_size)
            target.write_text(json.dumps(outcome, indent=2, allow_nan=False) + "\n", encoding="utf-8")
            notes = list(dict.fromkeys(str(message.message) for message in messages))
            outcomes[case.name] = {"core": core, "warnings": notes}
            print(f"{case.name} [{core}]", flush=True)
        except Exception as error:
            diagnostic = f"{type(error).__name__}: {error}"
            outcomes[case.name] = {"core": None, "error": diagnostic}
            print(f"{case.name} [{diagnostic}]", flush=True)

    (WORK / "run-status.json").write_text(json.dumps(outcomes, indent=2) + "\n", encoding="utf-8")
    scores = score_directory(results)
    if args.case is not None:
        scores = {case.name: scores[case.name] for case in cases}
    print_scores(scores)
    return int(any(scores.values()))


if __name__ == "__main__":
    raise SystemExit(main())
