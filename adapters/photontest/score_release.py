"""Score one PhotonTest release from PyPI and write results/ and SCORES.md.

    python3 adapters/photontest/score_release.py 0.11.0
    python3 adapters/photontest/score_release.py 0.11.0 --out trial    (leaves results/ and SCORES.md alone)
"""

import argparse
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import venv

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from check import score_directory

RUNNER = ROOT / "adapters/photontest/run_all.py"
INTRADAY = ("25", "26", "28")
ADAPTER_DOES = {
    "01": "Attaches split ratios and converts trade units for export",
    "02": "Attaches split ratios and converts trade units for export",
    "03": "Attaches dividends to ex-date bars",
    "04": "Attaches dividends to ex-date bars",
    "05": "Keys bars by permanent ID and restores tickers for export",
    "06": "Passes the delisting date and cash value and exports open lots",
    "07": "Builds the dated membership column",
    "08": "Sets PhotonTest's NYSE calendar in place of calendar.csv",
    "11": "Sets PhotonTest's NYSE calendar",
    "22": "Checks reported exposure and reconciles reported profits",
    "23": "Attaches dividends, converts the interest rate and exports open lots",
    "24": "Converts the borrow rate to engine units",
    "25": "Sets PhotonTest's NYSE calendar, presents every bar time in New York time and exports in UTC",
    "26": "Sets PhotonTest's NYSE calendar, presents every bar time in New York time and exports in UTC",
    "28": "Passes the two sessions",
}
NOTES = """## Failures of earlier versions

- **06 · Delisted while held** and **08 · Stray holiday row** failed on 2026-12-14. PhotonTest 0.10.2 added a cash value for delistings and drops daily rows outside the exchange calendar.
- **27 · Stop before entry** failed on 0.10.5: it sold at $95 on January 9, by a low from before the purchase, and ended at $99,700.
- **28 · Limit in the break** failed on 0.10.5: it bought at $95 in the 10:00 row, while the exchange was closed, and ended at $100,200.

## Notes

- **09 · Bad OHLC bar.** PhotonTest rejects the input before the run. The adapter reports that rejection as the bad-data flag.
- **20 · Partial volume cap.** The prior bar and the fill bar both have a volume of 600, so either convention caps the order at 60 shares.
- **25, 26 and 28.** The adapter tells PhotonTest that the bars are hourly and labeled with their start.
- **Python 3.10 and 3.11.** The score is for Python 3.12 and newer, where PhotonTest has its Rust engine. On Python 3.11 PhotonTest 0.11.0.post1 passed 3 of 28 on 2026-12-25. Its slower Python engine does not know `Year` and `Month`, which the adapter uses to pick dates, and stops with an error. That engine also ignores the cash paid for a delisted stock (case 06).

The [adapter guide](adapters/photontest/README.md) describes the input conversions and trade export.
"""


def run(python, results, *arguments):
    subprocess.run([python, str(RUNNER), "--results", str(results), *arguments], check=False)


def scores_page(version, scores, paths, without_size):
    passed = sum(not failures for failures in scores.values())
    lines = [
        "# PhotonTest score", "",
        f"**{passed}/{len(scores)} PASS** on {date.today()} with PhotonTest {version} from PyPI.", "",
        "A pass means PhotonTest produced the answer from the case inputs plus the listed preparation. "
        f"`python3 adapters/photontest/score_release.py {version}` repeats the run.", "",
        "| Case | Score | Engine | Adapter does | Failure |", "| --- | --- | --- | --- | --- |",
    ]
    for name, failures in scores.items():
        title = (ROOT / "cases" / name / "README.md").read_text(encoding="utf-8").splitlines()[0]
        lines.append(f"| [{title[2:].replace(' ·', '')}](cases/{name}/) | {'FAIL' if failures else 'PASS'} | "
                     f"{(paths[name]['core'] or 'stopped').capitalize()} | {ADAPTER_DOES.get(name[:2], '-')} | "
                     f"{'; '.join(failures)} |")
    lines += ["", "The three intraday cases were also run without telling PhotonTest the bar size:", ""]
    lines += [f"- {name[:2]}: {'FAIL (' + '; '.join(failures) + ')' if failures else 'PASS'}"
              for name, failures in without_size.items()]
    lines += ["", NOTES, "## Input hashes", "", "SHA-256 of every input file used in the run.", "", "```text"]
    for path in sorted((ROOT / "cases").glob("*/data/*.csv")):
        lines.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(ROOT).as_posix()}")
    return "\n".join(lines + ["```", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version", help="PhotonTest version on PyPI, for example 0.11.0")
    parser.add_argument("--out", type=Path, default=ROOT, help="folder for results/ and SCORES.md")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="photontest-") as work:
        venv.create(work, with_pip=True)
        python = str(Path(work) / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
        packages = [f"photontest=={args.version}"] + (["photon-rust-core"] if sys.version_info >= (3, 12) else [])
        # Only PyPI, whatever this computer's pip settings say.
        subprocess.run([python, "-m", "pip", "--isolated", "install", "-q", "--index-url", "https://pypi.org/simple",
                        *packages], check=True)
        without_size_folder = Path(work) / "without-size"
        for case in INTRADAY:
            run(python, without_size_folder, "--omit-bar-size", "--case", case)
        results = args.out / "results"
        run(python, results)
        paths = json.loads((ROOT / ".photon-work/run-status.json").read_text(encoding="utf-8"))
        without_size = {name: failures for name, failures in score_directory(without_size_folder).items()
                        if name[:2] in INTRADAY}
    scores = score_directory(results)
    for failures in (*scores.values(), *without_size.values()):
        failures[:] = [failure.replace("missing result file", "the run stopped with an error") for failure in failures]
    (args.out / "SCORES.md").write_text(scores_page(args.version, scores, paths, without_size), encoding="utf-8")
    print(f"wrote {args.out / 'SCORES.md'}")


if __name__ == "__main__":
    main()
