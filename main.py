import argparse
import logging

from database import create_tables
from tracker import my_task, run_daily_watcher


def main() -> None:
    parser = argparse.ArgumentParser(description="DCIM daily loader")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run the load now and exit (instead of waiting for 12 AM)",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    create_tables()

    if args.once:
        my_task()
    else:
        run_daily_watcher(my_task)


if __name__ == "__main__":
    main()
