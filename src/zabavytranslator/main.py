import sys
from collections.abc import Sequence

from zabavytranslator.core.models import App
from zabavytranslator.env import get_env
from zabavytranslator.presentation.cli import build_cli_parser, parse_args


def main(argv: Sequence[str] | None = None) -> int:
    app = App(
        name=get_env("APP_NAME"),
        title=get_env("APP_TITLE"),
        version=get_env("APP_VERSION"),
        description=get_env("APP_DESCRIPTION") or "",
        environment=get_env("APP_ENVIRONMENT") or "dev",
        path=get_env("APP_PATH") or "./data/",
    )
    parser = build_cli_parser(app)
    return parse_args(app, parser, argv)


if __name__ == "__main__":
    sys.exit(main())
