import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="warp",
        description="A Python command-line tool.",
    )
    parser.add_argument("text", nargs="?", default="Hello, world!", help="Text to print")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    print(args.text)
    return 0
