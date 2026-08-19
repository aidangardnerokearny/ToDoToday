def test_package_imports():
    import todotoday  # noqa: F401
    import todotoday.cli  # noqa: F401
    import todotoday.args  # noqa: F401


def test_build_parser_constructs():
    from todotoday.args import build_parser

    parser = build_parser()
    assert parser.prog == "todotoday"
