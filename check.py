"""Score a folder of backtest results using only the Python standard library."""

import argparse
from datetime import date, datetime
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
TRADE_FIELDS = {"symbol", "side", "qty", "entry_date", "entry_price", "exit_date", "exit_price"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def finite_number(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def valid_date(value):
    if not isinstance(value, str):
        return False
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            date.fromisoformat(value)
        elif re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
            datetime.fromisoformat(value[:-1])
        else:
            return False
    except ValueError:
        return False
    return True


def result_error(result):
    if not isinstance(result, dict):
        return "result must be a JSON object"
    if not finite_number(result.get("final_equity")):
        return "final_equity must be a finite number"
    flags = result.get("flags", [])
    if not isinstance(flags, list) or not all(isinstance(flag, str) for flag in flags):
        return "flags must be a list of strings"
    trades = result.get("trades")
    if not isinstance(trades, list):
        return "trades must be a list"
    for index, trade in enumerate(trades, 1):
        if not isinstance(trade, dict) or not TRADE_FIELDS <= trade.keys():
            return f"trade {index} is missing required fields"
        if not isinstance(trade["symbol"], str) or not trade["symbol"]:
            return f"trade {index} needs a nonempty symbol"
        if trade["side"] not in ("long", "short"):
            return f"trade {index} side must be long or short"
        qty = trade["qty"]
        if not finite_number(qty) or qty <= 0 or int(qty) != qty:
            return f"trade {index} needs a positive whole-share qty"
        if not valid_date(trade["entry_date"]) or not finite_number(trade["entry_price"]):
            return f"trade {index} needs entry_date as YYYY-MM-DD or YYYY-MM-DDTHH:MM:SSZ and a finite entry_price"
        exit_date, exit_price = trade["exit_date"], trade["exit_price"]
        if exit_date is None and exit_price is None:
            continue
        if not valid_date(exit_date) or not finite_number(exit_price) or exit_date < trade["entry_date"]:
            return f"trade {index} needs exit_date in the same format, not before entry_date, and a finite exit_price, or two nulls for an open position"
    return None


def trade_order(trade):
    return (trade["entry_date"], trade["symbol"], trade["side"], trade["exit_date"] or "")


def score_result(result, expected):
    error = result_error(result)
    if error:
        return [error]

    checks = expected["checks"]
    tolerance = expected["tolerance"]
    failures = []

    def compare(field, actual, wanted):
        if type(wanted) in (int, float) and field.rsplit(".", 1)[-1] != "qty":
            matches = finite_number(actual) and math.isclose(actual, wanted, abs_tol=tolerance, rel_tol=0)
        else:
            matches = actual == wanted
        if not matches:
            failures.append(f"{field} expected {wanted!r}, got {actual!r}")

    if "final_equity" in checks:
        compare("final_equity", result["final_equity"], checks["final_equity"])
    if "flags" in checks:
        missing = [flag for flag in checks["flags"] if flag not in result.get("flags", [])]
        if missing:
            failures.append("missing flags " + ", ".join(missing))
    if "trades" in checks:
        actual_trades = sorted(result["trades"], key=trade_order)
        wanted_trades = checks["trades"]
        if len(actual_trades) != len(wanted_trades):
            failures.append(f"trade count expected {len(wanted_trades)}, got {len(actual_trades)}")
        else:
            for index, (actual, wanted) in enumerate(zip(actual_trades, wanted_trades), 1):
                for field, value in wanted.items():
                    compare(f"trade {index}.{field}", actual[field], value)
    return failures


def score_directory(directory, cases_dir=ROOT / "cases"):
    scores = {}
    for case in sorted(cases_dir.glob("*/expected.json")):
        name = case.parent.name
        expected = read_json(case)
        try:
            result = read_json(directory / f"{name}.json")
        except FileNotFoundError:
            scores[name] = ["missing result file"]
        except (OSError, ValueError) as error:
            scores[name] = [f"cannot read result ({error})"]
        else:
            scores[name] = score_result(result, expected)
    return scores


def print_scores(scores):
    for name, failures in scores.items():
        detail = " (" + ", ".join(failures) + ")" if failures else ""
        print(f"{'FAIL' if failures else 'PASS'} {name}{detail}")
    passed = sum(not failures for failures in scores.values())
    print(f"Total {passed}/{len(scores)} PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, help="directory with one JSON file per case")
    args = parser.parse_args()
    scores = score_directory(args.results)
    print_scores(scores)
    return 0 if scores and not any(scores.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
