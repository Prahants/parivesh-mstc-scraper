import argparse
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DISCOVERY = ROOT / "discovery_engine.py"
REFINER = ROOT / "refiner.py"
OPPORTUNITIES = ROOT / "opportunities.json"
WEB_DIST_COPY = ROOT / "web" / "dist" / "opportunities.json"


def _run_step(args: list[str], name: str) -> None:
    print(f"[{datetime.now().isoformat(timespec='seconds')}] START {name}")
    subprocess.run(args, cwd=ROOT, check=True)
    print(f"[{datetime.now().isoformat(timespec='seconds')}] DONE {name}")


def run_pipeline(news_key: str | None) -> None:
    discovery_cmd = [sys.executable, str(DISCOVERY)]
    if news_key:
        discovery_cmd.extend(["--news-key", news_key])

    _run_step(discovery_cmd, "Discovery")
    _run_step([sys.executable, str(REFINER)], "Refiner")

    if OPPORTUNITIES.exists() and WEB_DIST_COPY.parent.exists():
        shutil.copy2(OPPORTUNITIES, WEB_DIST_COPY)
        print(
            f"[{datetime.now().isoformat(timespec='seconds')}] DONE Synced JSON to {WEB_DIST_COPY}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Automate scraping and keep website JSON updated."
    )
    parser.add_argument(
        "--every-minutes",
        type=int,
        default=60,
        help="Run pipeline every N minutes (default: 60).",
    )
    parser.add_argument(
        "--run-once",
        action="store_true",
        help="Run one cycle and exit.",
    )
    parser.add_argument("--news-key", help="Optional News API key.")
    args = parser.parse_args()

    if args.every_minutes <= 0:
        raise SystemExit("--every-minutes must be > 0")

    while True:
        start = time.time()
        try:
            run_pipeline(news_key=args.news_key)
        except subprocess.CalledProcessError as exc:
            print(
                f"[{datetime.now().isoformat(timespec='seconds')}] ERROR Pipeline failed: {exc}",
                file=sys.stderr,
            )

        if args.run_once:
            return

        elapsed = int(time.time() - start)
        sleep_for = max(args.every_minutes * 60 - elapsed, 5)
        next_run = datetime.now().timestamp() + sleep_for
        next_run_text = datetime.fromtimestamp(next_run).isoformat(timespec="seconds")
        print(f"[{datetime.now().isoformat(timespec='seconds')}] Next run at {next_run_text}")
        time.sleep(sleep_for)


if __name__ == "__main__":
    main()
