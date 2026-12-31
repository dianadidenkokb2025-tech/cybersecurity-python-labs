"""Команди demo та analyze."""

import argparse
import logging

from labs.lab02 import task1, task2

logger = logging.getLogger(__name__)


def positive(value):
    """Перетворити аргумент на додатне число."""
    number = float(value)
    if not number > 0:
        raise argparse.ArgumentTypeError("має бути додатним")
    return number


def main(argv=None):
    """Точка входу."""
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo")
    analyze = commands.add_parser("analyze")
    analyze.add_argument("--targets", required=True)
    analyze.add_argument("--timeout", type=positive, default=1.0)
    analyze.add_argument("--out-csv", required=True)
    analyze.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "demo":
        task1.demo()
        return 0
    level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=level, format="[%(levelname)s] %(message)s")
    try:
        task2.analyze(args.targets, args.timeout, args.out_csv)
    except (OSError, TypeError, ValueError) as error:
        logger.error("%s", error)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
