import pytest

from warp import __version__
from warp.cli import build_parser, main


def test_main_prints_version_and_exits(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    captured = capsys.readouterr()
    assert captured.out == f"warp {__version__}\n"
    assert captured.err == ""


def test_build_parser_accepts_text():
    args = build_parser().parse_args(["Hello"])
    assert args.text == "Hello"


def test_main_prints_text(capsys):
    assert main(["Warp"]) == 0
    assert capsys.readouterr().out == "Warp\n"
