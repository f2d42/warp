from warp.cli import build_parser, main


def test_build_parser_accepts_text():
    args = build_parser().parse_args(["Hello"])
    assert args.text == "Hello"


def test_main_prints_text(capsys):
    assert main(["Warp"]) == 0
    assert capsys.readouterr().out == "Warp\n"
